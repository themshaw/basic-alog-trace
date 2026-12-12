package app

import "testing"

func TestSemanticJudgesAcceptAlternativeSolutions(t *testing.T) {
	tests := []struct {
		name             string
		number           int
		input            map[string]any
		actual, expected any
		want             bool
	}{
		{"another peak", 162, map[string]any{"nums": []int{1, 3, 2, 5, 1}}, 1, 3, true},
		{"valley rejected", 162, map[string]any{"nums": []int{1, 3, 2, 5, 1}}, 2, 3, false},
		{"peak out of bounds", 162, map[string]any{"nums": []int{1, 3, 2}}, 3, 1, false},
		{"frequency tie", 451, map[string]any{"s": "tree"}, "eetr", "eert", true},
		{"frequency must decrease", 451, map[string]any{"s": "tree"}, "tree", "eert", false},
		{"same char must form one block", 451, map[string]any{"s": "aabb"}, "abab", "aabb", false},
		{"wrong characters", 451, map[string]any{"s": "aabb"}, "aacc", "aabb", false},
		{"alternate topological order", 210, map[string]any{"numCourses": 3, "prerequisites": [][]int{{2, 0}, {2, 1}}}, []int{1, 0, 2}, []int{0, 1, 2}, true},
		{"invalid prerequisite order", 210, map[string]any{"numCourses": 3, "prerequisites": [][]int{{2, 0}, {2, 1}}}, []int{2, 0, 1}, []int{0, 1, 2}, false},
		{"cycle empty", 210, map[string]any{"numCourses": 2, "prerequisites": [][]int{{0, 1}, {1, 0}}}, []int{}, []int{}, true},
		{"acyclic empty rejected", 210, map[string]any{"numCourses": 2, "prerequisites": [][]int{}}, []int{}, []int{0, 1}, false},
		{"pair boundary tie", 373, map[string]any{"nums1": []int{1, 2}, "nums2": []int{1, 2}, "k": 2}, [][]int{{1, 1}, {2, 1}}, [][]int{{1, 1}, {1, 2}}, true},
		{"duplicate pair exceeds input multiplicity", 373, map[string]any{"nums1": []int{1, 2}, "nums2": []int{1, 2}, "k": 2}, [][]int{{1, 1}, {1, 1}}, [][]int{{1, 1}, {1, 2}}, false},
		{"pair sum too large", 373, map[string]any{"nums1": []int{1, 2}, "nums2": []int{1, 2}, "k": 2}, [][]int{{1, 1}, {2, 2}}, [][]int{{1, 1}, {1, 2}}, false},
		{"pair member absent", 373, map[string]any{"nums1": []int{1, 2}, "nums2": []int{1, 2}, "k": 2}, [][]int{{1, 1}, {0, 3}}, [][]int{{1, 1}, {1, 2}}, false},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := JudgeMatches(Problem{Number: tt.number, JudgeMode: "exact"}, tt.input, tt.actual, tt.expected); got != tt.want {
				t.Fatalf("got %v want %v", got, tt.want)
			}
		})
	}
}

func TestNilGoSlicesMatchEmptyJSONArrays(t *testing.T) {
	if !JudgeMatches(Problem{Number: 349, ReturnType: "[]int", JudgeMode: "unordered"}, nil, []int(nil), []int{}) {
		t.Fatal("nil []int must represent an empty answer")
	}
	if !JudgeMatches(Problem{ReturnType: "[][]int", JudgeMode: "exact"}, nil, [][]int{nil, {1}}, [][]int{{}, {1}}) {
		t.Fatal("nested nil Go slices must match empty rows")
	}
	if JudgeMatches(Problem{ReturnType: "*TreeNode", JudgeMode: "exact"}, nil, []any{1, nil, 2}, []any{1, 2}) {
		t.Fatal("meaningful tree null child must not be removed")
	}
}
