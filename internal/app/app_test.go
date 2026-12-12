package app

import (
	"bytes"
	"encoding/json"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestProgressPersistsAndRestoreIsAtomic(t *testing.T) {
	path := filepath.Join(t.TempDir(), "learning.db")
	s, err := OpenStore(path)
	if err != nil {
		t.Fatal(err)
	}
	p, err := s.UpdateProgress("binary-search", ProgressPatch{Note: ptr("边界很重要"), Read: ptr(true), ReviewRating: ptr("good")})
	if err != nil {
		t.Fatal(err)
	}
	if !p.Read || p.ReviewCount != 1 || p.NextReviewAt == "" {
		t.Fatalf("unexpected progress: %+v", p)
	}
	b, err := s.Backup()
	if err != nil {
		t.Fatal(err)
	}
	s.Close()
	s, err = OpenStore(path)
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	items, _, err := s.Progress()
	if err != nil || len(items) != 1 || items[0].Note != "边界很重要" {
		t.Fatalf("lost persistence: %+v %v", items, err)
	}
	bad := b
	bad.Version = 100
	if err := s.Restore(bad); err == nil {
		t.Fatal("invalid version accepted")
	}
	items, _, _ = s.Progress()
	if len(items) != 1 || items[0].Note != "边界很重要" {
		t.Fatal("invalid restore modified database")
	}
	b.Items[0].Note = "恢复成功"
	if err := s.Restore(b); err != nil {
		t.Fatal(err)
	}
	items, _, _ = s.Progress()
	if items[0].Note != "恢复成功" {
		t.Fatal("valid backup not restored")
	}
}

func TestRestoreAllowsLargeValidatedBackup(t *testing.T) {
	dir := t.TempDir()
	p := fixtureProblem()
	data, _ := json.Marshal(p)
	if err := os.WriteFile(filepath.Join(dir, "sum.json"), data, 0600); err != nil {
		t.Fatal(err)
	}
	s, err := OpenStore(filepath.Join(t.TempDir(), "large.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	h := NewServer(dir, "", s, NewRunner()).Handler()
	b := Backup{Version: 1, ExportedAt: nowString(), Items: []Progress{}, Submissions: []Submission{}}
	for i := 1; i <= 35; i++ {
		b.Submissions = append(b.Submissions, Submission{ID: int64(i), ProblemID: "sum", Code: strings.Repeat("a", 64000), CreatedAt: nowString(), Result: JudgeResult{Status: "compile_error", Total: 1, Cases: []CaseResult{}}})
	}
	payload, _ := json.Marshal(b)
	if len(payload) <= 2<<20 {
		t.Fatal("fixture must exceed normal request limit")
	}
	req := httptest.NewRequest("POST", "http://127.0.0.1:4317/api/restore", bytes.NewReader(payload))
	w := httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 200 {
		t.Fatalf("large backup should restore: %d %s", w.Code, w.Body.String())
	}
	_, subs, err := s.Progress()
	if err != nil || len(subs) != 35 {
		t.Fatal("large backup lost submissions")
	}
}

func TestProblemsReloadAndSecurity(t *testing.T) {
	dir := t.TempDir()
	s, err := OpenStore(filepath.Join(t.TempDir(), "test.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	h := NewServer(dir, "", s, NewRunner()).Handler()
	req := httptest.NewRequest("GET", "http://127.0.0.1:4317/api/problems", nil)
	w := httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 200 || !strings.Contains(w.Body.String(), `"problems":[]`) {
		t.Fatalf("empty directory: %d %s", w.Code, w.Body.String())
	}
	p := fixtureProblem()
	data, _ := json.Marshal(p)
	os.WriteFile(filepath.Join(dir, "sum.json"), data, 0600)
	w = httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if !strings.Contains(w.Body.String(), `"id":"sum"`) {
		t.Fatal("new content not loaded")
	}
	req = httptest.NewRequest("GET", "http://evil.example/api/progress", nil)
	w = httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 403 {
		t.Fatalf("host allowed: %d", w.Code)
	}
	req = httptest.NewRequest("PUT", "http://127.0.0.1:4317/api/progress/sum", strings.NewReader(`{"read":true}`))
	req.Header.Set("Origin", "https://evil.example")
	w = httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 403 {
		t.Fatalf("origin allowed: %d", w.Code)
	}
}

func TestJudgeComparisons(t *testing.T) {
	if !EqualJSON([]any{float64(2), float64(1)}, []any{float64(1), float64(2)}, "unordered") {
		t.Fatal("unordered comparison")
	}
	if EqualJSON([]any{float64(2), float64(1)}, []any{float64(1), float64(2)}, "exact") {
		t.Fatal("exact comparison reordered")
	}
	if !EqualJSON(1.00000001, 1.0, "float") {
		t.Fatal("float tolerance")
	}
	if EqualJSON(json.Number("9007199254740992"), json.Number("9007199254740993"), "exact") {
		t.Fatal("int64 comparison lost precision")
	}
}

func TestRestoreRejectsInvalidRecordsWithoutReplacingExisting(t *testing.T) {
	s, err := OpenStore(filepath.Join(t.TempDir(), "restore.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	if _, err = s.UpdateProgress("sum", ProgressPatch{Note: ptr("keep")}); err != nil {
		t.Fatal(err)
	}
	original, _ := s.Backup()
	bad := original
	bad.Submissions = []Submission{{ID: 1, ProblemID: "sum", CreatedAt: nowString(), Result: JudgeResult{Status: "accepted|wrong_answer"}}}
	if err = s.Restore(bad); err == nil {
		t.Fatal("combined invalid status accepted")
	}
	items, _, _ := s.Progress()
	if len(items) != 1 || items[0].Note != "keep" {
		t.Fatal("failed restore lost original")
	}
	bad = original
	bad.Items = append(append([]Progress{}, original.Items...), original.Items[0])
	if s.Restore(bad) == nil {
		t.Fatal("duplicate progress accepted")
	}
}

func TestSubmissionUpdatesSolvedAndRestoresHistory(t *testing.T) {
	s, err := OpenStore(filepath.Join(t.TempDir(), "submissions.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	wrong := JudgeResult{Status: "wrong_answer", Passed: 0, Total: 1, Cases: []CaseResult{}}
	if err = s.SaveSubmission("sum", "wrong", &wrong); err != nil {
		t.Fatal(err)
	}
	items, subs, _ := s.Progress()
	if len(items) != 0 || len(subs) != 1 {
		t.Fatal("failed submission marked solved or was not saved")
	}
	accepted := JudgeResult{Status: "accepted", Passed: 1, Total: 1, Cases: []CaseResult{}}
	accepted.Cases = append(accepted.Cases, CaseResult{Actual: json.Number("9007199254740993"), Expected: json.Number("9007199254740993"), Status: "accepted"})
	if err = s.SaveSubmission("sum", "right", &accepted); err != nil {
		t.Fatal(err)
	}
	items, subs, _ = s.Progress()
	if len(items) != 1 || items[0].SolvedAt == "" || items[0].Mastery != "learning" || len(subs) != 2 {
		t.Fatal("accepted submission missing progress")
	}
	b, _ := s.Backup()
	if err = s.Restore(b); err != nil {
		t.Fatal(err)
	}
	sub, err := s.Submission(accepted.SubmissionID)
	if err != nil || sub.Code != "right" || sub.Result.Status != "accepted" {
		t.Fatalf("history lost: %+v %v", sub, err)
	}
	if !EqualJSON(sub.Result.Cases[0].Actual, json.Number("9007199254740993"), "exact") {
		t.Fatal("submission integer precision lost during backup/restore")
	}
}

func ptr[T any](v T) *T { return &v }
func fixtureProblem() Problem {
	return Problem{ID: "sum", Title: "求和", FunctionName: "sum", Parameters: []Parameter{{Name: "nums", GoType: "[]int"}}, ReturnType: "int", JudgeMode: "exact", ReferenceCode: "func sum(nums []int) int {\n total := 0\n trace(\"开始\", map[string]any{\"array\":nums})\n for _, n := range nums {\n  total += n\n  trace(\"累加\", map[string]any{\"variables\":map[string]any{\"total\":total}})\n }\n trace(\"完成\", map[string]any{\"result\":total})\n return total\n}", Tests: []TestCase{{Input: map[string]any{"nums": []int{1, 2}}, Expected: 3, Name: "正数"}}}
}
