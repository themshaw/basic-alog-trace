from common import add
add(113,'path-sum-ii','路径总和 II','Path Sum II','backtracking',[('root','*TreeNode'),('targetSum','int')],'[][]int',[
 ([[5,4,8,11,None,13,4,7,2,None,None,5,1],22],[[5,4,11,2],[5,8,4,5]],'两条叶子路径'),([[1,2,3],3],[[1,2]],'左叶子'),([[],0],[],'空树'),([[1],1],[[1]],'根即叶子'),([[1,2],1],[],'不能停在非叶子')],
'找出所有从根节点到叶子节点且节点值之和等于targetSum的路径。输出每条路径的节点值，路径内部顺序必须从根到叶子。',
'沿树的一条岔路记账，走到尽头再检查总金额；返回岔路口时撤回刚经过的节点。','只有叶子才能完成一条根到叶路径；回溯路径在每条支路间共享，但保存答案时必须复制。','path始终是从根到当前节点的路径，sum恰为这条路径的总和。',
['进入节点：加入路径并累加节点值。','到叶子核对：两个孩子都为空且总和匹配时复制path。','回退现场：探索孩子后弹出当前节点，恢复父节点路径。'],['达到目标就提前停止，可能接受非叶子路径。','直接保存共享切片会被后续回溯修改。'],('O(n²)','O(h)，不含答案','每节点访问一次，复制输出路径最坏合计O(n²)，递归深度h。'),'''
func solve(root *TreeNode,targetSum int) [][]int {
 out:=[][]int{};path:=[]int{};var dfs func(*TreeNode,int)
 dfs=func(n *TreeNode,sum int){if n==nil{return};path=append(path,n.Val);sum+=n.Val
 trace("进入一个节点，把它加入当前根到此处的路径",map[string]any{"path":path,"variables":map[string]any{"路径和":sum,"目标":targetSum}})
 if n.Left==nil&&n.Right==nil&&sum==targetSum {out=append(out,append([]int{},path...))};dfs(n.Left,sum);dfs(n.Right,sum);path=path[:len(path)-1]
 trace("离开分支，撤销当前节点，回到父节点",map[string]any{"path":path})
 };dfs(root,0);return out
}''',judge='unordered',constraints='节点数≤1000；节点值和目标可为负数，绝对值≤10000',visual='backtracking')
add(47,'permutations-ii','全排列 II','Permutations II','backtracking',[('nums','[]int')],'[][]int',[
 ([[1,1,2]],[[1,1,2],[1,2,1],[2,1,1]],'重复值去重'),([[1]],[[1]],'单元素'),([[2,2]],[[2,2]],'完全相同'),([[]],[[]],'空排列'),([[1,2]],[[1,2],[2,1]],'无重复')],
'数组可能包含重复数字，返回所有不同的全排列。每个下标恰好使用一次，输出不重复的数值排列。',
'拿两张一模一样的牌交换位置，并不能产生新的牌面；同一层选择时只让第一张未用的重复牌出场。','排序把相等值聚在一起；同层跳过前一个相等且尚未使用的元素，仍允许同一排列连续用多个副本。','used记录当前路径选过的下标，同层相等值只启动一个等价分支。',
['排序并标记：准备used与当前path。','去掉等价起点：当前值等于前值且前值未用时跳过。','选择再撤回：排列长度达到n时复制答案，否则继续搜索。'],['全局跳过所有重复值，会丢失必须使用的副本。','只按数值设置used会混淆不同下标。'],('O(n·n!)','O(n)，不含答案','最坏无重复时枚举n!条排列，每次复制n个数。'),'''
func solve(nums []int) [][]int {
 sort.Ints(nums);out:=[][]int{};used:=make([]bool,len(nums));path:=[]int{};var dfs func()
 dfs=func(){if len(path)==len(nums){out=append(out,append([]int{},path...));return};for i:=range nums{if used[i]||(i>0&&nums[i]==nums[i-1]&&!used[i-1]){continue};used[i]=true;path=append(path,nums[i])
 trace("同层相同值只展开一个分支，选入当前数字",map[string]any{"array":nums,"path":path,"active":[]int{i}})
 dfs();path=path[:len(path)-1];used[i]=false
 trace("撤销选择，尝试同层下一个不同方案",map[string]any{"array":nums,"path":path})
 }};dfs();return out
}''',judge='unordered',constraints='0≤数组长度≤8；值在-10到10之间',visual='backtracking')
queen='''
func solve(n int) [][]string {
 out:=[][]string{};cols:=make([]bool,n);d1,d2:=map[int]bool{},map[int]bool{};positions:=[]int{};var dfs func(int)
 dfs=func(row int){if row==n{board:=[]string{};for _,c:=range positions{board=append(board,strings.Repeat(".",c)+"Q"+strings.Repeat(".",n-c-1))};out=append(out,board);return};for c:=0;c<n;c++{if cols[c]||d1[row-c]||d2[row+c]{continue};cols[c]=true;d1[row-c]=true;d2[row+c]=true;positions=append(positions,c)
 trace("这一列和两条斜线都空闲，可以放置皇后",map[string]any{"path":positions,"variables":map[string]any{"当前行":row,"放置列":c}})
 dfs(row+1);positions=positions[:len(positions)-1];cols[c]=false;delete(d1,row-c);delete(d2,row+c)
 trace("撤下皇后，恢复这一列和斜线的可用状态",map[string]any{"path":positions})
 }};dfs(0);return out
}'''
qlesson=('每一行只住一位皇后，选房间之前先检查同列和两条斜线上是否已有邻居。','每行固定一个皇后后，只需检查列、行减列、行加列三个标识，不必扫描整个棋盘。','进入第row行时，前row行各有一个互不攻击的皇后。',['按行放置：当前层只决定这一行的列。','检查三种冲突：列号、row-col、row+col均未占用才能选。','回溯释放：返回时把本次占用的列和斜线恢复。'],['只检查同列会漏掉斜线攻击。','回溯时忘记释放占用标记会误删后续合法方案。'])
add(51,'n-queens','N 皇后','N-Queens','backtracking',[('n','int')],'[][]string',[
 ([4],[['.Q..','...Q','Q...','..Q.'],['..Q.','Q...','...Q','.Q..']],'四阶两解'),([1],[['Q']],'一阶'),([2],[],'二阶无解'),([3],[],'三阶无解'),([0],[[]],'空棋盘一种')],
'在n×n棋盘放n个皇后，任意两者不同行、列或斜线。返回全部棋盘，每行用Q和点号表示，棋盘行顺序不可交换。n=0约定返回一个空棋盘。',*qlesson,
('O(n·n!)','O(n)，不含答案','逐行剪枝，保存棋盘需要复制n行；搜索状态只保存n个列位。'),queen,difficulty='hard',judge='unordered',constraints='0≤n≤8',visual='backtracking')
add(52,'n-queens-ii','N 皇后 II','N-Queens II','backtracking',[('n','int')],'int',[
 ([4],2,'四阶'),([1],1,'一阶'),([2],0,'二阶'),([3],0,'三阶'),([0],1,'空棋盘')],
'计算n皇后合法摆放总数，规则与N皇后相同，但只返回数量。n=0约定空棋盘是一种摆放。',*qlesson,
('O(n!)','O(n)','逐行剪枝，只累加计数而不复制棋盘。'),'''
func solve(n int) int {
 used:=make([]bool,n);d1,d2:=map[int]bool{},map[int]bool{};path:=[]int{};count:=0;var dfs func(int)
 dfs=func(row int){if row==n{count++;return};for c:=0;c<n;c++{if used[c]||d1[row-c]||d2[row+c]{continue};used[c]=true;d1[row-c]=true;d2[row+c]=true;path=append(path,c)
 trace("选择一个不冲突的位置，继续搜索下一行",map[string]any{"path":path,"variables":map[string]any{"已完成摆法":count}})
 dfs(row+1);path=path[:len(path)-1];used[c]=false;delete(d1,row-c);delete(d2,row+c)}};dfs(0);return count
}''',difficulty='hard',constraints='0≤n≤10',visual='backtracking')
add(93,'restore-ip-addresses','复原 IP 地址','Restore IP Addresses','backtracking',[('s','string')],'[]string',[
 (['25525511135'],['255.255.11.135','255.255.111.35'],'两种切分'),(['0000'],['0.0.0.0'],'允许单个零'),(['1111'],['1.1.1.1'],'最短地址'),(['101023'],['1.0.10.23','1.0.102.3','10.1.0.23','10.10.2.3','101.0.2.3'],'多种分段'),(['123'],[],'太短')],
'在纯数字字符串中加入三个点，还原全部合法IPv4地址。每段0到255，除单独的0外不允许前导零，必须使用全部字符。',
'把一串数字剪成四节，每次只试1到3位，剪完还要确认余下长度能填满剩余节数。','每层决定一个地址段，数值、前导零和剩余长度能尽早排除不可能分支。','parts始终由合法地址段组成，pos表示尚未使用字符的起点。',
['长度剪枝：剩余字符数必须在剩余段数到三倍段数之间。','枚举当前段：最多三位，检查前导零与255上界。','四段验收：必须同时到达字符串结尾才保存。'],['把01当作合法段会接受前导零。','已经四段却没用完字符不能返回。'],('O(3⁴)','O(4)，不含答案','最多四层，每层至多三种段长。'),'''
func solve(s string) []string {
 out,parts:=[]string{},[]string{};var dfs func(int)
 dfs=func(pos int){remaining:=4-len(parts);if len(s)-pos<remaining||len(s)-pos>3*remaining{return};if remaining==0{out=append(out,strings.Join(parts,"."));return};v:=0
 for end:=pos;end<len(s)&&end<pos+3;end++{if end>pos&&s[pos]=='0'{break};v=v*10+int(s[end]-'0');if v>255{break};parts=append(parts,s[pos:end+1])
 trace("当前段合法，继续切分剩余字符",map[string]any{"array":strings.Split(s,""),"path":parts,"pointers":map[string]int{"当前位置":end}})
 dfs(end+1);parts=parts[:len(parts)-1]}}
 dfs(0);return out
}''',judge='unordered',constraints='s只含十进制数字，长度0到20',visual='backtracking')
add(216,'combination-sum-iii','组合总和 III','Combination Sum III','backtracking',[('k','int'),('n','int')],'[][]int',[
 ([3,7],[[1,2,4]],'唯一组合'),([3,9],[[1,2,6],[1,3,5],[2,3,4]],'三种组合'),([4,1],[],'目标太小'),([1,9],[[9]],'单元素'),([3,24],[[7,8,9]],'最大三数')],
'从1到9中选恰好k个不同数字，使和为n，返回所有组合；每个数字最多使用一次。',
'从九张数字卡中拿固定数量，始终按升序拿，避免同一组牌被不同顺序重复记录。','递归中携带下一个最小候选，既保证不重复使用，也天然消除排列重复。','path严格递增，剩余和等于目标减去已选数字总和。',
['决定候选起点：第一层从1开始。','选择并缩小问题：选x后下一层从x+1开始，同时扣减剩余和。','核对数量与和：两者都恰好满足才保存。'],['数量到了就保存，会收进总和不满足的路径。','下一层仍从1开始，会重复使用数字并产生排列重复。'],('O(C(9,k)·k)','O(k)，不含答案','枚举组合，复制k个数字输出。'),'''
func solve(k,n int) [][]int {
 out:=[][]int{};path:=[]int{};var dfs func(int,int)
 dfs=func(start,remain int){if len(path)==k{if remain==0{out=append(out,append([]int{},path...))};return};for x:=start;x<=9&&x<=remain;x++{path=append(path,x)
 trace("数字只向后选，避免重复使用与顺序重复",map[string]any{"path":path,"variables":map[string]any{"剩余和":remain-x,"需要个数":k-len(path)}})
 dfs(x+1,remain-x);path=path[:len(path)-1]}};dfs(1,n);return out
}''',judge='unorderedNested',constraints='1≤k≤9；1≤n≤60',visual='backtracking')
add(60,'permutation-sequence','排列序列','Permutation Sequence','backtracking',[('n','int'),('k','int')],'string',[
 ([3,3],'213','第三个排列'),([4,9],'2314','跨越首位块'),([1,1],'1','单元素'),([3,1],'123','第一个'),([3,6],'321','最后一个')],
'数字1到n的全排列按字典序排序，返回从1开始编号的第k个排列，结果以字符串表示。',
'排列像分层书柜：首位相同的排列放在同一格，每格恰有剩余位数的阶乘本书。','用k除以块大小直接定位当前位，而不必真的枚举前k个排列。','k始终是当前剩余数字排列中的零基排名。',
['转成零基排名：k减1并预计算阶乘。','定位当前数字：k除以剩余位数阶乘得到候选下标。','进入选中块：移除该数字，k对块大小取余继续。'],['忘记把k减1，会在块边界选错数字。','选中数字后不从候选中移除会产生重复。'],('O(n²)','O(n)','每位定位O(1)，从数组移除元素O(n)。'),'''
func solve(n,k int) string {
 fact:=make([]int,n+1);fact[0]=1;nums:=[]int{};for i:=1;i<=n;i++{fact[i]=fact[i-1]*i;nums=append(nums,i)};k--;out:=""
 for size:=n;size>0;size--{block:=fact[size-1];idx:=k/block;out+=strconv.Itoa(nums[idx]);nums=append(nums[:idx],nums[idx+1:]...);k%=block
 trace("按阶乘块大小直接定位下一个数字",map[string]any{"array":nums,"variables":map[string]any{"已选前缀":out,"块内排名":k,"块大小":block}})
 };return out
}''',difficulty='hard',constraints='1≤n≤9；1≤k≤n!，排名从1开始',visual='backtracking')
add(698,'partition-to-k-equal-sum-subsets','划分为 k 个相等的子集','Partition to K Equal Sum Subsets','backtracking',[('nums','[]int'),('k','int')],'bool',[
 ([[4,3,2,3,5,2,1],4],True,'四个等和桶'),([[1,2,3,4],3],False,'总和不可整除'),([[2,2,2,2,3,4,5],4],False,'可整除仍不一定可分'),([[1,1,1,1],4],True,'每桶一个'),([[2,2,2,2],2],True,'每桶两个')],
'把非空正整数数组分成k个非空子集，使各子集元素和相同，每个元素恰好使用一次。',
'把货物分到k个等容量箱子，大件先放能更早暴露装不下的分支。','总和必须被k整除；降序放入不超容量的桶，同层相同桶和只试一次。','每件已处理物品恰在一个桶内，任一桶的和不超过目标容量。',
['计算桶容量：总和不可整除或最大值超容量就失败。','大数先放：降序尝试每个可容纳的桶。','剪掉等价桶：桶和相同只选一个，放回时撤销增加的值。'],['只检查总和整除，不能保证确实可以分组。','没有撤销桶和会污染其他分支。'],('O(kⁿ)','O(n+k)','最坏每件有k个去处，排序和对称剪枝改善实际搜索。'),'''
func solve(nums []int,k int) bool {
 if k<1||k>len(nums){return false};sum:=0;for _,x:=range nums{sum+=x};if sum%k!=0{return false};target:=sum/k;sort.Sort(sort.Reverse(sort.IntSlice(nums)));if nums[0]>target{return false};bucket:=make([]int,k);var dfs func(int)bool
 dfs=func(i int)bool{if i==len(nums){return true};seen:=map[int]bool{};for b:=range bucket{if seen[bucket[b]]||bucket[b]+nums[i]>target{continue};seen[bucket[b]]=true;bucket[b]+=nums[i]
 trace("把当前数字放入一个未超容量的桶",map[string]any{"array":nums,"active":[]int{i},"auxiliary":bucket,"variables":map[string]any{"目标容量":target}})
 if dfs(i+1){return true};bucket[b]-=nums[i]};return false};return dfs(0)
}''',constraints='1≤元素数≤16；元素是正整数；1≤k≤元素数',visual='backtracking')
add(473,'matchsticks-to-square','火柴拼正方形','Matchsticks to Square','backtracking',[('matchsticks','[]int')],'bool',[
 ([[1,1,2,2,2]],True,'两根短火柴合并'),([[3,3,3,3,4]],False,'无法均分'),([[1,1,1,1]],True,'四条边'),([[1,1,1]],False,'不足四根'),([[2,2,2,2,4,4]],True,'组合成四边')],
'使用全部火柴，不能折断，可以首尾连接，判断能否拼成四边等长的正方形。',
'四条边就是四个容量相同的容器，火柴不可切割，因此要搜索每根分配到哪条边。','先确认周长可被4整除，再用降序和对称剪枝搜索四个边长。','每根处理过的火柴只属于一条边，边长始终不超过周长四分之一。',
['确定目标边长：总长度除4，检查最大火柴。','优先处理长火柴：越长越容易限制后续选择。','回溯分配四边：相同已用长度的边只尝试一次。'],['只看总长度能被4整除，不能保证火柴能无切割分配。','试错后忘记减回边长会误判。'],('O(4ⁿ)','O(n)','最坏枚举四边分配，递归深度n；边长状态只有4项。'),'''
func solve(matchsticks []int) bool {
 if len(matchsticks)<4{return false};sum:=0;for _,v:=range matchsticks{sum+=v};if sum%4!=0{return false};target:=sum/4;sort.Sort(sort.Reverse(sort.IntSlice(matchsticks)));if matchsticks[0]>target{return false};sides:=make([]int,4);var dfs func(int)bool
 dfs=func(i int)bool{if i==len(matchsticks){return true};seen:=map[int]bool{};for side:=0;side<4;side++{if seen[sides[side]]||sides[side]+matchsticks[i]>target{continue};seen[sides[side]]=true;sides[side]+=matchsticks[i]
 trace("把火柴接到一条边，检查是否还能延伸",map[string]any{"array":matchsticks,"active":[]int{i},"auxiliary":sides,"variables":map[string]any{"目标边长":target}})
 if dfs(i+1){return true};sides[side]-=matchsticks[i]};return false};return dfs(0)
}''',constraints='1≤火柴数≤15；长度均为正整数且≤100000',visual='backtracking')
add(301,'remove-invalid-parentheses','删除无效的括号','Remove Invalid Parentheses','backtracking',[('s','string')],'[]string',[
 (['()())()'],['(())()','()()()'],'删除一个右括号'),(['(a)())()'],['(a())()','(a)()()'],'保留字母'),([')('],[''],'两个都删'),(['abc'],['abc'],'无需删除'),([''],[''],'空串有效')],
'删除最少数量的圆括号，使剩余字符串括号合法，返回所有不同结果。字母必须保留。',
'逐层尝试删除：第一层删0个，下一层删1个。首次找到合法串的层数，就是最少删除数。','广度优先按删除次数分层，同一层全部检查后若存在答案就不再向更深层扩展。','当前集合中的每个串都经过相同数量的删除，集合去重不丢失不同合法结果。',
['检查当前层：用余额扫描判断括号是否合法。','找到则收集：当前层所有合法串都是最少删除解。','否则继续删一处：只删括号，字母保留，集合消除重复。'],['找到第一个合法串就返回，会漏掉同层其他答案。','允许删除字母违反题意。'],('O(n²·2ⁿ)','O(n·2ⁿ)','最坏不同子串指数级，每个候选扫描与构造需要线性时间。'),'''
func solve(s string) []string {
 valid:=func(t string)bool{balance:=0;for _,c:=range t{if c=='('{balance++}else if c==')'{balance--;if balance<0{return false}}};return balance==0};level:=map[string]bool{s:true};depth:=0
 for {out:=[]string{};for t:=range level{if valid(t){out=append(out,t)}}
 trace("当前层的所有字符串都删除了相同数量的括号",map[string]any{"variables":map[string]any{"删除次数":depth,"候选数":len(level),"合法数":len(out)},"path":out})
 if len(out)>0{sort.Strings(out);return out};next:=map[string]bool{};for t:=range level{for i:=range t{if t[i]=='('||t[i]==')'{next[t[:i]+t[i+1:]]=true}}};level=next;depth++}
}''',difficulty='hard',judge='unordered',constraints='0≤ASCII字符串长度≤20；只包含英文字母和圆括号',visual='backtracking')
