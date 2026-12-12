# 共享接口合同

## 内容文件 Problem
每题独立 content/problems/<slug>.json。所有字段必需，参数名使用 camelCase，json 键与参数名一致。
```ts
type Problem = {
 id: string; number: number; title: string; englishTitle: string;
 topic: 'array'|'two-pointers'|'prefix-sum'|'sliding-window'|'binary-search'|'linked-list'|'stack'|'heap'|'tree'|'graph'|'backtracking'|'dp'|'greedy'|'bit'|'math'|'trie'|'design';
 difficulty: 'easy'|'medium'|'hard'; order: number; minutes: number;
 description: string; constraints: string[];
 story: string; intuition: string; invariant: string;
 walkthrough: {title:string; text:string}[];
 hints: string[]; pitfalls: string[];
 complexity: {time:string;space:string;explanation:string};
 functionName: string; parameters:{name:string;goType:string}[];
 returnType:string; inPlace?:string; judgeMode:'exact'|'unordered'|'unorderedNested'|'float';
 starterCode:string; referenceCode:string;
 visualization:'array'|'matrix'|'linked-list'|'tree'|'graph'|'stack'|'dp'|'backtracking';
 defaultInput: Record<string,unknown>;
 tests:{input:Record<string,unknown>;expected:unknown;name:string}[];
 quiz:{question:string;options:string[];answer:number;explanation:string};
};
```
- referenceCode 是完整函数及必要 helper，不含 package/import。公共预置 imports: fmt,sort,strings,strconv,math,unicode,unicode/utf8,container/heap。正常可访问标准库函数。
- 全局提供 `type ListNode struct { Val int; Next *ListNode }`、`type TreeNode struct { Val int; Left,Right *TreeNode }`。
- parameters 支持 int/int64/float64/bool/string/[]int/[][]int/[]string/[][]string/[]float64/*ListNode/*TreeNode；后两者输入分别为数字数组、层序含 null 数组。
- returnType 支持上述 JSON 型、*ListNode/*TreeNode；void 用空字符串并指定 inPlace（参数名）。推荐避免 void。
- 如题目不能自然表达为函数，可用操作序列参数表达；须准确描述自有练习合同。初版优先直接函数题。
- referenceCode 中每个 `trace("中文解释", map[string]any{...})` 必须单独一行，可使用 fmt.Sprintf。函数内部 helper trace 也有效。移除 trace 行得到供阅读和普通判题的纯函数代码。
- trace 在状态发生改变后记录，需初始/关键循环/完成帧。每题至少 3 类有意义的状态（初始、决策、结果），不是只在返回前补记录。
- 索引可包含 LeetCode 题号、标题、难度和链接。课程说明、解释、测试由本项目编写。

## Trace 状态
```ts
type TraceFrame = {index:number;line:number;message:string;state:TraceState};
type TraceState = {
 array?: (number|string)[]; auxiliary?: (number|string)[];
 pointers?: Record<string,number>; active?:number[]; done?:number[]; discarded?:number[];
 matrix?: (number|string)[][]; cell?:[number,number]; visited?:[number,number][];
 nodes?:{id:string;label:string;x?:number;y?:number;status?:string}[];
 edges?:{from:string;to:string;label?:string;active?:boolean}[];
 queue?: (number|string)[]; stack?: (number|string)[];
 variables?:Record<string,unknown>; result?:unknown; path?:(number|string)[];
};
```
解释、数组、变量统一来自此状态。ListNode/TreeNode 不直接放入 state（避免循环），自行用数值/节点数组。matrix 空行安全。非 ASCII 输入必须说明字节/字符合同。

## HTTP API
- GET /api/health -> {ok:true,docker:boolean,version:string}
- GET /api/problems -> {problems: ProblemSummary[]} (所有元数据，去掉 referenceCode、tests、starterCode、walkthrough 等正文大字段)
- GET /api/problems/{id} -> Problem（tests 仅前两个作为样例；referenceCode 移除 trace 后返回，另加 sampleTests）
- POST /api/trace/{id} {input:object} -> {frames:TraceFrame[],result:unknown,code:string,truncated:boolean}；line 为移除 trace 后 code 的 1 基行号。
- POST /api/run {problemId,code,input?} -> JudgeResult（自定义或前两个样例，不改变通过状态）
- POST /api/submit {problemId,code} -> JudgeResult（完整测试集，持久化提交；通过则更新 solvedAt）
- JudgeResult: {status:string,passed:number,total:number,durationMs:number,compileOutput?:string,error?:string,cases:{name:string,input:object,expected:unknown,actual?:unknown,status:string,error?:string}[],submissionId?:number}
- GET /api/progress -> {items:Progress[],submissions:SubmissionSummary[],submissionCount:number}（submissions 为最近200条，submissionCount 是全部记录总数）
- PUT /api/progress/{id} {viewed?:boolean,read?:boolean,bookmarked?:boolean,note?:string,draft?:string,mastery?:'new'|'learning'|'understood'|'mastered',reviewRating?:'again'|'hard'|'good'|'easy'} -> Progress
- Progress: {problemId,read,bookmarked,note,draft,draftSaved?:boolean,mastery,solvedAt?,lastViewedAt?,nextReviewAt?,reviewCount:number,updatedAt}
- GET /api/submissions?problemId=<可选>&beforeId=<可选正整数>&limit=20 -> {items:SubmissionSummary[],hasMore:boolean}；按 ID 倒序，limit 1..100。
- GET /api/submissions/{id} -> {id,problemId,code,result,createdAt}
- GET /api/backup -> 版本化JSON备份；POST /api/restore JSON -> {ok:true} 原子校验恢复，UI明确确认覆盖。
- 错误统一 {error:string} 与合适 HTTP status。客户端 fetch 支持 AbortSignal，重复运行禁用按钮。
- 启动默认 127.0.0.1:4317，开发网页127.0.0.1:5173。限制 Host、Origin/CSRF（同源及开发源），请求体限2MB，code限64KB。备份恢复端点例外限32MB，以保证较长提交历史可恢复。
- 新增接口时请同步更新本文档和前端调用，保持已有字段兼容。

## 最终判题与学习记录语义
- 162峰值、451按字符频率排序、210拓扑序、373最小k数对按输入验证任意合法答案，不锁定参考解法输出。普通无序答案按judgeMode比较。Go的nil切片按声明返回类型视为空序列；树的内部null仍表示缺失节点。
- viewed=true只更新最近浏览位置，不自动标记已读、通过或掌握。read与mastery独立；复习评分明确安排下一次回顾。
- 任意draft更新（包括空字符串）置draftSaved=true；旧非空草稿兼容。前端每题保存串行，未完成文本暂存浏览器本地，恢复成功后清除旧待存文本。
- 浏览器无法读取学习记录时阻止挂载笔记和代码编辑器，避免把加载失败误当成空记录。

## 扩充课程合同
- 新增题至少5个独立期望用例，默认输入有对应期望结果；原150题及学习记录保持不变。当前共 1,000 题、17 个专题。
- 零基础起步30题和面试核心120题由 `web/src/collections.ts` 维护，属于编辑精选顺序，不是实时公司面试频次。题库同时应用题单、专题、难度、学习状态与搜索。
- 5最长回文、76最小覆盖按合法子串与最优长度判断，允许同长不同正确答案。
- 108/109按中序等于输入且严格BST、平衡判断；450按原树中序删除key后的BST判断，不固定替换节点或树形。
- 380用ops和values操作序列，输出每次操作的int；insert/remove为1或0，getRandom允许当前任意集合成员，空集合约定-1。教学序列判题不检验概率分布。
- 其他设计题、循环或随机指针和图克隆使用题面声明的序列化合同；结构等价与对象别名的可验证范围在题面明确。
