package app

import (
	"bytes"
	"context"
	"encoding/json"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func dockerRunner(t *testing.T) *Runner {
	t.Helper()
	if os.Getenv("ALGO_DOCKER_TEST") != "1" {
		t.Skip("set ALGO_DOCKER_TEST=1 for real Docker sandbox tests")
	}
	r := NewRunner()
	if !r.Available() {
		t.Fatal("judge image unavailable")
	}
	return r
}
func TestDockerJudgeOutcomes(t *testing.T) {
	r := dockerRunner(t)
	p := fixtureProblem()
	tests := []struct{ name, code, status string }{{"accepted", p.ReferenceCode, "accepted"}, {"wrong", "func sum(nums []int) int { return 42 }", "wrong_answer"}, {"compile", "func sum(nums []int) int { return missing }", "compile_error"}, {"panic", "func sum(nums []int) int { panic(\"实际错误\") }", "runtime_error"}, {"timeout", "func sum(nums []int) int { for {} }", "time_limit"}, {"stdout", "func sum(nums []int) int { for i:=0;i<100000;i++ {fmt.Println(strings.Repeat(\"x\",100))}; return 3 }", "accepted"}}
	tests = append(tests, struct{ name, code, status string }{"memory", "func sum(nums []int) int { b:=make([]byte,1<<30);for i:=range b {b[i]=1};runtime.KeepAlive(b);return 3 }", "memory_limit"})
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			result, err := r.Judge(context.Background(), p, tt.code, p.Tests, false)
			if err != nil {
				t.Fatal(err)
			}
			if result.Status != tt.status {
				t.Fatalf("want %s got %+v", tt.status, result)
			}
			t.Logf("%s %dms", result.Status, result.DurationMS)
		})
	}
}

func TestDockerHTTPFlowAndCancellation(t *testing.T) {
	r := dockerRunner(t)
	dir := t.TempDir()
	p := fixtureProblem()
	raw, _ := json.Marshal(p)
	if err := os.WriteFile(filepath.Join(dir, "sum.json"), raw, 0600); err != nil {
		t.Fatal(err)
	}
	s, err := OpenStore(filepath.Join(t.TempDir(), "http.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	h := NewServer(dir, "", s, r).Handler()
	post := func(path string, payload any) *httptest.ResponseRecorder {
		b, _ := json.Marshal(payload)
		req := httptest.NewRequest("POST", "http://127.0.0.1:4317"+path, bytes.NewReader(b))
		rec := httptest.NewRecorder()
		h.ServeHTTP(rec, req)
		return rec
	}
	run := post("/api/run", map[string]any{"problemId": "sum", "code": p.ReferenceCode, "input": map[string]any{"nums": []int{4, 5}}})
	if run.Code != 200 || !strings.Contains(run.Body.String(), `"actual":9`) {
		t.Fatalf("custom run: %d %s", run.Code, run.Body.String())
	}
	items, subs, _ := s.Progress()
	if len(items) != 0 || len(subs) != 0 {
		t.Fatal("sample run altered solved state")
	}
	submit := post("/api/submit", map[string]any{"problemId": "sum", "code": p.ReferenceCode})
	if submit.Code != 200 || !strings.Contains(submit.Body.String(), `"submissionId":1`) {
		t.Fatalf("submit: %d %s", submit.Code, submit.Body.String())
	}
	items, subs, _ = s.Progress()
	if len(items) != 1 || items[0].SolvedAt == "" || len(subs) != 1 {
		t.Fatal("submit not persisted")
	}
	first := post("/api/trace/sum", map[string]any{"input": map[string]any{"nums": []int{1, 2}}})
	if first.Code != 200 {
		t.Fatalf("trace: %s", first.Body.String())
	}
	image := r.Image
	r.Image = "missing-algo-lab-image"
	cached := post("/api/trace/sum", map[string]any{"input": map[string]any{"nums": []int{1, 2}}})
	if cached.Code != 200 || cached.Body.String() != strings.TrimSpace(first.Body.String()) {
		t.Fatalf("cached trace changed: %d", cached.Code)
	}
	r.Image = image
	ctx, cancel := context.WithTimeout(context.Background(), 500*time.Millisecond)
	defer cancel()
	res, err := r.Judge(ctx, p, "func sum(nums []int) int { for {} }", p.Tests, false)
	if err != nil || res.Status != "system_error" || res.Error != "任务已取消" {
		t.Fatalf("cancelled: %+v %v", res, err)
	}
	// Check every job in this flow, without attributing another instance's
	// work or previously stopped containers to this test.
	out, err := exec.Command("docker", "ps", "-aq", "--filter", "label=algo-lab.runner="+r.runnerID).Output()
	if err != nil || strings.TrimSpace(string(out)) != "" {
		t.Fatalf("sandbox residue: %s %v", out, err)
	}
}
func TestDockerTraceCopiesStatesAndMapsLines(t *testing.T) {
	r := dockerRunner(t)
	p := fixtureProblem()
	p.ReferenceCode = "func sum(nums []int) int {\n trace(\"初始\", map[string]any{\"array\":nums})\n nums[0] = 9\n trace(\"改值\", map[string]any{\"array\":nums})\n return nums[0]+nums[1]\n}"
	result, err := r.Trace(context.Background(), p, map[string]any{"nums": []int{1, 2}})
	if err != nil {
		t.Fatal(err)
	}
	if len(result.Frames) != 2 || result.Frames[0].Line != 1 || result.Frames[1].Line != 2 || !EqualJSON(result.Result, 11, "exact") {
		t.Fatalf("bad trace: %+v", result)
	}
	var state struct {
		Array []int `json:"array"`
	}
	if err = json.Unmarshal(result.Frames[0].State, &state); err != nil || state.Array[0] != 1 {
		t.Fatal("first frame mutated after snapshot")
	}
	if strings.Contains(result.Code, "trace(") {
		t.Fatal("display code contains instrumentation")
	}
}
func TestDockerNodeCodec(t *testing.T) {
	r := dockerRunner(t)
	for _, typ := range []string{"*ListNode", "*TreeNode"} {
		p := Problem{FunctionName: "identity", Parameters: []Parameter{{"head", typ}}, ReturnType: typ, JudgeMode: "exact"}
		code := "func identity(head " + typ + ") " + typ + " { return head }"
		input := []any{1, 2, 3}
		if typ == "*TreeNode" {
			input = []any{1, nil, 3, 2}
		}
		result, err := r.Judge(context.Background(), p, code, []TestCase{{Input: map[string]any{"head": input}, Expected: input}}, false)
		if err != nil || result.Status != "accepted" {
			t.Fatalf("%s: %+v %v", typ, result, err)
		}
	}
}
func TestDockerIsolation(t *testing.T) {
	r := dockerRunner(t)
	source := `package main
import("fmt";"os";"net";"time")
func main(){
 if os.Getuid()==0{panic("root user")}
 for _,p:=range []string{"/var/run/docker.sock","/Users","/root/.ssh"}{if _,err:=os.Stat(p);err==nil{panic("host path exposed: "+p)}}
 if err:=os.WriteFile("/boundary-check",[]byte("bad"),0600);err==nil{panic("writable rootfs")}
 if conn,err:=net.DialTimeout("tcp","1.1.1.1:443",time.Second);err==nil{conn.Close();panic("network exposed")}
 fmt.Fprintln(os.Stderr,"__ALGO_PROTOCOL__"+` + "`" + `{"cases":[{"actual":true}],"frames":[],"truncated":false}` + "`" + `)
}`
	e := r.execute(context.Background(), source)
	if e.Status != "accepted" || len(e.Data.Cases) != 1 || e.Data.Cases[0].Actual != true {
		t.Fatalf("isolation failed: %+v", e)
	}
}

func TestDockerCannotResetExecutionDeadline(t *testing.T) {
	r := dockerRunner(t)
	r.RunTimeout = 100 * time.Millisecond
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	source := `package main
import("fmt";"os";"strings";"time")
func main(){token:=strings.TrimSuffix(strings.TrimPrefix("__ALGO_PROTOCOL__","ALGO_RESULT_"),":");for {fmt.Fprintln(os.Stderr,"ALGO_COMPILED_"+token);time.Sleep(20*time.Millisecond)}}`
	result := r.execute(ctx, source)
	if result.Status != "time_limit" {
		t.Fatalf("untrusted stderr reset deadline: %+v", result)
	}
}

func TestDockerSemanticAnswers(t *testing.T) {
	r := dockerRunner(t)
	tests := []struct {
		number    int
		params    []Parameter
		ret, code string
		input     map[string]any
		expected  any
	}{
		{162, []Parameter{{"nums", "[]int"}}, "int", "func solution(nums []int) int {return 1}", map[string]any{"nums": []int{1, 3, 2, 5, 1}}, 3},
		{451, []Parameter{{"s", "string"}}, "string", "func solution(s string) string {return \"eetr\"}", map[string]any{"s": "tree"}, "eert"},
		{210, []Parameter{{"numCourses", "int"}, {"prerequisites", "[][]int"}}, "[]int", "func solution(n int,p [][]int) []int {return []int{1,0,2}}", map[string]any{"numCourses": 3, "prerequisites": [][]int{{2, 0}, {2, 1}}}, []int{0, 1, 2}},
		{373, []Parameter{{"nums1", "[]int"}, {"nums2", "[]int"}, {"k", "int"}}, "[][]int", "func solution(a,b []int,k int) [][]int {return [][]int{{1,1},{2,1}}}", map[string]any{"nums1": []int{1, 2}, "nums2": []int{1, 2}, "k": 2}, [][]int{{1, 1}, {1, 2}}},
		{5, []Parameter{{"s", "string"}}, "string", "func solution(s string) string {return \"aba\"}", map[string]any{"s": "babad"}, "bab"},
		{76, []Parameter{{"s", "string"}, {"t", "string"}}, "string", "func solution(s,t string) string {return \"ba\"}", map[string]any{"s": "abxxba", "t": "ab"}, "ab"},
		{108, []Parameter{{"nums", "[]int"}}, "*TreeNode", "func solution(nums []int) *TreeNode {return &TreeNode{Val:2,Left:&TreeNode{Val:1}}}", map[string]any{"nums": []int{1, 2}}, []any{1, nil, 2}},
		{109, []Parameter{{"head", "*ListNode"}}, "*TreeNode", "func solution(head *ListNode) *TreeNode {return &TreeNode{Val:2,Left:&TreeNode{Val:1}}}", map[string]any{"head": []int{1, 2}}, []any{1, nil, 2}},
		{450, []Parameter{{"root", "*TreeNode"}, {"key", "int"}}, "*TreeNode", "func solution(root *TreeNode,key int) *TreeNode {return &TreeNode{Val:1,Right:&TreeNode{Val:3}}}", map[string]any{"root": []int{2, 1, 3}, "key": 2}, []any{3, 1}},
		{380, []Parameter{{"ops", "[]string"}, {"values", "[]int"}}, "[]int", "func solution(ops []string,values []int) []int {return []int{1,1,7,1,7}}", map[string]any{"ops": []string{"insert", "insert", "getRandom", "remove", "getRandom"}, "values": []int{2, 7, 0, 2, 0}}, []int{1, 1, 2, 1, 7}},
	}
	for _, tt := range tests {
		p := Problem{Number: tt.number, FunctionName: "solution", Parameters: tt.params, ReturnType: tt.ret, JudgeMode: "exact"}
		result, err := r.Judge(context.Background(), p, tt.code, []TestCase{{Input: tt.input, Expected: tt.expected}}, false)
		if err != nil || result.Status != "accepted" {
			t.Fatalf("alternate legal answer %d: %+v %v", tt.number, result, err)
		}
	}
}
func TestInputLimits(t *testing.T) {
	p := fixtureProblem()
	if ValidateInput(p, map[string]any{"nums": []any{1, "oops"}}, true) == nil {
		t.Fatal("wrong scalar type accepted")
	}
	if ValidateInput(p, map[string]any{"nums": make([]int, 401)}, true) == nil {
		t.Fatal("oversized animation accepted")
	}
	if ValidateInput(p, map[string]any{"nums": []int{1}, "other": 1}, false) == nil {
		t.Fatal("unknown parameter accepted")
	}
}
