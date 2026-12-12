package app

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
)

var idPattern = regexp.MustCompile(`^[a-z0-9][a-z0-9-]{0,99}$`)
var identPattern = regexp.MustCompile(`^[a-zA-Z_][a-zA-Z0-9_]*$`)
var supportedTypes = map[string]bool{"int": true, "int64": true, "float64": true, "bool": true, "string": true, "[]int": true, "[][]int": true, "[]string": true, "[][]string": true, "[]float64": true, "*ListNode": true, "*TreeNode": true}

func LoadProblems(dir string) ([]Problem, error) {
	files, err := filepath.Glob(filepath.Join(dir, "*.json"))
	if err != nil {
		return nil, err
	}
	ps := make([]Problem, 0, len(files))
	seen := map[string]bool{}
	for _, file := range files {
		b, err := os.ReadFile(file)
		if err != nil {
			return nil, err
		}
		var p Problem
		decoder := json.NewDecoder(bytes.NewReader(b))
		decoder.UseNumber()
		if err = decoder.Decode(&p); err != nil {
			return nil, fmt.Errorf("%s: %w", filepath.Base(file), err)
		}
		if !idPattern.MatchString(p.ID) || seen[p.ID] {
			return nil, fmt.Errorf("课程 ID 无效或重复: %s", p.ID)
		}
		seen[p.ID] = true
		ps = append(ps, p)
	}
	sort.Slice(ps, func(i, j int) bool {
		if ps[i].Order == ps[j].Order {
			return ps[i].ID < ps[j].ID
		}
		return ps[i].Order < ps[j].Order
	})
	return ps, nil
}

func CleanCode(code string) (string, map[int]int) {
	lines := strings.Split(code, "\n")
	out := []string{}
	mapping := map[int]int{}
	cleanLine := 0
	for i, line := range lines {
		if strings.HasPrefix(strings.TrimSpace(line), "trace(") {
			mapping[i+1] = max(1, cleanLine)
			continue
		}
		out = append(out, line)
		cleanLine++
		mapping[i+1] = cleanLine
	}
	return strings.Join(out, "\n"), mapping
}

func Summary(p Problem) map[string]any {
	return map[string]any{"id": p.ID, "number": p.Number, "title": p.Title, "englishTitle": p.EnglishTitle, "topic": p.Topic, "difficulty": p.Difficulty, "order": p.Order, "minutes": p.Minutes, "visualization": p.Visualization, "complexity": p.Complexity}
}
