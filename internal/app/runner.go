package app

import (
	"archive/tar"
	"bufio"
	"bytes"
	"context"
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"log"
	"os"
	"os/exec"
	"strings"
	"sync"
	"time"
)

type Runner struct {
	Image          string
	CompileTimeout time.Duration
	RunTimeout     time.Duration
	slots          chan struct{}
	runnerID       string
}

func NewRunner() *Runner {
	image := os.Getenv("ALGO_JUDGE_IMAGE")
	if image == "" {
		image = "algo-lab-judge:1.25"
	}
	return &Runner{runnerID: rand.Text(), Image: image, CompileTimeout: 60 * time.Second, RunTimeout: 3 * time.Second, slots: make(chan struct{}, 2)}
}
func (r *Runner) Available() bool {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	return exec.CommandContext(ctx, "docker", "image", "inspect", r.Image).Run() == nil
}

type runnerOutput struct {
	Cases []struct {
		Actual any    `json:"actual"`
		Error  string `json:"error"`
	} `json:"cases"`
	Frames    []TraceFrame `json:"frames"`
	Truncated bool         `json:"truncated"`
}
type execution struct {
	Status     string
	Output     string
	Data       runnerOutput
	DurationMS int64
}
type cappedBuffer struct {
	mu       sync.Mutex
	b        bytes.Buffer
	limit    int
	overflow bool
}

func (b *cappedBuffer) Write(p []byte) (int, error) {
	b.mu.Lock()
	defer b.mu.Unlock()
	n := len(p)
	if n > b.limit-b.b.Len() {
		p = p[:max(0, b.limit-b.b.Len())]
		b.overflow = true
	}
	_, _ = b.b.Write(p)
	return n, nil
}
func (b *cappedBuffer) String() string { b.mu.Lock(); defer b.mu.Unlock(); return b.b.String() }

// Only retry a missing name when the engine may still be processing a
// timed-out create. Use a bounded budget even during server shutdown.
func removeJudge(name string, creationTimedOut bool) {
	ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
	defer cancel()
	var err error
	for _, wait := range []time.Duration{0, 100 * time.Millisecond, 400 * time.Millisecond, time.Second} {
		select {
		case <-ctx.Done():
			log.Printf("判题容器 %s 清理超时", name)
			return
		case <-time.After(wait):
		}
		var output []byte
		output, err = exec.CommandContext(ctx, "docker", "rm", "-f", name).CombinedOutput()
		if err == nil || (!creationTimedOut && strings.Contains(string(output), "No such container")) {
			return
		}
	}
	log.Printf("判题容器 %s 清理未确认: %v", name, err)
}

func (r *Runner) execute(ctx context.Context, source string) execution {
	start := time.Now()
	select {
	case r.slots <- struct{}{}:
		defer func() { <-r.slots }()
	case <-ctx.Done():
		return execution{Status: "system_error", Output: "任务已取消"}
	}
	tokenBytes := make([]byte, 12)
	if _, err := rand.Read(tokenBytes); err != nil {
		return execution{Status: "system_error", Output: err.Error()}
	}
	token := hex.EncodeToString(tokenBytes)
	name := "algo-lab-" + token
	protocol := "ALGO_RESULT_" + token + ":"
	compiled := "ALGO_COMPILED_" + token
	source = strings.ReplaceAll(source, "__ALGO_PROTOCOL__", protocol)
	var archive bytes.Buffer
	tw := tar.NewWriter(&archive)
	_ = tw.WriteHeader(&tar.Header{Name: "main.go", Mode: 0600, Size: int64(len(source))})
	_, _ = tw.Write([]byte(source))
	_ = tw.Close()
	script := `tar -xf - -C /tmp && cd /tmp && mkdir -p /tmp/cache && export GOCACHE=/tmp/cache GOPATH=/tmp/gopath GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0 && if [ -d /opt/go-cache ]; then cp -r /opt/go-cache/. /tmp/cache/; fi && go build -p=2 -o /tmp/solution /tmp/main.go; status=$?; if [ "$status" -ne 0 ]; then exit 41; fi; echo ` + compiled + ` >&2; exec /tmp/solution`
	args := []string{"create", "--pull=never", "--name", name, "--label", "algo-lab=judge", "--label", "algo-lab.runner=" + r.runnerID, "--network", "none", "--user", "65534:65534", "--read-only", "--tmpfs", "/tmp:rw,nosuid,nodev,exec,size=768m,mode=1777", "--cpus", "1", "--memory", "768m", "--memory-swap", "768m", "--pids-limit", "96", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--ulimit", "nofile=128:128", "-i", r.Image, "sh", "-c", script}
	if ctx.Err() != nil {
		return execution{Status: "system_error", Output: "任务已取消"}
	}
	// Stopping the CLI cannot cancel a create already accepted by the engine.
	// Let the operation settle before removing its unique name. No user code
	// is started if the request was cancelled while Docker was creating it.
	createCtx, cancelCreate := context.WithTimeout(context.WithoutCancel(ctx), 10*time.Second)
	out, err := exec.CommandContext(createCtx, "docker", args...).CombinedOutput()
	creationTimedOut := createCtx.Err() != nil
	cancelCreate()
	defer removeJudge(name, creationTimedOut)
	if ctx.Err() != nil {
		return execution{Status: "system_error", Output: "任务已取消"}
	}
	if err != nil {
		return execution{Status: "system_error", Output: "无法创建隔离容器: " + string(out)}
	}
	cmd := exec.Command("docker", "start", "-a", "-i", name)
	cmd.Stdin = &archive
	stdout := &cappedBuffer{limit: 65536}
	cmd.Stdout = stdout
	stderr, stderrWriter := io.Pipe()
	cmd.Stderr = stderrWriter
	if err = cmd.Start(); err != nil {
		_ = stderr.Close()
		_ = stderrWriter.Close()
		return execution{Status: "system_error", Output: err.Error()}
	}
	ready := make(chan struct{}, 1)
	scanDone := make(chan struct{})
	errLog := &cappedBuffer{limit: 65536}
	var protocolData []byte
	go func() {
		defer close(scanDone)
		defer stderr.Close()
		scanner := bufio.NewScanner(stderr)
		scanner.Buffer(make([]byte, 4096), 3<<20)
		for scanner.Scan() {
			line := scanner.Text()
			if line == compiled {
				select {
				case ready <- struct{}{}:
				default:
				}
				continue
			}
			if strings.HasPrefix(line, protocol) {
				protocolData = []byte(strings.TrimPrefix(line, protocol))
				continue
			}
			_, _ = io.WriteString(errLog, line+"\n")
		}
		if err := scanner.Err(); err != nil {
			_, _ = io.WriteString(errLog, "输出超过限制或读取失败: "+err.Error())
		}
	}()
	finished := make(chan error, 1)
	go func() { waitErr := cmd.Wait(); _ = stderrWriter.Close(); <-scanDone; finished <- waitErr }()
	timer := time.NewTimer(r.CompileTimeout)
	defer timer.Stop()
	didCompile := false
	timedOut := false
	cancelled := false
waitLoop:
	for {
		select {
		case <-ready:
			if didCompile {
				continue
			}
			didCompile = true
			if !timer.Stop() {
				select {
				case <-timer.C:
				default:
				}
			}
			timer.Reset(r.RunTimeout)
		case err = <-finished:
			break waitLoop
		case <-timer.C:
			timedOut = true
			break waitLoop
		case <-ctx.Done():
			cancelled = true
			break waitLoop
		}
	}
	if timedOut || cancelled {
		killCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		_ = exec.CommandContext(killCtx, "docker", "kill", name).Run()
		cancel()
		_ = cmd.Process.Kill()
		<-finished
	}
	<-scanDone
	select {
	case <-ready:
		didCompile = true
	default:
	}
	e := execution{DurationMS: time.Since(start).Milliseconds(), Output: errLog.String()}
	if cancelled {
		e.Status = "system_error"
		e.Output = "任务已取消"
		return e
	}
	if timedOut {
		e.Status = "time_limit"
		if !didCompile {
			e.Output = "编译超过时间限制"
		} else {
			e.Output = "运行超过时间限制"
		}
		return e
	}
	if err != nil {
		inspectCtx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
		oom, _ := exec.CommandContext(inspectCtx, "docker", "inspect", "--format", "{{.State.OOMKilled}}", name).Output()
		cancel()
		if strings.TrimSpace(string(oom)) == "true" {
			e.Status = "memory_limit"
		} else if !didCompile {
			e.Status = "compile_error"
		} else {
			e.Status = "runtime_error"
		}
		return e
	}
	if len(protocolData) == 0 {
		e.Status = "runtime_error"
		e.Output = "程序未返回结果"
		return e
	}
	decoder := json.NewDecoder(bytes.NewReader(protocolData))
	decoder.UseNumber()
	if err = decoder.Decode(&e.Data); err != nil {
		e.Status = "runtime_error"
		e.Output = "程序返回格式无效"
		return e
	}
	e.Status = "accepted"
	return e
}

func (r *Runner) Judge(ctx context.Context, p Problem, code string, cases []TestCase, custom bool) (JudgeResult, error) {
	source, _, err := BuildDriver(p, code, cases, false)
	if err != nil {
		return JudgeResult{}, err
	}
	e := r.execute(ctx, source)
	result := JudgeResult{Status: e.Status, Total: len(cases), DurationMS: e.DurationMS, Cases: []CaseResult{}}
	if e.Status != "accepted" {
		if e.Status == "compile_error" {
			result.CompileOutput = e.Output
		} else {
			result.Error = e.Output
		}
		return result, nil
	}
	if len(e.Data.Cases) != len(cases) {
		result.Status = "runtime_error"
		result.Error = "程序返回测试数量不匹配"
		return result, nil
	}
	for i, c := range cases {
		actual := e.Data.Cases[i]
		cr := CaseResult{Name: c.Name, Input: c.Input, Expected: c.Expected, Actual: actual.Actual, Status: "accepted"}
		if actual.Error != "" {
			cr.Status = "runtime_error"
			cr.Error = actual.Error
			result.Status = "runtime_error"
		} else if !custom && !JudgeMatches(p, c.Input, actual.Actual, c.Expected) {
			cr.Status = "wrong_answer"
			if result.Status == "accepted" {
				result.Status = "wrong_answer"
			}
		}
		if cr.Status == "accepted" {
			result.Passed++
		}
		result.Cases = append(result.Cases, cr)
	}
	return result, nil
}
func (r *Runner) Trace(ctx context.Context, p Problem, input map[string]any) (TraceResult, error) {
	source, clean, err := BuildDriver(p, p.ReferenceCode, []TestCase{{Input: input}}, true)
	if err != nil {
		return TraceResult{}, err
	}
	e := r.execute(ctx, source)
	if e.Status != "accepted" {
		return TraceResult{}, fmt.Errorf("教学执行失败 (%s): %s", e.Status, e.Output)
	}
	if len(e.Data.Cases) != 1 {
		return TraceResult{}, errors.New("教学执行没有结果")
	}
	if e.Data.Cases[0].Error != "" {
		return TraceResult{}, errors.New(e.Data.Cases[0].Error)
	}
	return TraceResult{Frames: e.Data.Frames, Result: e.Data.Cases[0].Actual, Code: clean, Truncated: e.Data.Truncated}, nil
}
