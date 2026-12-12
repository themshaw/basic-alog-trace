package app

import (
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
)

type Server struct {
	ContentDir string
	WebDir     string
	Store      *Store
	Runner     *Runner
	catalog    *courseCatalog
	cacheMu    sync.Mutex
	cache      map[string][]byte
	cacheKeys  []string
	cacheBytes int
}

func NewServer(content, web string, s *Store, r *Runner) *Server {
	return &Server{ContentDir: content, WebDir: web, Store: s, Runner: r, cache: map[string][]byte{}}
}
func (s *Server) Handler() http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /api/health", func(w http.ResponseWriter, r *http.Request) {
		writeJSON(w, 200, map[string]any{"ok": true, "docker": s.Runner.Available(), "version": "1.0.0"})
	})
	mux.HandleFunc("GET /api/problems", s.listProblems)
	mux.HandleFunc("GET /api/problems/{id}", s.getProblem)
	mux.HandleFunc("POST /api/trace/{id}", s.trace)
	mux.HandleFunc("POST /api/run", s.run)
	mux.HandleFunc("POST /api/submit", s.submit)
	mux.HandleFunc("GET /api/progress", s.progress)
	mux.HandleFunc("PUT /api/progress/{id}", s.updateProgress)
	mux.HandleFunc("GET /api/submissions/{id}", s.submission)
	mux.HandleFunc("GET /api/submissions", s.submissions)
	mux.HandleFunc("GET /api/backup", s.backup)
	mux.HandleFunc("POST /api/restore", s.restore)
	mux.HandleFunc("/api/", func(w http.ResponseWriter, r *http.Request) { writeError(w, 404, "接口不存在") })
	mux.HandleFunc("/", s.static)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("X-Frame-Options", "DENY")
		w.Header().Set("Referrer-Policy", "no-referrer")
		if strings.HasPrefix(r.URL.Path, "/api/") {
			w.Header().Set("Cache-Control", "no-store")
		}
		if !safeRequest(r) {
			writeError(w, 403, "只允许本机页面访问")
			return
		}
		if origin := r.Header.Get("Origin"); origin != "" {
			w.Header().Set("Access-Control-Allow-Origin", origin)
			w.Header().Set("Vary", "Origin")
		}
		if r.Method == "OPTIONS" {
			w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
			w.Header().Set("Access-Control-Allow-Headers", "Content-Type")
			w.WriteHeader(http.StatusNoContent)
			return
		}
		limit := int64(2 << 20)
		if r.URL.Path == "/api/restore" {
			limit = 32 << 20
		}
		r.Body = http.MaxBytesReader(w, r.Body, limit)
		mux.ServeHTTP(w, r)
	})
}

// Docker images ship a read-only curriculum. Load it before accepting any
// requests so looking up one lesson doesn't decode every file on every save.
// Host development keeps the existing ability to edit courses while running.
type courseCatalog struct {
	ordered []Problem
	byID    map[string]int
}

func (s *Server) LoadBundledCourses() error {
	ps, err := LoadProblems(s.ContentDir)
	if err != nil {
		return err
	}
	if len(ps) == 0 {
		return errors.New("镜像未包含题目")
	}
	index := make(map[string]int, len(ps))
	for i := range ps {
		index[ps[i].ID] = i
	}
	s.catalog = &courseCatalog{ordered: ps, byID: index}
	return nil
}

func (s *Server) problems() ([]Problem, error) {
	if s.catalog != nil {
		return s.catalog.ordered, nil
	}
	return LoadProblems(s.ContentDir)
}

func (s *Server) problem(id string) (Problem, error) {
	if c := s.catalog; c != nil {
		i, ok := c.byID[id]
		if !ok {
			return Problem{}, sql.ErrNoRows
		}
		return c.ordered[i], nil
	}
	ps, err := s.problems()
	if err != nil {
		return Problem{}, err
	}
	for _, p := range ps {
		if p.ID == id {
			return p, nil
		}
	}
	return Problem{}, sql.ErrNoRows
}
func (s *Server) requireProblem(w http.ResponseWriter, id string) (Problem, bool) {
	p, err := s.problem(id)
	if err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			writeError(w, 404, "题目不存在")
		} else {
			writeError(w, 500, err.Error())
		}
		return p, false
	}
	return p, true
}
func (s *Server) listProblems(w http.ResponseWriter, r *http.Request) {
	ps, err := s.problems()
	if err != nil {
		writeError(w, 500, err.Error())
		return
	}
	summaries := make([]map[string]any, 0, len(ps))
	for _, p := range ps {
		summaries = append(summaries, Summary(p))
	}
	writeJSON(w, 200, map[string]any{"problems": summaries})
}
func (s *Server) getProblem(w http.ResponseWriter, r *http.Request) {
	p, ok := s.requireProblem(w, r.PathValue("id"))
	if !ok {
		return
	}
	p.ReferenceCode, _ = CleanCode(p.ReferenceCode)
	if len(p.Tests) > 2 {
		p.Tests = p.Tests[:2]
	}
	data, _ := json.Marshal(p)
	var response map[string]any
	_ = decodeJSON(data, &response)
	response["sampleTests"] = p.Tests
	writeJSON(w, 200, response)
}
func (s *Server) trace(w http.ResponseWriter, r *http.Request) {
	p, ok := s.requireProblem(w, r.PathValue("id"))
	if !ok {
		return
	}
	var request struct {
		Input map[string]any `json:"input"`
	}
	if err := decode(r, &request); err != nil {
		writeRequestError(w, err)
		return
	}
	if err := ValidateInput(p, request.Input, true); err != nil {
		writeError(w, 400, err.Error())
		return
	}
	keyData, _ := json.Marshal([]any{p.FunctionName, p.Parameters, p.ReturnType, p.InPlace, p.ReferenceCode, request.Input})
	hash := sha256.Sum256(keyData)
	key := hex.EncodeToString(hash[:])
	s.cacheMu.Lock()
	cached := s.cache[key]
	s.cacheMu.Unlock()
	if cached != nil {
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		_, _ = w.Write(cached)
		return
	}
	result, err := s.Runner.Trace(r.Context(), p, request.Input)
	if err != nil {
		writeError(w, 422, err.Error())
		return
	}
	data, _ := json.Marshal(result)
	s.cacheMu.Lock()
	if len(data) <= 4<<20 {
		if _, exists := s.cache[key]; !exists {
			s.cache[key] = data
			s.cacheKeys = append(s.cacheKeys, key)
			s.cacheBytes += len(data)
		}
		for len(s.cacheKeys) > 32 || s.cacheBytes > 16<<20 {
			k := s.cacheKeys[0]
			s.cacheKeys = s.cacheKeys[1:]
			s.cacheBytes -= len(s.cache[k])
			delete(s.cache, k)
		}
	}
	s.cacheMu.Unlock()
	writeJSON(w, 200, result)
}

type judgeRequest struct {
	ProblemID string         `json:"problemId"`
	Code      string         `json:"code"`
	Input     map[string]any `json:"input,omitempty"`
}

func (s *Server) run(w http.ResponseWriter, r *http.Request)    { s.judge(w, r, false) }
func (s *Server) submit(w http.ResponseWriter, r *http.Request) { s.judge(w, r, true) }
func (s *Server) judge(w http.ResponseWriter, r *http.Request, submit bool) {
	var request judgeRequest
	if err := decode(r, &request); err != nil {
		writeRequestError(w, err)
		return
	}
	if strings.TrimSpace(request.Code) == "" || len(request.Code) > 65536 {
		writeError(w, 400, "请输入代码，最大 64KB")
		return
	}
	p, ok := s.requireProblem(w, request.ProblemID)
	if !ok {
		return
	}
	cases := p.Tests
	custom := !submit && request.Input != nil
	if !submit {
		if custom {
			cases = []TestCase{{Input: request.Input, Name: "自定义输入"}}
		} else if len(cases) > 2 {
			cases = cases[:2]
		}
	}
	if len(cases) == 0 {
		writeError(w, 422, "题目尚无测试数据")
		return
	}
	result, err := s.Runner.Judge(r.Context(), p, request.Code, cases, custom)
	if err != nil {
		writeError(w, 400, err.Error())
		return
	}
	if submit {
		if err = s.Store.SaveSubmission(p.ID, request.Code, &result); err != nil {
			writeError(w, 500, "保存提交失败: "+err.Error())
			return
		}
	}
	writeJSON(w, 200, result)
}
func (s *Server) progress(w http.ResponseWriter, r *http.Request) {
	items, subs, err := s.Store.Progress()
	if err != nil {
		writeError(w, 500, err.Error())
		return
	}
	count, err := s.Store.SubmissionCount()
	if err != nil {
		writeError(w, 500, err.Error())
		return
	}
	writeJSON(w, 200, map[string]any{"items": items, "submissions": subs, "submissionCount": count})
}
func (s *Server) updateProgress(w http.ResponseWriter, r *http.Request) {
	id := r.PathValue("id")
	if _, ok := s.requireProblem(w, id); !ok {
		return
	}
	var patch ProgressPatch
	if err := decode(r, &patch); err != nil {
		writeRequestError(w, err)
		return
	}
	p, err := s.Store.UpdateProgress(id, patch)
	if err != nil {
		writeError(w, 400, err.Error())
		return
	}
	writeJSON(w, 200, p)
}
func (s *Server) submission(w http.ResponseWriter, r *http.Request) {
	id, err := strconv.ParseInt(r.PathValue("id"), 10, 64)
	if err != nil || id < 1 {
		writeError(w, 400, "提交 ID 无效")
		return
	}
	sub, err := s.Store.Submission(id)
	if err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			writeError(w, 404, "提交不存在")
		} else {
			writeError(w, 500, err.Error())
		}
		return
	}
	writeJSON(w, 200, sub)
}
func (s *Server) backup(w http.ResponseWriter, r *http.Request) {
	b, err := s.Store.Backup()
	if err != nil {
		writeError(w, 500, err.Error())
		return
	}
	data, err := json.Marshal(b)
	if err != nil {
		writeError(w, 500, "备份序列化失败")
		return
	}
	if len(data) > 32<<20 {
		writeError(w, 413, "备份超过 32MB，无法生成可恢复文件；请先归档或减少本地提交历史")
		return
	}
	w.Header().Set("Content-Disposition", `attachment; filename="algo-lab-backup.json"`)
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	_, _ = w.Write(data)
}
func (s *Server) restore(w http.ResponseWriter, r *http.Request) {
	var b Backup
	if err := decode(r, &b); err != nil {
		writeRequestError(w, err)
		return
	}
	problems, err := s.problems()
	if err != nil {
		writeError(w, 500, "读取题目目录失败")
		return
	}
	known := map[string]bool{}
	for _, p := range problems {
		known[p.ID] = true
	}
	for _, p := range b.Items {
		if !known[p.ProblemID] {
			writeError(w, 400, "备份引用未知题目: "+p.ProblemID)
			return
		}
	}
	for _, sub := range b.Submissions {
		if !known[sub.ProblemID] {
			writeError(w, 400, "备份提交引用未知题目: "+sub.ProblemID)
			return
		}
	}
	if err := s.Store.Restore(b); err != nil {
		writeError(w, 400, err.Error())
		return
	}
	writeJSON(w, 200, map[string]bool{"ok": true})
}
func (s *Server) static(w http.ResponseWriter, r *http.Request) {
	if r.Method != "GET" && r.Method != "HEAD" {
		writeError(w, 405, "请求方法不支持")
		return
	}
	if s.WebDir == "" {
		writeError(w, 404, "请先构建网页")
		return
	}
	name := filepath.Join(s.WebDir, filepath.Clean("/"+r.URL.Path))
	if stat, err := os.Stat(name); err == nil && !stat.IsDir() {
		http.FileServer(http.Dir(s.WebDir)).ServeHTTP(w, r)
		return
	}
	index := filepath.Join(s.WebDir, "index.html")
	if _, err := os.Stat(index); err != nil {
		writeError(w, 404, "网页尚未构建，请运行 npm run build")
		return
	}
	http.ServeFile(w, r, index)
}
