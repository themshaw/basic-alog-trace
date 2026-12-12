from common import add
add(312,'burst-balloons','戳气球','Burst Balloons','dp',[('nums','[]int')],'int',[
 ([[3,1,5,8]],167,'逆向确定最后气球'),([[1,5]],10,'两个气球'),([[]],0,'没有气球'),([[7]],7,'单个气球'),([[2,2]],6,'重复值')],
'戳破气球获得左右尚存气球数值与自身数值的乘积，边界外视为1。选择戳破顺序使总金币最多。',
'先决定第一个戳谁会让相邻关系一直变化；改成决定某一段最后戳谁，左右边界就固定了。','最后戳k时，左右两段已清空，收益必为边界值乘nums[k]；两侧子问题可以独立解决。','dp[l][r]是开区间(l,r)内气球全部戳破的最大收益，l与r暂时保留。',
['补虚拟边界：两端加1，让所有区间统一处理。','枚举最后一个：选择k为区间内最后戳破的气球。','合并左右子段：两侧最佳收益加最后一次收益，取最大。'],['把k当第一个戳破，左右边界不再固定。','按数值从小到大贪心戳破不保证最优。'],('O(n³)','O(n²)','O(n²)开区间，每个枚举O(n)最后位置。'),'''
func solve(nums []int) int {
 a:=append([]int{1},nums...);a=append(a,1);n:=len(a);dp:=make([][]int,n);for i:=range dp{dp[i]=make([]int,n)}
 for gap:=2;gap<n;gap++{for l:=0;l+gap<n;l++{r:=l+gap;for k:=l+1;k<r;k++{dp[l][r]=max(dp[l][r],dp[l][k]+dp[k][r]+a[l]*a[k]*a[r])}
 trace("固定两端，枚举区间最后戳破的位置",map[string]any{"matrix":dp,"cell":[]int{l,r},"variables":map[string]any{"开区间左":l,"开区间右":r}})
 }};return dp[0][n-1]
}''',difficulty='hard',constraints='0≤气球数≤100|气球数值在0到100之间',visual='dp')
add(337,'house-robber-iii','打家劫舍 III','House Robber III','dp',[('root','*TreeNode')],'int',[
 ([[3,2,3,None,3,None,1]],7,'隔代选择'),([[3,4,5,1,3,None,1]],9,'跳过根节点'),([[]],0,'空树'),([[5]],5,'单节点'),([[2,1,3]],4,'两子节点')],
'每个二叉树节点有非负金额，不能同时选择存在直接父子关系的两个节点，返回可选择金额最大和。输入为层序数组，null表示缺失节点。',
'每间房给父亲递交两份报价：选我能拿多少，不选我又能拿多少。','选当前节点必须跳过两个孩子；不选当前节点时，每个孩子可以独立挑更好的状态。','每个子树返回take和skip，两者分别约束根节点选中或不选中。',
['后序处理孩子：先拿到左右子树的两种报价。','计算选中状态：当前金额加左右孩子的skip。','计算跳过状态：分别取两个孩子take和skip的最大值再相加。'],['按奇偶层金额总和二选一，不能覆盖不同分支的混合决策。','选中父节点时仍加入孩子take，会重复选择相邻房屋。'],('O(n)','O(h)','每个节点一次后序计算，递归栈深度为树高h。'),'''
func solve(root *TreeNode) int {
 var dfs func(*TreeNode)(int,int)
 dfs=func(n *TreeNode)(int,int){if n==nil{return 0,0};lt,ls:=dfs(n.Left);rt,rs:=dfs(n.Right);take:=n.Val+ls+rs;skip:=max(lt,ls)+max(rt,rs)
 trace("选当前节点就跳过孩子；不选则让每个孩子自由取优",treeFrame(root,n,take,skip))
 return take,skip};a,b:=dfs(root);return max(a,b)
}
func treeFrame(root,current *TreeNode,take,skip int) map[string]any {
 values:=[]any{};active:=[]int{};q:=[]*TreeNode{root};for h:=0;h<len(q);h++{n:=q[h];if n==nil{values=append(values,nil);continue};if n==current{active=append(active,len(values))};values=append(values,n.Val);q=append(q,n.Left,n.Right)};for len(values)>0&&values[len(values)-1]==nil{values=values[:len(values)-1]};return map[string]any{"array":values,"active":active,"variables":map[string]any{"当前金额":current.Val,"选择当前节点":take,"跳过当前节点":skip}}
}''',constraints='节点数≤1000；节点金额0到10000|层序输入使用null表示空孩子；动画快照的额外开销不计入算法空间',visual='tree')
add(377,'combination-sum-iv','组合总和 IV','Combination Sum IV','dp',[('nums','[]int'),('target','int')],'int',[
 ([[1,2,3],4],7,'顺序不同算不同'),([[2],3],0,'无法组成'),([[1,2],0],1,'空序列'),([[1,2],3],3,'三个排列'),([[2,4],6],3,'两种元素')],
'给定互不相同的正整数，可以重复使用，求和为target的有序序列数量。顺序不同算不同方案。',
'把最后一步拿的数字拆出来，之前所有序列就归入更小目标的答案。','枚举目标和在外层，最后一个数字在内层，会计算不同排列；这与无序组合的循环顺序不同。','dp[s]统计总和恰为s的全部有序序列，dp[0]=1代表空序列。',
['空和起步：给dp[0]一个空方案。','按和递增：每个数字x贡献dp[s-x]种接续。','汇总目标：dp[target]就是所有顺序的方案数。'],['把数字放外层循环会变成不区分顺序的组合计数。','允许0或负数会使序列数量无限或破坏递推顺序。'],('O(target·n)','O(target)','每个目标值枚举可作为末尾的数字。'),'''
func solve(nums []int,target int) int {
 dp:=make([]int,target+1);dp[0]=1
 for s:=1;s<=target;s++{for _,x:=range nums{if x<=s{dp[s]+=dp[s-x]}}
 trace("固定总和，把每个可能的最后数字接到更小和的序列后",map[string]any{"array":dp,"active":[]int{s},"variables":map[string]any{"当前目标":s,"方案数":dp[s]}})
 };return dp[target]
}''',constraints='nums含1到1000间互异正整数|0≤target≤1000；结果保证在32位整数范围')
add(474,'ones-and-zeroes','一和零','Ones and Zeroes','dp',[('strs','[]string'),('m','int'),('n','int')],'int',[
 ([['10','0001','111001','1','0'],5,3],4,'双容量选择'),([['10','0','1'],1,1],2,'选择两个单字符'),([[],3,3],0,'没有物品'),([['00','11'],1,1],0,'都超容量'),([['0','0','1'],2,1],3,'全部能装')],
'每个字符串由0和1组成，每个最多选一次。最多可使用m个0和n个1，返回最多能选多少个字符串。',
'背包同时限制两种资源：零和一。每张卡片需要占用各自数量的资源。','这是二维容量的0/1背包；更新时两个容量都逆序，避免同一字符串被重复选择。','处理前k个字符串后，dp[z][o]是零容量z、一容量o内最多选取的字符串数。',
['统计成本：数出当前串里0和1的数量。','倒序遍历两种容量：确保转移来源没有使用当前串。','比较选与不选：dp[z-zero][o-one]+1与原状态取大。'],['正序更新容量会重复使用同一字符串。','只限制总长度无法分别保证0和1的预算。'],('O(L+数量·m·n)','O(mn)','L为字符总量，统计后每件物品更新二维容量。'),'''
func solve(strs []string,m,n int) int {
 dp:=make([][]int,m+1);for i:=range dp{dp[i]=make([]int,n+1)}
 for _,s:=range strs{z:=strings.Count(s,"0");o:=len(s)-z;for a:=m;a>=z;a--{for b:=n;b>=o;b--{dp[a][b]=max(dp[a][b],dp[a-z][b-o]+1)}}
 trace("两个预算都倒序更新，当前卡片最多使用一次",map[string]any{"matrix":dp,"variables":map[string]any{"当前卡片":s,"需要零":z,"需要一":o}})
 };return dp[m][n]
}''',constraints='字符串只含0/1且非空，数量≤200|0≤m,n≤100',visual='dp')
add(354,'russian-doll-envelopes','俄罗斯套娃信封问题','Russian Doll Envelopes','dp',[('envelopes','[][]int')],'int',[
 ([[[5,4],[6,4],[6,7],[2,3]]],3,'宽高都严格增加'),([[[1,1],[1,1],[1,1]]],1,'完全相同'),([[]],0,'没有信封'),([[[2,3],[2,4],[3,5]]],2,'相同宽不能套'),([[[1,3],[2,2],[3,1]]],1,'高反向变化')],
'每个信封用[宽,高]表示，只有宽高都严格更小才可以放入另一信封，不可旋转，求最多嵌套层数。',
'先按宽度排好队，但同宽信封要让高的排前面，防止高度递增序列把它们误选在一起。','宽升序、同宽高降序后，在高度上找严格递增子序列即可。','tails[len-1]保存长度为len的可行序列中最小结尾高度，为未来留下更多选择。',
['正确排序：宽升序，同宽高降序。','维护最小结尾：二分找到首个不小于当前高度的位置。','替换或增长：更新tails，最终长度就是嵌套层数。'],['同宽也按高升序会错误地套入同宽信封。','使用首个大于而非不小于的位置，会把相等高度串起来。'],('O(n log n)','O(n)','排序与每个高度一次二分，tails最多n个元素。'),'''
func solve(envelopes [][]int) int {
 sort.Slice(envelopes,func(i,j int)bool{if envelopes[i][0]==envelopes[j][0]{return envelopes[i][1]>envelopes[j][1]};return envelopes[i][0]<envelopes[j][0]});tails:=[]int{}
 for _,e:=range envelopes{h:=e[1];p:=sort.SearchInts(tails,h);if p==len(tails){tails=append(tails,h)}else{tails[p]=h}
 trace("用较小结尾高度保留同长度序列的扩展机会",map[string]any{"array":tails,"active":[]int{p},"variables":map[string]any{"宽":e[0],"高":h,"嵌套层数":len(tails)}})
 };return len(tails)
}''',difficulty='hard',constraints='0≤信封数≤10000；每项恰含宽高两个正整数，均≤100000',visual='dp')
add(10,'regular-expression-matching','正则表达式匹配','Regular Expression Matching','dp',[('s','string'),('p','string')],'bool',[
 (['aab','c*a*b'],True,'星号可取零次'),(['aa','a'],False,'必须完整匹配'),(['ab','.*'],True,'任意字符重复'),(['','a*'],True,'空串'),(['mississippi','mis*is*p*.'],False,'局部匹配不足')],
'实现完整字符串匹配：点号匹配一个任意字符，星号表示它前面的元素可重复零次或多次。模式保证合法，不以星号开头且没有连续星号。',
'星号提供两扇门：完全不用前面的元素，或者吃掉当前字符后继续保留这个重复规则。','前缀状态遇普通字符沿左上转移；遇星号要么跳过两个模式字符，要么消费一个输入字符。','dp[i][j]表示s前i个字符能被p前j个字符完整匹配。',
['定义空匹配：dp[0][0]为真，a*之类可继续匹配空串。','处理普通元素：当前字符相同或点号时继承左上状态。','处理星号：零次看dp[i][j-2]，一次以上看dp[i-1][j]。'],['把星号当作独立任意字符串，这是通配符题的规则。','只找到子串匹配不等于匹配整个字符串。'],('O(mn)','O(mn)','枚举输入与模式的前缀组合。'),'''
func solve(s,p string) bool {
 m,n:=len(s),len(p);dp:=make([][]int,m+1);for i:=range dp{dp[i]=make([]int,n+1)};dp[0][0]=1
 match:=func(i,j int)bool{return i>0&&(p[j-1]=='.'||s[i-1]==p[j-1])}
 for i:=0;i<=m;i++{for j:=1;j<=n;j++{if p[j-1]=='*'{dp[i][j]=dp[i][j-2];if match(i,j-1)&&dp[i-1][j]==1{dp[i][j]=1}}else if match(i,j){dp[i][j]=dp[i-1][j-1]}
 trace("星号选择零次或继续消费一个可匹配字符",map[string]any{"matrix":dp,"cell":[]int{i,j}})
 }};return dp[m][n]==1
}''',difficulty='hard',constraints='s仅含小写英文字母；p含小写字母、.、*，长度各≤100|p是合法模式；*有前置元素且不连续',visual='dp')
add(44,'wildcard-matching','通配符匹配','Wildcard Matching','dp',[('s','string'),('p','string')],'bool',[
 (['adceb','*a*b'],True,'星号匹配整段'),(['aa','a'],False,'完整匹配'),(['cb','?a'],False,'问号一字符'),(['','*'],True,'空串可被星号匹配'),(['acdcb','a*c?b'],False,'顺序不满足')],
'判断模式是否完整匹配字符串。问号匹配一个字符，星号独立匹配任意长度字符串，包含空串。',
'把星号想成可伸缩的橡皮段：可以长度为0，也能继续吞下更多字符。','星号与正则题不同，它不依附前一个元素；转移来自跳过星号或让星号继续匹配一个字符。','dp[i][j]表示两个前缀完全匹配，星号转移来自左格或上格。',
['空串初始化：只有连续星号能够匹配空字符串。','普通字符和问号：匹配一个字符后看左上角。','星号伸缩：跳过星号或用它匹配当前字符。'],['把星号理解成重复前一个字符，会套用错误规则。','问号不能匹配空字符串。'],('O(mn)','O(mn)','所有前缀组合只计算一次。'),'''
func solve(s,p string) bool {
 m,n:=len(s),len(p);dp:=make([][]int,m+1);for i:=range dp{dp[i]=make([]int,n+1)};dp[0][0]=1
 for i:=0;i<=m;i++{for j:=1;j<=n;j++{if p[j-1]=='*'{dp[i][j]=dp[i][j-1];if i>0&&dp[i-1][j]==1{dp[i][j]=1}}else if i>0&&(p[j-1]=='?'||p[j-1]==s[i-1]){dp[i][j]=dp[i-1][j-1]}
 trace("星号可以空用，也可以继续覆盖当前字符",map[string]any{"matrix":dp,"cell":[]int{i,j}})
 }};return dp[m][n]==1
}''',difficulty='hard',constraints='s为ASCII，p包含字母、?、*，长度各≤300',visual='dp')
add(96,'unique-binary-search-trees','不同的二叉搜索树','Unique Binary Search Trees','dp',[('n','int')],'int',[
 ([3],5,'三节点'),([0],1,'空树一种'),([1],1,'单节点'),([4],14,'四节点'),([5],42,'五节点')],
'用1到n作为互不相同的节点值，求能构成多少种不同结构的二叉搜索树。n=0时约定空树是一种。',
'选一个值当根，较小值必须去左边，较大值必须去右边；左右结构可以自由搭配。','固定根后，左子树方案数乘右子树方案数；枚举所有根再相加。','dp[k]只与节点数量k有关，不依赖实际连续值的起点。',
['空树是乘法单位：dp[0]=1。','枚举节点总数：从小到大计算。','枚举左树大小：把左右方案数相乘并累加。'],['把dp[0]设0会抹掉只有一个孩子的结构。','左右组合应相乘，不是相加。'],('O(n²)','O(n)','每个节点数枚举所有根位置。'),'''
func solve(n int) int {
 dp:=make([]int,n+1);dp[0]=1
 for k:=1;k<=n;k++{for left:=0;left<k;left++{dp[k]+=dp[left]*dp[k-1-left]}
 trace("枚举根的位置，把左右子树结构自由组合",map[string]any{"array":dp,"active":[]int{k},"variables":map[string]any{"节点数":k,"结构数":dp[k]}})
 };return dp[n]
}''',constraints='0≤n≤19；结果可用32位有符号整数表示',visual='dp')
