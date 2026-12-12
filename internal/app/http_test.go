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

func TestHTTPAccessAndRequestLimits(t *testing.T) {
	s, err := OpenStore(filepath.Join(t.TempDir(), "http.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	h := NewServer(t.TempDir(), "", s, NewRunner()).Handler()
	tests := []struct {
		host, origin, site string
		want               int
	}{{"127.0.0.1:4317", "", "", 200}, {"localhost:4317", "http://localhost:4317", "same-origin", 200}, {"127.0.0.1:4317", "http://localhost:5173", "cross-site", 200}, {"127.0.0.1:4317", "https://evil.example", "cross-site", 403}, {"127.0.0.1.evil:4317", "", "", 403}, {"127.0.0.1:4317", "null", "", 403}, {"127.0.0.1:4317", "", "cross-site", 403}}
	for _, tt := range tests {
		req := httptest.NewRequest("GET", "http://"+tt.host+"/api/progress", nil)
		req.Header.Set("Origin", tt.origin)
		req.Header.Set("Sec-Fetch-Site", tt.site)
		w := httptest.NewRecorder()
		h.ServeHTTP(w, req)
		if w.Code != tt.want {
			t.Errorf("host %s origin %s site %s: want %d got %d", tt.host, tt.origin, tt.site, tt.want, w.Code)
		}
	}
	req := httptest.NewRequest("OPTIONS", "http://127.0.0.1:4317/api/run", nil)
	req.Header.Set("Origin", "http://localhost:5173")
	req.Header.Set("Access-Control-Request-Method", "POST")
	w := httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 204 || w.Header().Get("Access-Control-Allow-Origin") != "http://localhost:5173" {
		t.Errorf("development preflight denied: %d", w.Code)
	}
	req = httptest.NewRequest("POST", "http://127.0.0.1:4317/api/run", strings.NewReader(`{"problemId":"sum","code":"`+strings.Repeat("a", 2<<20)+`"}`))
	w = httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 413 {
		t.Errorf("body limit status: %d", w.Code)
	}
}

func TestSubmissionPaginationAndTotalSurviveRestore(t *testing.T) {
	dir := t.TempDir()
	for _, id := range []string{"sum", "other"} {
		p := fixtureProblem()
		p.ID = id
		b, _ := json.Marshal(p)
		if err := os.WriteFile(filepath.Join(dir, id+".json"), b, 0600); err != nil {
			t.Fatal(err)
		}
	}
	s, err := OpenStore(filepath.Join(t.TempDir(), "history.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	h := NewServer(dir, "", s, NewRunner()).Handler()
	for i := 0; i < 206; i++ {
		id := "other"
		if i == 0 {
			id = "sum"
		}
		r := JudgeResult{Status: "wrong_answer", Total: 1, Cases: []CaseResult{}}
		if err = s.SaveSubmission(id, "code", &r); err != nil {
			t.Fatal(err)
		}
	}
	get := func(path string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("GET", "http://127.0.0.1:4317"+path, nil)
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
	history := get("/api/submissions?problemId=sum&limit=20")
	if history.Code != 200 {
		t.Fatalf("old per-problem history missing: %d %s", history.Code, history.Body.String())
	}
	var page struct {
		Items   []SubmissionSummary `json:"items"`
		HasMore bool                `json:"hasMore"`
	}
	if err = json.Unmarshal(history.Body.Bytes(), &page); err != nil || len(page.Items) != 1 || page.Items[0].ID != 1 || page.HasMore {
		t.Fatalf("history = %+v %v", page, err)
	}
	first := get("/api/submissions?limit=20")
	_ = json.Unmarshal(first.Body.Bytes(), &page)
	if len(page.Items) != 20 || page.Items[0].ID != 206 || !page.HasMore {
		t.Fatal("first page invalid")
	}
	next := get("/api/submissions?beforeId=187&limit=20")
	_ = json.Unmarshal(next.Body.Bytes(), &page)
	if len(page.Items) != 20 || page.Items[0].ID != 186 {
		t.Fatal("cursor duplicated or skipped history")
	}
	for _, q := range []string{"limit=0", "limit=101", "limit=bad", "beforeId=-1", "beforeId=oops"} {
		if w := get("/api/submissions?" + q); w.Code != 400 {
			t.Errorf("invalid query accepted: %s (%d)", q, w.Code)
		}
	}
	backup, _ := s.Backup()
	raw, _ := json.Marshal(backup)
	req := httptest.NewRequest("POST", "http://127.0.0.1:4317/api/restore", bytes.NewReader(raw))
	w := httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 200 {
		t.Fatal(w.Body.String())
	}
	progress := get("/api/progress")
	var totals struct {
		Count       int                 `json:"submissionCount"`
		Submissions []SubmissionSummary `json:"submissions"`
	}
	_ = json.Unmarshal(progress.Body.Bytes(), &totals)
	if totals.Count != 206 || len(totals.Submissions) != 200 {
		t.Fatalf("full history total wrong after restore: %+v", totals)
	}
}

func TestViewedRecordsLocationWithoutMarkingReadOrSolved(t *testing.T) {
	dir := t.TempDir()
	p := fixtureProblem()
	raw, _ := json.Marshal(p)
	if err := os.WriteFile(filepath.Join(dir, "sum.json"), raw, 0600); err != nil {
		t.Fatal(err)
	}
	s, err := OpenStore(filepath.Join(t.TempDir(), "view.db"))
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	h := NewServer(dir, "", s, NewRunner()).Handler()
	req := httptest.NewRequest("PUT", "http://127.0.0.1:4317/api/progress/sum", strings.NewReader(`{"viewed":true}`))
	w := httptest.NewRecorder()
	h.ServeHTTP(w, req)
	if w.Code != 200 {
		t.Fatalf("view update: %d %s", w.Code, w.Body.String())
	}
	var result Progress
	_ = json.Unmarshal(w.Body.Bytes(), &result)
	if result.LastViewedAt == "" || result.Read || result.SolvedAt != "" || result.Mastery != "new" {
		t.Fatalf("view changed learning status: %+v", result)
	}
}

func TestEmptySavedDraftSurvivesReopenAndRestore(t *testing.T) {
	path := filepath.Join(t.TempDir(), "draft.db")
	s, err := OpenStore(path)
	if err != nil {
		t.Fatal(err)
	}
	p, err := s.UpdateProgress("sum", ProgressPatch{Draft: ptr("")})
	if err != nil {
		t.Fatal(err)
	}
	raw, _ := json.Marshal(p)
	if !bytes.Contains(raw, []byte(`"draftSaved":true`)) {
		t.Fatal("empty saved draft has no marker")
	}
	b, _ := s.Backup()
	s.Close()
	s, err = OpenStore(path)
	if err != nil {
		t.Fatal(err)
	}
	defer s.Close()
	if err = s.Restore(b); err != nil {
		t.Fatal(err)
	}
	items, _, _ := s.Progress()
	raw, _ = json.Marshal(items[0])
	if !bytes.Contains(raw, []byte(`"draftSaved":true`)) {
		t.Fatal("empty saved draft marker lost after restore")
	}
}
