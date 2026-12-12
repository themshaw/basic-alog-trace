package app

import (
	"encoding/json"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
)

func TestBundledCoursesAreIsolatedFromPublicResponses(t *testing.T) {
	dir := t.TempDir()
	api := NewServer(dir, "", nil, nil)
	if err := api.LoadBundledCourses(); err == nil {
		t.Fatal("empty image was accepted")
	}
	p := fixtureProblem()
	p.Tests = append(p.Tests, p.Tests[0], TestCase{Name: "private-test", Input: map[string]any{"nums": []int{3}}, Expected: 3})
	save := func(p Problem) {
		t.Helper()
		data, err := json.Marshal(p)
		if err != nil {
			t.Fatal(err)
		}
		if err = os.WriteFile(filepath.Join(dir, p.ID+".json"), data, 0600); err != nil {
			t.Fatal(err)
		}
	}
	save(p)
	if err := api.LoadBundledCourses(); err != nil {
		t.Fatal(err)
	}
	p.Title = "开发中的版本"
	save(p)
	dev := NewServer(dir, "", nil, nil)
	if got, err := dev.problem(p.ID); err != nil || got.Title != p.Title {
		t.Fatalf("development read failed: %v", err)
	}
	h := api.Handler()
	var wg sync.WaitGroup
	for i := 0; i < 8; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for _, path := range []string{"/api/problems", "/api/problems/sum"} {
				w := httptest.NewRecorder()
				h.ServeHTTP(w, httptest.NewRequest("GET", "http://127.0.0.1:4317"+path, nil))
				text := w.Body.String()
				if w.Code != 200 || !strings.Contains(text, "求和") || strings.Contains(text, "private-test") || strings.Contains(text, "trace(") {
					t.Errorf("unexpected public response: %s", text)
				}
			}
			orig, err := api.problem("sum")
			if err != nil || len(orig.Tests) != 3 || !strings.Contains(orig.ReferenceCode, "trace(") {
				t.Error("public response changed the bundled judge data")
			}
		}()
	}
	wg.Wait()
	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest("GET", "http://127.0.0.1:4317/api/problems/unknown", nil))
	if w.Code != 404 {
		t.Fatalf("unknown lesson: %d", w.Code)
	}
}
