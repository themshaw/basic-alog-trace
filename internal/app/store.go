package app

import (
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	_ "modernc.org/sqlite"
	"os"
	"path/filepath"
	"sync"
	"time"
)

type Store struct {
	db *sql.DB
	mu sync.Mutex
}

func OpenStore(path string) (*Store, error) {
	var err error
	path, err = filepath.Abs(path)
	if err != nil {
		return nil, err
	}
	if err := os.MkdirAll(filepath.Dir(path), 0700); err != nil {
		return nil, err
	}
	// WAL/SHM 继承数据库权限，必须在 SQLite 首次连接之前限制主文件。
	file, err := os.OpenFile(path, os.O_CREATE|os.O_RDWR, 0600)
	if err != nil {
		return nil, err
	}
	if err = file.Chmod(0600); err != nil {
		file.Close()
		return nil, err
	}
	if err = file.Close(); err != nil {
		return nil, err
	}
	for _, sidecar := range []string{path + "-wal", path + "-shm"} {
		if err = os.Chmod(sidecar, 0600); err != nil && !os.IsNotExist(err) {
			return nil, err
		}
	}
	db, err := sql.Open("sqlite", path)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)
	_, err = db.Exec(`PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000; CREATE TABLE IF NOT EXISTS progress (problem_id TEXT PRIMARY KEY, data TEXT NOT NULL); CREATE TABLE IF NOT EXISTS submissions (id INTEGER PRIMARY KEY AUTOINCREMENT, problem_id TEXT NOT NULL, code TEXT NOT NULL, result TEXT NOT NULL, created_at TEXT NOT NULL); CREATE INDEX IF NOT EXISTS idx_submissions_problem_id ON submissions(problem_id,id DESC);`)
	if err != nil {
		db.Close()
		return nil, err
	}
	return &Store{db: db}, nil
}
func (s *Store) Close() error { return s.db.Close() }
func nowString() string       { return time.Now().UTC().Format(time.RFC3339) }
func newProgress(id string) Progress {
	return Progress{ProblemID: id, Mastery: "new", UpdatedAt: nowString()}
}
func scanProgress(q interface{ QueryRow(string, ...any) *sql.Row }, id string) (Progress, error) {
	var data string
	p := newProgress(id)
	err := q.QueryRow("SELECT data FROM progress WHERE problem_id=?", id).Scan(&data)
	if errors.Is(err, sql.ErrNoRows) {
		return p, nil
	}
	if err != nil {
		return p, err
	}
	err = decodeJSON([]byte(data), &p)
	if p.Draft != "" {
		p.DraftSaved = true
	}
	return p, err
}
func saveProgress(q interface {
	Exec(string, ...any) (sql.Result, error)
}, p Progress) error {
	b, err := json.Marshal(p)
	if err != nil {
		return err
	}
	_, err = q.Exec("INSERT INTO progress(problem_id,data) VALUES(?,?) ON CONFLICT(problem_id) DO UPDATE SET data=excluded.data", p.ProblemID, string(b))
	return err
}
func validMastery(v string) bool {
	return v == "new" || v == "learning" || v == "understood" || v == "mastered"
}
func (s *Store) UpdateProgress(id string, u ProgressPatch) (Progress, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	p, err := scanProgress(s.db, id)
	if err != nil {
		return p, err
	}
	if !idPattern.MatchString(id) {
		return p, errors.New("题目 ID 无效")
	}
	if u.Note != nil && len(*u.Note) > 65536 || u.Draft != nil && len(*u.Draft) > 65536 {
		return p, errors.New("笔记或代码超过 64KB")
	}
	if u.Mastery != nil {
		if !validMastery(*u.Mastery) {
			return p, errors.New("掌握程度无效")
		}
		p.Mastery = *u.Mastery
	}
	if u.Read != nil {
		p.Read = *u.Read
		p.LastViewedAt = nowString()
	}
	if u.Viewed != nil && *u.Viewed {
		p.LastViewedAt = nowString()
	}
	if u.Bookmarked != nil {
		p.Bookmarked = *u.Bookmarked
	}
	if u.Note != nil {
		p.Note = *u.Note
	}
	if u.Draft != nil {
		p.Draft = *u.Draft
		p.DraftSaved = true
	}
	if u.ReviewRating != nil {
		days := 0
		switch *u.ReviewRating {
		case "again":
			p.NextReviewAt = time.Now().UTC().Add(10 * time.Minute).Format(time.RFC3339)
		case "hard":
			days = 1
		case "good":
			days = min(60, 3*(p.ReviewCount+1))
		case "easy":
			days = min(180, 7*(p.ReviewCount+1))
		default:
			return p, errors.New("复习评分无效")
		}
		if days > 0 {
			p.NextReviewAt = time.Now().UTC().Add(time.Duration(days) * 24 * time.Hour).Format(time.RFC3339)
		}
		p.ReviewCount++
	}
	p.UpdatedAt = nowString()
	return p, saveProgress(s.db, p)
}
func (s *Store) Progress() ([]Progress, []SubmissionSummary, error) {
	items := []Progress{}
	subs := []SubmissionSummary{}
	rows, err := s.db.Query("SELECT data FROM progress ORDER BY problem_id")
	if err != nil {
		return nil, nil, err
	}
	for rows.Next() {
		var b string
		if err = rows.Scan(&b); err != nil {
			rows.Close()
			return nil, nil, err
		}
		var p Progress
		if err = decodeJSON([]byte(b), &p); err != nil {
			rows.Close()
			return nil, nil, err
		}
		if p.Draft != "" {
			p.DraftSaved = true
		}
		items = append(items, p)
	}
	err = rows.Err()
	rows.Close()
	if err != nil {
		return nil, nil, err
	}
	rows, err = s.db.Query("SELECT id,problem_id,result,created_at FROM submissions ORDER BY id DESC LIMIT 200")
	if err != nil {
		return nil, nil, err
	}
	defer rows.Close()
	for rows.Next() {
		var sum SubmissionSummary
		var b string
		if err = rows.Scan(&sum.ID, &sum.ProblemID, &b, &sum.CreatedAt); err != nil {
			return nil, nil, err
		}
		var result JudgeResult
		if err = decodeJSON([]byte(b), &result); err != nil {
			return nil, nil, err
		}
		sum.Status = result.Status
		sum.Passed = result.Passed
		sum.Total = result.Total
		sum.DurationMS = result.DurationMS
		subs = append(subs, sum)
	}
	return items, subs, rows.Err()
}
func (s *Store) SaveSubmission(id, code string, r *JudgeResult) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	tx, err := s.db.Begin()
	if err != nil {
		return err
	}
	defer tx.Rollback()
	b, err := json.Marshal(r)
	if err != nil {
		return err
	}
	res, err := tx.Exec("INSERT INTO submissions(problem_id,code,result,created_at) VALUES(?,?,?,?)", id, code, string(b), nowString())
	if err != nil {
		return err
	}
	r.SubmissionID, err = res.LastInsertId()
	if err != nil {
		return err
	}
	if r.Status == "accepted" {
		p, err := scanProgress(tx, id)
		if err != nil {
			return err
		}
		if p.SolvedAt == "" {
			p.SolvedAt = nowString()
		}
		if p.Mastery == "new" {
			p.Mastery = "learning"
		}
		if p.NextReviewAt == "" {
			p.NextReviewAt = time.Now().UTC().Add(24 * time.Hour).Format(time.RFC3339)
		}
		p.UpdatedAt = nowString()
		if err = saveProgress(tx, p); err != nil {
			return err
		}
	}
	return tx.Commit()
}
func (s *Store) Submission(id int64) (Submission, error) {
	var sub Submission
	var b string
	err := s.db.QueryRow("SELECT id,problem_id,code,result,created_at FROM submissions WHERE id=?", id).Scan(&sub.ID, &sub.ProblemID, &sub.Code, &b, &sub.CreatedAt)
	if err != nil {
		return sub, err
	}
	err = decodeJSON([]byte(b), &sub.Result)
	sub.Result.SubmissionID = sub.ID
	return sub, err
}
func (s *Store) Backup() (Backup, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	b := Backup{Version: 1, ExportedAt: nowString(), Submissions: []Submission{}}
	items, _, err := s.Progress()
	if err != nil {
		return b, err
	}
	b.Items = items
	rows, err := s.db.Query("SELECT id,problem_id,code,result,created_at FROM submissions ORDER BY id")
	if err != nil {
		return b, err
	}
	defer rows.Close()
	for rows.Next() {
		var sub Submission
		var result string
		if err = rows.Scan(&sub.ID, &sub.ProblemID, &sub.Code, &result, &sub.CreatedAt); err != nil {
			return b, err
		}
		if err = decodeJSON([]byte(result), &sub.Result); err != nil {
			return b, err
		}
		b.Submissions = append(b.Submissions, sub)
	}
	return b, rows.Err()
}
func validTime(s string) bool {
	if s == "" {
		return true
	}
	_, err := time.Parse(time.RFC3339, s)
	return err == nil
}
func validateBackup(b Backup) error {
	if b.Version != 1 {
		return errors.New("备份版本不受支持")
	}
	if b.Items == nil || b.Submissions == nil {
		return errors.New("备份缺少学习记录或提交记录")
	}
	if len(b.Items) > 10000 || len(b.Submissions) > 100000 {
		return errors.New("备份记录过多")
	}
	seen := map[string]bool{}
	for _, p := range b.Items {
		if !idPattern.MatchString(p.ProblemID) || seen[p.ProblemID] || !validMastery(p.Mastery) || len(p.Note) > 65536 || len(p.Draft) > 65536 || p.ReviewCount < 0 || p.ReviewCount > 1000000 || p.UpdatedAt == "" || !validTime(p.UpdatedAt) || !validTime(p.SolvedAt) || !validTime(p.LastViewedAt) || !validTime(p.NextReviewAt) {
			return fmt.Errorf("学习记录无效: %s", p.ProblemID)
		}
		seen[p.ProblemID] = true
	}
	ids := map[int64]bool{}
	for _, s := range b.Submissions {
		validStatus := map[string]bool{"accepted": true, "wrong_answer": true, "compile_error": true, "runtime_error": true, "time_limit": true, "memory_limit": true, "system_error": true}
		if s.ID <= 0 || ids[s.ID] || !idPattern.MatchString(s.ProblemID) || len(s.Code) > 65536 || s.CreatedAt == "" || !validTime(s.CreatedAt) || !validStatus[s.Result.Status] || s.Result.Passed < 0 || s.Result.Total < s.Result.Passed || s.Result.DurationMS < 0 {
			return errors.New("提交记录无效")
		}
		ids[s.ID] = true
	}
	return nil
}
func (s *Store) Restore(b Backup) error {
	if err := validateBackup(b); err != nil {
		return err
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	tx, err := s.db.Begin()
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if _, err = tx.Exec("DELETE FROM progress; DELETE FROM submissions;"); err != nil {
		return err
	}
	for _, p := range b.Items {
		if err = saveProgress(tx, p); err != nil {
			return err
		}
	}
	for _, sub := range b.Submissions {
		data, err := json.Marshal(sub.Result)
		if err != nil {
			return err
		}
		if _, err = tx.Exec("INSERT INTO submissions(id,problem_id,code,result,created_at) VALUES(?,?,?,?,?)", sub.ID, sub.ProblemID, sub.Code, string(data), sub.CreatedAt); err != nil {
			return err
		}
	}
	return tx.Commit()
}
