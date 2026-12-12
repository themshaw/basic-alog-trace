package app

import "strings"

// 对长度最优的字符串答案检查性质，允许不同但同样最优的答案。
func matchesOptimalSubstring(input map[string]any, actual, expected any, palindrome bool) bool {
	s, ok := input["s"].(string)
	answer, valid := actual.(string)
	reference, known := expected.(string)
	if !ok || !valid || !known || len(answer) != len(reference) || !strings.Contains(s, answer) {
		return false
	}
	if palindrome {
		chars := []rune(answer)
		for i, j := 0, len(chars)-1; i < j; i, j = i+1, j-1 {
			if chars[i] != chars[j] {
				return false
			}
		}
		return true
	}
	// 空参考答案表示本组输入不存在覆盖，或目标本身为空。
	if answer == "" {
		return true
	}
	target, ok := input["t"].(string)
	if !ok {
		return false
	}
	need := map[rune]int{}
	for _, r := range target {
		need[r]++
	}
	for _, r := range answer {
		need[r]--
	}
	for _, count := range need {
		if count > 0 {
			return false
		}
	}
	return true
}

// 同一有序序列可能构造出多种正确树形，按中序值与平衡性质判定。
func matchesBalancedTree(input map[string]any, actual any, fromList bool) bool {
	key := "nums"
	if fromList {
		key = "head"
	}
	want, ok := typedJSON[[]int](input[key])
	if !ok {
		return false
	}
	order, valid := bstOrder(actual, true)
	return valid && sameInts(order, want)
}
func matchesDeletedBST(input map[string]any, actual any) bool {
	before, ok := bstOrder(input["root"], false)
	if !ok {
		return false
	}
	key, ok := typedJSON[int](input["key"])
	if !ok {
		return false
	}
	want := []int{}
	for _, v := range before {
		if v != key {
			want = append(want, v)
		}
	}
	order, valid := bstOrder(actual, false)
	return valid && sameInts(order, want)
}
func sameInts(a, b []int) bool {
	if len(a) != len(b) {
		return false
	}
	for i := range a {
		if a[i] != b[i] {
			return false
		}
	}
	return true
}

// 层序输入不允许父节点不存在时留下孤立后代；尾部空槽允许省略。
func bstOrder(value any, balanced bool) ([]int, bool) {
	values, ok := typedJSON[[]*int](value)
	if !ok {
		return nil, false
	}
	type node struct {
		value       int
		left, right *node
	}
	var root *node
	if len(values) > 0 && values[0] != nil {
		root = &node{value: *values[0]}
	}
	if root == nil {
		for _, v := range values {
			if v != nil {
				return nil, false
			}
		}
		return []int{}, true
	}
	queue := []*node{root}
	index := 1
	for i := 0; i < len(queue); i++ {
		for side := 0; side < 2 && index < len(values); side++ {
			v := values[index]
			index++
			if v == nil {
				continue
			}
			child := &node{value: *v}
			if side == 0 {
				queue[i].left = child
			} else {
				queue[i].right = child
			}
			queue = append(queue, child)
		}
	}
	for ; index < len(values); index++ {
		if values[index] != nil {
			return nil, false
		}
	}
	order := []int{}
	var walk func(*node) int
	walk = func(n *node) int {
		if n == nil {
			return 0
		}
		l := walk(n.left)
		order = append(order, n.value)
		r := walk(n.right)
		if l < 0 || r < 0 || (balanced && (l-r > 1 || r-l > 1)) {
			return -1
		}
		return max(l, r) + 1
	}
	if walk(root) < 0 {
		return nil, false
	}
	for i, v := range order {
		if i > 0 && order[i-1] >= v {
			return nil, false
		}
	}
	return order, true
}

// getRandom 的随机性不应被固定参考序列误判；只允许返回当前集合成员。
func matchesRandomizedSet(input map[string]any, actual any) bool {
	ops, ok := typedJSON[[]string](input["ops"])
	if !ok {
		return false
	}
	values, ok := typedJSON[[]int](input["values"])
	if !ok || len(values) != len(ops) {
		return false
	}
	answer, ok := typedJSON[[]int](actual)
	if !ok || len(answer) != len(ops) {
		return false
	}
	set := map[int]bool{}
	for i, op := range ops {
		v := values[i]
		expected := 0
		switch op {
		case "insert":
			if !set[v] {
				expected = 1
			}
			set[v] = true
		case "remove":
			if set[v] {
				expected = 1
			}
			delete(set, v)
		case "getRandom":
			if len(set) == 0 {
				if answer[i] != -1 {
					return false
				}
			} else if !set[answer[i]] {
				return false
			}
			continue
		default:
			return false
		}
		if answer[i] != expected {
			return false
		}
	}
	return true
}
