package main

import (
	"algo-lab/internal/app"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"
)

type result struct {
	ID          string `json:"id"`
	Status      string `json:"status"`
	Tests       int    `json:"tests"`
	Frames      int    `json:"frames"`
	DurationMS  int64  `json:"durationMs"`
	Error       string `json:"error,omitempty"`
	ContentHash string `json:"contentHash"`
	File        string `json:"file"`
}

func main() {
	dir := flag.String("content", "content/problems", "课程目录")
	filter := flag.String("id", "", "只验证指定 ID（逗号分隔）")
	output := flag.String("output", "", "写入 JSON 报告")
	traces := flag.String("traces", "", "导出通过验证的默认教学帧至指定目录")
	flag.Parse()
	if *traces != "" {
		if err := os.MkdirAll(*traces, 0700); err != nil {
			panic(err)
		}
	}
	ps, err := app.LoadProblems(*dir)
	if err != nil {
		panic(err)
	}
	r := app.NewRunner()
	if !r.Available() {
		fmt.Fprintln(os.Stderr, "判题镜像不可用，请先运行 scripts/prepare-judge.sh")
		os.Exit(1)
	}
	jobs := make(chan app.Problem)
	results := make(chan result, len(ps))
	var wg sync.WaitGroup
	for worker := 0; worker < 2; worker++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for p := range jobs {
				start := time.Now()
				row := result{ID: p.ID, Status: "passed", Tests: len(p.Tests)}
				content, _ := json.Marshal(p)
				hash := sha256.Sum256(content)
				row.ContentHash = hex.EncodeToString(hash[:])
				// Course publishing checks the original bytes, including fields
				// that do not participate in the runner's Problem struct.
				if raw, err := os.ReadFile(filepath.Join(*dir, p.ID+".json")); err == nil {
					fileHash := sha256.Sum256(raw)
					row.File = hex.EncodeToString(fileHash[:])
				}
				fail := func(message string) { row.Status = "failed"; row.Error = message }
				if len(p.Tests) < 4 {
					fail("少于4个测试用例")
				}
				judge, e := r.Judge(context.Background(), p, p.ReferenceCode, p.Tests, false)
				if e != nil {
					fail(e.Error())
				} else if judge.Status != "accepted" {
					b, _ := json.Marshal(judge)
					fail(string(b))
				}
				if row.Status == "passed" {
					trace, e := r.Trace(context.Background(), p, p.DefaultInput)
					if e != nil {
						fail(e.Error())
					} else {
						row.Frames = len(trace.Frames)
						if len(trace.Frames) < 3 {
							fail("默认输入少于3帧")
						}
						if trace.Truncated {
							fail("默认输入追踪截断")
						}
						lines := strings.Count(trace.Code, "\n") + 1
						for _, frame := range trace.Frames {
							if frame.Line < 1 || frame.Line > lines {
								fail("追踪行号超出显示代码")
							}
						}
						check, e := r.Judge(context.Background(), p, p.ReferenceCode, []app.TestCase{{Input: p.DefaultInput, Expected: trace.Result}}, false)
						if e != nil || check.Status != "accepted" || len(check.Cases) != 1 || !app.EqualJSON(check.Cases[0].Actual, trace.Result, "exact") {
							fail("trace 与纯函数结果不一致")
						} else if row.Status == "passed" && *traces != "" {
							raw, err := json.Marshal(trace)
							if err == nil {
								err = os.WriteFile(filepath.Join(*traces, p.ID+".json"), raw, 0600)
							}
							if err != nil {
								fail("保存追踪失败: " + err.Error())
							}
						}
					}
				}
				row.DurationMS = time.Since(start).Milliseconds()
				results <- row
			}
		}()
	}
	go func() {
		for _, p := range ps {
			if *filter != "" && !strings.Contains(","+*filter+",", ","+p.ID+",") {
				continue
			}
			jobs <- p
		}
		close(jobs)
		wg.Wait()
		close(results)
	}()
	all := []result{}
	failures := 0
	testCount := 0
	for row := range results {
		all = append(all, row)
		testCount += row.Tests
		fmt.Printf("%s %s · %d tests · %d frames · %dms\n", row.Status, row.ID, row.Tests, row.Frames, row.DurationMS)
		if row.Status != "passed" {
			failures++
			fmt.Println(row.Error)
		}
	}
	b, _ := json.MarshalIndent(map[string]any{"checked": len(all), "testCases": testCount, "verifiedAt": time.Now().UTC().Format(time.RFC3339), "failed": failures, "results": all}, "", "  ")
	if *output != "" {
		if err = os.WriteFile(*output, b, 0600); err != nil {
			panic(err)
		}
	}
	fmt.Printf("总计 %d 题，%d 个测试用例，失败 %d 题\n", len(all), testCount, failures)
	if failures > 0 || len(all) == 0 {
		os.Exit(1)
	}
}
