package app

import (
	"encoding/json"
	"math/big"
	"sort"
	"strings"
)

// 多解题按题意判断合法答案；普通题继续使用内容声明的比较模式。
func JudgeMatches(p Problem, input map[string]any, actual, expected any) bool {
	depth := 0
	typ := p.ReturnType
	for strings.HasPrefix(typ, "[]") {
		depth++
		typ = strings.TrimPrefix(typ, "[]")
	}
	if depth > 0 {
		actual = normalizeGoSlices(actual, depth)
		expected = normalizeGoSlices(expected, depth)
	}
	switch p.Number {
	case 5:
		return matchesOptimalSubstring(input, actual, expected, true)
	case 76:
		return matchesOptimalSubstring(input, actual, expected, false)
	case 108, 109:
		return matchesBalancedTree(input, actual, p.Number == 109)
	case 450:
		return matchesDeletedBST(input, actual)
	case 380:
		return matchesRandomizedSet(input, actual)
	case 162:
		return matchesPeak(input, actual)
	case 451:
		return matchesFrequency(input, actual)
	case 210:
		return matchesTopologicalOrder(input, actual)
	case 373:
		return matchesSmallestPairs(input, actual, expected)
	}
	return EqualJSON(actual, expected, p.JudgeMode)
}

// Go 的 nil slice 与空 slice 都表示空序列；仅按返回类型的切片层级归一化。
func normalizeGoSlices(v any, depth int) any {
	raw, err := json.Marshal(v)
	if err != nil {
		return v
	}
	var parsed any
	if decodeJSON(raw, &parsed) != nil {
		return v
	}
	var normalize func(any, int) any
	normalize = func(value any, n int) any {
		if n == 0 {
			return value
		}
		if value == nil {
			return []any{}
		}
		if array, ok := value.([]any); ok {
			for i, item := range array {
				array[i] = normalize(item, n-1)
			}
			return array
		}
		return value
	}
	return normalize(parsed, depth)
}
func typedJSON[T any](v any) (T, bool) {
	var out T
	b, err := json.Marshal(v)
	if err != nil {
		return out, false
	}
	err = json.Unmarshal(b, &out)
	return out, err == nil
}
func matchesPeak(input map[string]any, actual any) bool {
	nums, ok := typedJSON[[]int](input["nums"])
	index, valid := typedJSON[int](actual)
	if !ok || !valid || actual == nil || index < 0 || index >= len(nums) {
		return false
	}
	return (index == 0 || nums[index] > nums[index-1]) && (index == len(nums)-1 || nums[index] > nums[index+1])
}
func matchesFrequency(input map[string]any, actual any) bool {
	original, ok := input["s"].(string)
	answer, valid := actual.(string)
	if !ok || !valid || len(original) != len(answer) {
		return false
	}
	var want, got [256]int
	for i := range len(original) {
		want[original[i]]++
		got[answer[i]]++
	}
	if want != got {
		return false
	}
	var seen [256]bool
	last := len(original) + 1
	for i := 0; i < len(answer); {
		c := answer[i]
		if seen[c] {
			return false
		}
		seen[c] = true
		j := i + 1
		for j < len(answer) && answer[j] == c {
			j++
		}
		if j-i > last {
			return false
		}
		last = j - i
		i = j
	}
	return true
}
func matchesTopologicalOrder(input map[string]any, actual any) bool {
	n, ok := typedJSON[int](input["numCourses"])
	edges, valid := typedJSON[[][]int](input["prerequisites"])
	order, validOrder := typedJSON[[]int](actual)
	if !ok || !valid || !validOrder || n < 0 || n > 100000 {
		return false
	}
	for _, e := range edges {
		if len(e) != 2 || e[0] < 0 || e[0] >= n || e[1] < 0 || e[1] >= n {
			return false
		}
	}
	if len(order) == n {
		positions := make([]int, n)
		seen := make([]bool, n)
		for i, node := range order {
			if node < 0 || node >= n || seen[node] {
				return false
			}
			seen[node] = true
			positions[node] = i
		}
		for _, e := range edges {
			if positions[e[1]] >= positions[e[0]] {
				return false
			}
		}
		return true
	}
	if len(order) != 0 {
		return false
	}
	indegree := make([]int, n)
	next := make([][]int, n)
	for _, e := range edges {
		indegree[e[0]]++
		next[e[1]] = append(next[e[1]], e[0])
	}
	queue := []int{}
	for i, d := range indegree {
		if d == 0 {
			queue = append(queue, i)
		}
	}
	for i := 0; i < len(queue); i++ {
		for _, node := range next[queue[i]] {
			indegree[node]--
			if indegree[node] == 0 {
				queue = append(queue, node)
			}
		}
	}
	return len(queue) != n
}
func matchesSmallestPairs(input map[string]any, actual, expected any) bool {
	a, okA := typedJSON[[]int](input["nums1"])
	b, okB := typedJSON[[]int](input["nums2"])
	k, okK := typedJSON[int](input["k"])
	answer, ok := typedJSON[[][]int](actual)
	reference, okRef := typedJSON[[][]int](expected)
	if !okA || !okB || !okK || !ok || !okRef || k < 0 || len(answer) != min(k, len(a)*len(b)) || len(answer) != len(reference) {
		return false
	}
	countA, countB := map[int]int{}, map[int]int{}
	for _, n := range a {
		countA[n]++
	}
	for _, n := range b {
		countB[n]++
	}
	used := map[[2]int]int{}
	actualSums := []*big.Int{}
	expectedSums := []*big.Int{}
	for i, pair := range answer {
		if len(pair) != 2 || len(reference[i]) != 2 {
			return false
		}
		key := [2]int{pair[0], pair[1]}
		used[key]++
		if used[key] > countA[pair[0]]*countB[pair[1]] {
			return false
		}
		actualSums = append(actualSums, new(big.Int).Add(big.NewInt(int64(pair[0])), big.NewInt(int64(pair[1]))))
		expectedSums = append(expectedSums, new(big.Int).Add(big.NewInt(int64(reference[i][0])), big.NewInt(int64(reference[i][1]))))
	}
	sort.Slice(actualSums, func(i, j int) bool { return actualSums[i].Cmp(actualSums[j]) < 0 })
	sort.Slice(expectedSums, func(i, j int) bool { return expectedSums[i].Cmp(expectedSums[j]) < 0 })
	for i, n := range actualSums {
		if n.Cmp(expectedSums[i]) != 0 {
			return false
		}
	}
	return true
}
