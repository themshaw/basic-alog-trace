package app

import "testing"

func TestExpansionSemanticAnswers(t *testing.T) {
	tests := []struct {
		name             string
		number           int
		input            map[string]any
		actual, expected any
		want             bool
	}{
		{"delete loses nodes", 450, map[string]any{"root": []any{2, 1, 3}, "key": 1}, []any{2}, []any{2, nil, 3}, false},
		{"delete wrong ordering", 450, map[string]any{"root": []any{2, 1, 3}, "key": 1}, []any{2, 3}, []any{2, nil, 3}, false},
		{"delete only node", 450, map[string]any{"root": []any{2}, "key": 2}, []any{}, []any{}, true},
		{"palindrome tie", 5, map[string]any{"s": "babad"}, "aba", "bab", true},
		{"short palindrome", 5, map[string]any{"s": "babad"}, "a", "bab", false},
		{"not palindrome", 5, map[string]any{"s": "babad"}, "bad", "bab", false},
		{"foreign palindrome", 5, map[string]any{"s": "babad"}, "ccc", "bab", false},
		{"cover tie", 76, map[string]any{"s": "abxxba", "t": "ab"}, "ba", "ab", true},
		{"cover multiplicity", 76, map[string]any{"s": "aabb", "t": "aab"}, "abb", "aab", false},
		{"cover missing", 76, map[string]any{"s": "abc", "t": "d"}, "", "", true},
		{"alternative balanced root", 108, map[string]any{"nums": []int{1, 2}}, []any{2, 1}, []any{1, nil, 2}, true},
		{"wrong inorder", 108, map[string]any{"nums": []int{1, 2}}, []any{2, nil, 1}, []any{1, nil, 2}, false},
		{"unbalanced chain", 108, map[string]any{"nums": []int{1, 2, 3}}, []any{1, nil, 2, nil, 3}, []any{2, 1, 3}, false},
		{"orphan node", 108, map[string]any{"nums": []int{1}}, []any{1, nil, nil, 2}, []any{1}, false},
		{"list alternative root", 109, map[string]any{"head": []int{1, 2}}, []any{2, 1}, []any{1, nil, 2}, true},
		{"empty balanced", 108, map[string]any{"nums": []int{}}, []any{}, []any{}, true},
		{"random alternative", 380, map[string]any{"ops": []string{"insert", "insert", "getRandom", "remove", "getRandom"}, "values": []int{2, 7, 0, 2, 0}}, []int{1, 1, 7, 1, 7}, []int{1, 1, 2, 1, 7}, true},
		{"random removed value", 380, map[string]any{"ops": []string{"insert", "insert", "remove", "getRandom"}, "values": []int{2, 7, 2, 0}}, []int{1, 1, 1, 2}, []int{1, 1, 1, 7}, false},
		{"empty random sentinel", 380, map[string]any{"ops": []string{"getRandom"}, "values": []int{0}}, []int{-1}, []int{-1}, true},
		{"minus one is a member", 380, map[string]any{"ops": []string{"insert", "getRandom"}, "values": []int{-1, 0}}, []int{1, -1}, []int{1, -1}, true},
		{"duplicate insert and remove", 380, map[string]any{"ops": []string{"insert", "insert", "remove", "remove", "getRandom"}, "values": []int{7, 7, 7, 7, 0}}, []int{1, 0, 1, 0, -1}, []int{1, 0, 1, 0, -1}, true},
		{"missing operation result", 380, map[string]any{"ops": []string{"insert", "getRandom"}, "values": []int{7, 0}}, []int{1}, []int{1, 7}, false},
	}
	tests = append(tests, struct {
		name             string
		number           int
		input            map[string]any
		actual, expected any
		want             bool
	}{"BST predecessor replacement", 450, map[string]any{"root": []any{5, 3, 6, 2, 4, nil, 7}, "key": 3}, []any{5, 2, 6, nil, 4, nil, 7}, []any{5, 4, 6, 2, nil, nil, 7}, true})

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := JudgeMatches(Problem{Number: tt.number, JudgeMode: "exact"}, tt.input, tt.actual, tt.expected); got != tt.want {
				t.Fatalf("got %v want %v", got, tt.want)
			}
		})
	}
}
