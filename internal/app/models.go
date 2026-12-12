package app

import "encoding/json"

type Parameter struct {
	Name   string `json:"name"`
	GoType string `json:"goType"`
}
type TestCase struct {
	Input    map[string]any `json:"input"`
	Expected any            `json:"expected"`
	Name     string         `json:"name"`
}
type Problem struct {
	ID            string              `json:"id"`
	Number        int                 `json:"number"`
	Title         string              `json:"title"`
	EnglishTitle  string              `json:"englishTitle"`
	Topic         string              `json:"topic"`
	Difficulty    string              `json:"difficulty"`
	Order         int                 `json:"order"`
	Minutes       int                 `json:"minutes"`
	Description   string              `json:"description"`
	Constraints   []string            `json:"constraints"`
	Story         string              `json:"story"`
	Intuition     string              `json:"intuition"`
	Invariant     string              `json:"invariant"`
	Walkthrough   []map[string]string `json:"walkthrough"`
	Hints         []string            `json:"hints"`
	Pitfalls      []string            `json:"pitfalls"`
	Complexity    map[string]string   `json:"complexity"`
	FunctionName  string              `json:"functionName"`
	Parameters    []Parameter         `json:"parameters"`
	ReturnType    string              `json:"returnType"`
	InPlace       string              `json:"inPlace,omitempty"`
	JudgeMode     string              `json:"judgeMode"`
	StarterCode   string              `json:"starterCode"`
	ReferenceCode string              `json:"referenceCode"`
	Visualization string              `json:"visualization"`
	DefaultInput  map[string]any      `json:"defaultInput"`
	Tests         []TestCase          `json:"tests"`
	Quiz          json.RawMessage     `json:"quiz"`
}
type Progress struct {
	ProblemID    string `json:"problemId"`
	Read         bool   `json:"read"`
	Bookmarked   bool   `json:"bookmarked"`
	Note         string `json:"note"`
	Draft        string `json:"draft"`
	DraftSaved   bool   `json:"draftSaved,omitempty"`
	Mastery      string `json:"mastery"`
	SolvedAt     string `json:"solvedAt,omitempty"`
	LastViewedAt string `json:"lastViewedAt,omitempty"`
	NextReviewAt string `json:"nextReviewAt,omitempty"`
	ReviewCount  int    `json:"reviewCount"`
	UpdatedAt    string `json:"updatedAt"`
}
type ProgressPatch struct {
	Viewed       *bool   `json:"viewed"`
	Read         *bool   `json:"read"`
	Bookmarked   *bool   `json:"bookmarked"`
	Note         *string `json:"note"`
	Draft        *string `json:"draft"`
	Mastery      *string `json:"mastery"`
	ReviewRating *string `json:"reviewRating"`
}
type CaseResult struct {
	Name     string         `json:"name"`
	Input    map[string]any `json:"input"`
	Expected any            `json:"expected"`
	Actual   any            `json:"actual"`
	Status   string         `json:"status"`
	Error    string         `json:"error,omitempty"`
}
type JudgeResult struct {
	Status        string       `json:"status"`
	Passed        int          `json:"passed"`
	Total         int          `json:"total"`
	DurationMS    int64        `json:"durationMs"`
	CompileOutput string       `json:"compileOutput,omitempty"`
	Error         string       `json:"error,omitempty"`
	Cases         []CaseResult `json:"cases"`
	SubmissionID  int64        `json:"submissionId,omitempty"`
}
type Submission struct {
	ID        int64       `json:"id"`
	ProblemID string      `json:"problemId"`
	Code      string      `json:"code"`
	Result    JudgeResult `json:"result"`
	CreatedAt string      `json:"createdAt"`
}
type SubmissionSummary struct {
	ID         int64  `json:"id"`
	ProblemID  string `json:"problemId"`
	Status     string `json:"status"`
	Passed     int    `json:"passed"`
	Total      int    `json:"total"`
	DurationMS int64  `json:"durationMs"`
	CreatedAt  string `json:"createdAt"`
}
type Backup struct {
	Version     int          `json:"version"`
	ExportedAt  string       `json:"exportedAt"`
	Items       []Progress   `json:"items"`
	Submissions []Submission `json:"submissions"`
}
type TraceFrame struct {
	Index   int             `json:"index"`
	Line    int             `json:"line"`
	Message string          `json:"message"`
	State   json.RawMessage `json:"state"`
}
type TraceResult struct {
	Frames    []TraceFrame `json:"frames"`
	Result    any          `json:"result"`
	Code      string       `json:"code"`
	Truncated bool         `json:"truncated"`
}
