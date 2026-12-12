package app

import (
	"errors"
	"net/http"
	"strconv"
)

func (s *Store) SubmissionCount() (int, error) {
	var n int
	err := s.db.QueryRow("SELECT COUNT(*) FROM submissions").Scan(&n)
	return n, err
}
func (s *Store) ListSubmissions(problemID string, before int64, limit int) ([]SubmissionSummary, bool, error) {
	if limit < 1 || limit > 200 || before < 0 {
		return nil, false, errors.New("提交分页参数无效")
	}
	query := "SELECT id,problem_id,result,created_at FROM submissions WHERE 1=1"
	args := []any{}
	if problemID != "" {
		query += " AND problem_id=?"
		args = append(args, problemID)
	}
	if before > 0 {
		query += " AND id<?"
		args = append(args, before)
	}
	query += " ORDER BY id DESC LIMIT ?"
	args = append(args, limit+1)
	rows, err := s.db.Query(query, args...)
	if err != nil {
		return nil, false, err
	}
	defer rows.Close()
	items := []SubmissionSummary{}
	for rows.Next() {
		var sum SubmissionSummary
		var raw string
		if err = rows.Scan(&sum.ID, &sum.ProblemID, &raw, &sum.CreatedAt); err != nil {
			return nil, false, err
		}
		var result JudgeResult
		if err = decodeJSON([]byte(raw), &result); err != nil {
			return nil, false, err
		}
		sum.Status = result.Status
		sum.Passed = result.Passed
		sum.Total = result.Total
		sum.DurationMS = result.DurationMS
		items = append(items, sum)
	}
	if err = rows.Err(); err != nil {
		return nil, false, err
	}
	more := len(items) > limit
	if more {
		items = items[:limit]
	}
	return items, more, nil
}
func (s *Server) submissions(w http.ResponseWriter, r *http.Request) {
	query := r.URL.Query()
	for k, values := range query {
		if (k != "problemId" && k != "beforeId" && k != "limit") || len(values) != 1 {
			writeError(w, 400, "提交查询参数无效")
			return
		}
	}
	id := query.Get("problemId")
	if id != "" {
		if !idPattern.MatchString(id) {
			writeError(w, 400, "题目 ID 无效")
			return
		}
		if _, ok := s.requireProblem(w, id); !ok {
			return
		}
	}
	before := int64(0)
	if value, exists := query["beforeId"]; exists {
		n, err := strconv.ParseInt(value[0], 10, 64)
		if err != nil || n < 1 {
			writeError(w, 400, "beforeId 必须是正整数")
			return
		}
		before = n
	}
	limit := 20
	if value, exists := query["limit"]; exists {
		n, err := strconv.Atoi(value[0])
		if err != nil || n < 1 || n > 100 {
			writeError(w, 400, "limit 必须介于 1 和 100")
			return
		}
		limit = n
	}
	items, more, err := s.Store.ListSubmissions(id, before, limit)
	if err != nil {
		writeError(w, 500, err.Error())
		return
	}
	writeJSON(w, 200, map[string]any{"items": items, "hasMore": more})
}
