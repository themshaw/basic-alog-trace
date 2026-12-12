package app

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"math/big"
	"reflect"
	"sort"
	"strconv"
	"strings"
)

func ValidateInput(p Problem, input map[string]any, trace bool) error {
	if input == nil {
		return errors.New("输入必须是 JSON 对象")
	}
	if len(input) != len(p.Parameters) {
		return errors.New("输入字段必须与函数参数一致")
	}
	b, _ := json.Marshal(input)
	if len(b) > 65536 {
		return errors.New("输入超过 64KB")
	}
	if trace && inputSize(input) > 400 {
		return errors.New("动画输入规模超过 400，请缩短数组、矩阵或字符串")
	}
	for _, param := range p.Parameters {
		v, ok := input[param.Name]
		if !ok {
			return fmt.Errorf("缺少参数 %s", param.Name)
		}
		data, err := json.Marshal(v)
		if err != nil {
			return err
		}
		var dest any
		switch param.GoType {
		case "int":
			dest = new(int)
		case "int64":
			dest = new(int64)
		case "float64":
			dest = new(float64)
		case "bool":
			dest = new(bool)
		case "string":
			dest = new(string)
		case "[]int", "*ListNode":
			dest = new([]int)
		case "[][]int":
			dest = new([][]int)
		case "[]string":
			dest = new([]string)
		case "[][]string":
			dest = new([][]string)
		case "[]float64":
			dest = new([]float64)
		case "*TreeNode":
			dest = new([]*int)
		default:
			return fmt.Errorf("不支持参数类型 %s", param.GoType)
		}
		if err = json.Unmarshal(data, dest); err != nil {
			return fmt.Errorf("参数 %s 需要 %s", param.Name, param.GoType)
		}
		if string(data) == "null" && !strings.HasPrefix(param.GoType, "[]") && !strings.HasPrefix(param.GoType, "*") {
			return fmt.Errorf("参数 %s 不能为 null", param.Name)
		}
	}
	return nil
}
func inputSize(v any) int {
	rv := reflect.ValueOf(v)
	if !rv.IsValid() {
		return 1
	}
	switch rv.Kind() {
	case reflect.Interface, reflect.Pointer:
		if rv.IsNil() {
			return 1
		}
		return inputSize(rv.Elem().Interface())
	case reflect.String:
		return rv.Len()
	case reflect.Map:
		n := 0
		iter := rv.MapRange()
		for iter.Next() {
			n += inputSize(iter.Value().Interface())
		}
		return n
	case reflect.Array, reflect.Slice:
		n := 0
		for i := 0; i < rv.Len(); i++ {
			n += inputSize(rv.Index(i).Interface())
		}
		return n
	}
	return 1
}

func BuildDriver(p Problem, code string, cases []TestCase, tracing bool) (string, string, error) {
	if len(code) > 65536 {
		return "", "", errors.New("代码不能超过 64KB")
	}
	if !identPattern.MatchString(p.FunctionName) {
		return "", "", errors.New("函数名无效")
	}
	if p.ReturnType != "" && !supportedTypes[p.ReturnType] {
		return "", "", errors.New("返回值类型无效")
	}
	clean, mapping := CleanCode(code)
	if !tracing {
		code = clean
	}
	var body strings.Builder
	args := []string{}
	seen := map[string]bool{}
	for i, param := range p.Parameters {
		if !identPattern.MatchString(param.Name) || !supportedTypes[param.GoType] || seen[param.Name] {
			return "", "", errors.New("函数参数定义无效")
		}
		seen[param.Name] = true
		name := fmt.Sprintf("arg%d", i)
		args = append(args, name)
		typ := param.GoType
		if typ == "*ListNode" {
			typ = "[]int"
		}
		if typ == "*TreeNode" {
			typ = "[]*int"
		}
		fmt.Fprintf(&body, "var %sInput %s; mustDecode(in[%q], &%sInput)\n", name, typ, param.Name, name)
		if param.GoType == "*ListNode" {
			fmt.Fprintf(&body, "%s := decodeList(%sInput)\n", name, name)
		} else if param.GoType == "*TreeNode" {
			fmt.Fprintf(&body, "%s := decodeTree(%sInput)\n", name, name)
		} else {
			fmt.Fprintf(&body, "%s := %sInput\n", name, name)
		}
	}
	call := fmt.Sprintf("%s(%s)", p.FunctionName, strings.Join(args, ","))
	resultType := p.ReturnType
	if p.ReturnType == "" {
		fmt.Fprintf(&body, "%s\n", call)
		found := false
		for i, param := range p.Parameters {
			if param.Name == p.InPlace {
				call = args[i]
				resultType = param.GoType
				found = true
			}
		}
		if !found {
			return "", "", errors.New("void 函数必须指定 inPlace 参数")
		}
	}
	if resultType == "*ListNode" {
		call = "encodeList(" + call + ")"
	}
	if resultType == "*TreeNode" {
		call = "encodeTree(" + call + ")"
	}
	fmt.Fprintf(&body, "return %s", call)
	inputs := make([]map[string]any, 0, len(cases))
	for _, c := range cases {
		if err := ValidateInput(p, c.Input, tracing); err != nil {
			return "", "", err
		}
		inputs = append(inputs, c.Input)
	}
	inputJSON, err := json.Marshal(inputs)
	if err != nil {
		return "", "", err
	}
	lineMap, _ := json.Marshal(mapping)
	source := driverPrelude + "\n//line solution.go:1\n" + code + "\n//line driver.go:1\n" + driverHelpers + "\nfunc invoke(in map[string]json.RawMessage) any {\n" + body.String() + "\n}\n"
	source += fmt.Sprintf("func main(){ tracing = %t; json.Unmarshal([]byte(%s), &lineMap); var inputs []map[string]json.RawMessage; if err:=json.Unmarshal([]byte(%s),&inputs);err!=nil{panic(err)}; results:=make([]caseOutput,0,len(inputs)); for _,in:=range inputs { results=append(results,safely(in)) }; out:=map[string]any{\"cases\":results,\"frames\":frames,\"truncated\":truncated}; data,err:=json.Marshal(out);if err!=nil{panic(err)};fmt.Fprintln(os.Stderr,\"__ALGO_PROTOCOL__\"+string(data)) }\n", tracing, strconv.Quote(string(lineMap)), strconv.Quote(string(inputJSON)))
	return source, clean, nil
}

const driverPrelude = `package main
import (
 "fmt"
 "sort"
 "strings"
 "strconv"
 "math"
 "unicode"
 "unicode/utf8"
 "container/heap"
 "encoding/json"
 "os"
 "runtime"
)
var _ = fmt.Sprint
var _ = sort.Ints
var _ = strings.Contains
var _ = strconv.Itoa
var _ = math.Abs
var _ = unicode.IsLetter
var _ = utf8.RuneCountInString
var _ heap.Interface
type ListNode struct { Val int; Next *ListNode }
type TreeNode struct { Val int; Left,Right *TreeNode }
`
const driverHelpers = `
type traceFrame struct { Index int ` + "`json:\"index\"`" + `; Line int ` + "`json:\"line\"`" + `; Message string ` + "`json:\"message\"`" + `; State json.RawMessage ` + "`json:\"state\"`" + ` }
var frames = []traceFrame{}
var tracing bool
var truncated bool
var traceBytes int
var lineMap map[int]int
func trace(message string,state map[string]any) {if !tracing{return};if len(frames)>=1200 {truncated=true;return};data,err:=json.Marshal(state);if err!=nil{panic("trace 状态不能序列化: "+err.Error())};traceBytes+=len(data);if traceBytes>1500000 {truncated=true;return};_,_,line,_:=runtime.Caller(1);frames=append(frames,traceFrame{len(frames),lineMap[line],message,json.RawMessage(data)})}
func mustDecode(raw json.RawMessage,out any){if err:=json.Unmarshal(raw,out);err!=nil{panic(err)}}
func decodeList(nums []int)*ListNode{dummy:=&ListNode{};tail:=dummy;for _,n:=range nums{tail.Next=&ListNode{Val:n};tail=tail.Next};return dummy.Next}
func encodeList(head *ListNode)[]int{out:=[]int{};seen:=map[*ListNode]bool{};for head!=nil{if seen[head]||len(out)>10000{panic("链表输出存在环或过长")};seen[head]=true;out=append(out,head.Val);head=head.Next};return out}
func decodeTree(nums []*int)*TreeNode{if len(nums)==0||nums[0]==nil{return nil};root:=&TreeNode{Val:*nums[0]};queue:=[]*TreeNode{root};i:=1;for len(queue)>0&&i<len(nums){n:=queue[0];queue=queue[1:];if nums[i]!=nil{n.Left=&TreeNode{Val:*nums[i]};queue=append(queue,n.Left)};i++;if i<len(nums){if nums[i]!=nil{n.Right=&TreeNode{Val:*nums[i]};queue=append(queue,n.Right)};i++}};return root}
func encodeTree(root *TreeNode)[]any{out:=[]any{};if root==nil{return out};queue:=[]*TreeNode{root};seen:=map[*TreeNode]bool{};for len(queue)>0{n:=queue[0];queue=queue[1:];if n==nil{out=append(out,nil);continue};if seen[n]||len(out)>20000{panic("树输出存在环或过长")};seen[n]=true;out=append(out,n.Val);queue=append(queue,n.Left,n.Right)};for len(out)>0&&out[len(out)-1]==nil{out=out[:len(out)-1]};return out}
type caseOutput struct { Actual any ` + "`json:\"actual\"`" + `; Error string ` + "`json:\"error,omitempty\"`" + ` }
func safely(in map[string]json.RawMessage)(out caseOutput){defer func(){if err:=recover();err!=nil{out.Error=fmt.Sprint(err)}}();out.Actual=invoke(in);return}
`

func EqualJSON(actual, expected any, mode string) bool {
	a, _ := json.Marshal(actual)
	b, _ := json.Marshal(expected)
	var av, bv any
	ad := json.NewDecoder(bytes.NewReader(a))
	ad.UseNumber()
	bd := json.NewDecoder(bytes.NewReader(b))
	bd.UseNumber()
	if ad.Decode(&av) != nil || bd.Decode(&bv) != nil {
		return false
	}
	if mode == "float" {
		return floatEqual(av, bv)
	}
	av = normalizeNumbers(av)
	bv = normalizeNumbers(bv)
	if mode == "unordered" || mode == "unorderedNested" {
		av = normalizeOrder(av, mode == "unorderedNested")
		bv = normalizeOrder(bv, mode == "unorderedNested")
	}
	return reflect.DeepEqual(av, bv)
}

type preciseNumber string

func normalizeNumbers(v any) any {
	switch value := v.(type) {
	case json.Number:
		r, ok := new(big.Rat).SetString(string(value))
		if ok {
			return preciseNumber(r.RatString())
		}
		return preciseNumber(value)
	case []any:
		for i, x := range value {
			value[i] = normalizeNumbers(x)
		}
		return value
	case map[string]any:
		for k, x := range value {
			value[k] = normalizeNumbers(x)
		}
		return value
	}
	return v
}
func normalizeOrder(v any, nested bool) any {
	xs, ok := v.([]any)
	if !ok {
		return v
	}
	if nested {
		for i, x := range xs {
			xs[i] = normalizeOrder(x, true)
		}
	}
	sort.SliceStable(xs, func(i, j int) bool {
		a, _ := json.Marshal(xs[i])
		b, _ := json.Marshal(xs[j])
		return string(a) < string(b)
	})
	return xs
}
func floatEqual(a, b any) bool {
	an, ok := a.(json.Number)
	if ok {
		bn, ok := b.(json.Number)
		af, ae := an.Float64()
		bf, be := bn.Float64()
		return ok && ae == nil && be == nil && math.Abs(af-bf) <= 1e-6*math.Max(1, math.Abs(bf))
	}
	as, ok := a.([]any)
	if ok {
		bs, ok := b.([]any)
		if !ok || len(as) != len(bs) {
			return false
		}
		for i := range as {
			if !floatEqual(as[i], bs[i]) {
				return false
			}
		}
		return true
	}
	return reflect.DeepEqual(a, b)
}
