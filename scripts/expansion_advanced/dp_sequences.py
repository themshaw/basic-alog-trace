from common import add
add(121,'best-time-to-buy-and-sell-stock','买卖股票的最佳时机','Best Time to Buy and Sell Stock','dp',[('prices','[]int')],'int',[
 ([[7,2,6,1,5]],4,'先低买后高卖'),([[9,7,4]],0,'持续下降'),([[3]],0,'一天'),([[]],0,'空记录'),([[2,2,2]],0,'价格相同')],
'给出每日价格，只允许先买入一次再在之后卖出一次，返回最大利润。可以不交易，此时利润为0。',
'看过去几天的价签，今天卖出时，只需要知道此前最便宜的一天。','固定卖出日后，最佳买入价一定是此前最低价；扫描一次即可覆盖全部卖出日。','处理完第i天，low是前i天最低价格，best是这段时间内合法单次交易的最大利润。',
['保留最低价：从第一天建立low，利润从0开始。','尝试今天卖出：用今日价格减此前low更新best。','更新买入机会：把low缩小到目前见过的最低价。'],['用后一天最低价给前一天卖出配对，会违反买在卖之前。','全下降时返回负数忽略了不交易的选择。'],('O(n)','O(1)','每个价格只访问一次，保存两个整数。'),'''
func solve(prices []int) int {
 if len(prices)==0 { return 0 }; low,best:=prices[0],0
 for i,p:=range prices { if p-low>best { best=p-low }; if p<low {low=p}
 trace("今天卖出的利润与此前最佳比较，再保留最低买价",map[string]any{"array":prices,"active":[]int{i},"variables":map[string]any{"最低买价":low,"最大利润":best}})
 }; return best
}''',difficulty='easy',constraints='0≤天数≤10000|价格为0到100000的整数')
add(53,'maximum-subarray','最大子数组和','Maximum Subarray','dp',[('nums','[]int')],'int',[
 ([[-2,3,-1,4,-6]],6,'中间一段'),([[-8,-2,-5]],-2,'全负数'),([[4]],4,'一个数'),([[0,0]],0,'全零'),([[2,-1,2,-1,2]],4,'跨越负数')],
'从非空整数数组中选出连续且非空的一段，返回最大元素和。',
'背包里已有的收益若是负数，会拖累接下来的收益；此时从当前元素重新出发。','以当前位置结尾的最优段只有两种来源：接上前一段，或者只取当前数。','end是必须以当前位置结尾的最大和，best是所有已处理位置的全局最大和。',
['定义结尾状态：end和best都初始化为首元素。','决定接续还是重启：end=max(nums[i],end+nums[i])。','保留全局答案：每个结尾状态都可能刷新best。'],['把初值设0会在全负数组时错误地选择空段。','子数组必须连续，不能跳过中间负数。'],('O(n)','O(1)','每个位置由前一个结尾状态转移，只保存两个值。'),'''
func solve(nums []int) int {
 end,best:=nums[0],nums[0]
 for i:=1;i<len(nums);i++ {end=max(nums[i],end+nums[i]);best=max(best,end)
 trace("比较接续前段与从当前数重启",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"以这里结尾":end,"全局最优":best}})
 };return best
}''',constraints='1≤数组长度≤10000|元素在-100000到100000之间')
add(152,'maximum-product-subarray','乘积最大子数组','Maximum Product Subarray','dp',[('nums','[]int')],'int',[
 ([[2,-3,-4,1]],24,'两个负数'),([[-2,0,-1]],0,'零切断'),([[-3]],-3,'单负数'),([[-2,-3,-4]],12,'奇数个负数'),([[0,2,3,0,-2]],6,'跨零不优')],
'在非空整数数组中选连续非空一段，返回最大乘积。测试保证中间乘积可用64位整数表示。',
'负号像翻面开关：最差的负积再乘负数，可能立刻变成最好。','同时保留当前位置结尾的最大积与最小积，因为负数会交换两者的角色。','hi与lo分别覆盖以当前位置结尾的所有非空连续段的最大、最小乘积。',
['双状态起步：hi、lo和best均为第一个数。','同时计算新状态：比较当前数、旧hi乘当前数、旧lo乘当前数。','更新答案：只用新hi更新全局best。'],['只保留最大积会漏掉负负得正。','先覆盖hi再计算lo会混用新旧状态。'],('O(n)','O(1)','每步比较三个候选；用临时变量保存旧状态。'),'''
func solve(nums []int) int {
 hi,lo,best:=nums[0],nums[0],nums[0]
 for i:=1;i<len(nums);i++ {x:=nums[i];a,b:=hi*x,lo*x;hi=max(x,max(a,b));lo=min(x,min(a,b));best=max(best,hi)
 trace("负数可能交换最好与最差，因此同时保留两端",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"最大结尾积":hi,"最小结尾积":lo,"最大乘积":best}})
 };return best
}''',constraints='1≤长度≤1000|元素在-10到10之间；全部连续段乘积不超64位整数')
add(32,'longest-valid-parentheses','最长有效括号','Longest Valid Parentheses','dp',[('s','string')],'int',[
 ([')()())'],4,'两对连续'),(['(()'],2,'未闭合前缀'),([''],0,'空串'),(['()(())'],6,'相邻嵌套'),(['(((('],0,'无闭合')],
'字符串只含圆括号，返回最长连续合法括号子串的长度。',
'每遇到右括号，回头找它能够匹配的左括号，并把左括号前已完成的一段接上。','dp[i]记录恰好在i处结束的最长合法段。若前一段长k，可能配对的位置是i-k-1。','dp[i]只表示以i结尾的合法长度；不存在配对时为0。',
['建立结尾长度：所有位置初值为0，左括号不能作为合法段结尾。','越过前一段：右括号尝试匹配i-dp[i-1]-1位置。','连接更早的合法段：匹配成功后加2，再接上配对左括号之前的dp。'],['只数左右括号总数无法判断连续合法结构。','配对位置可能小于0，必须先检查。'],('O(n)','O(n)','每个右括号只做常数次索引；dp保存各结尾长度。'),'''
func solve(s string) int {
 dp:=make([]int,len(s));best:=0
 for i:=1;i<len(s);i++ {if s[i]==')' {j:=i-dp[i-1]-1;if j>=0&&s[j]=='(' {dp[i]=dp[i-1]+2;if j>0 {dp[i]+=dp[j-1]}}};best=max(best,dp[i])
 trace("右括号跨过已匹配段，尝试连接左括号",map[string]any{"array":strings.Split(s,""),"auxiliary":dp,"active":[]int{i},"variables":map[string]any{"最长合法长度":best}})
 };return best
}''',difficulty='hard',constraints='0≤字符串长度≤10000|字符只含(和)')
add(647,'palindromic-substrings','回文子串','Palindromic Substrings','dp',[('s','string')],'int',[
 (['aaa'],6,'重复字符'),(['abc'],3,'只有单字符'),(['abba'],6,'偶数中心'),([''],0,'空字符串'),(['aba'],4,'奇数中心')],
'统计字符串中回文子串的个数。不同起止位置算不同子串，即使内容相同。',
'把每个字符或两个字符之间当作镜子中心，只要左右相同就向外展开。','长度为奇数和偶数的回文拥有不同中心，共2n-1个候选中心。','每次成功扩展得到一个此前未计算过的起止位置对。',
['枚举中心：分别从单字符和相邻字符出发。','检查两端：左右都在范围内且字符相同时记一个回文。','向外继续：左减1、右加1，直到不同或越界。'],['按内容去重会漏掉不同位置的相同回文。','只检查单字符中心会漏掉偶数长度回文。'],('O(n²)','O(1)','最多2n-1个中心，每个中心向外扩展O(n)次。'),'''
func solve(s string) int {
 count:=0
 for c:=0;c<2*len(s)-1;c++ {l,r:=c/2,c/2+c%2
 for l>=0&&r<len(s)&&s[l]==s[r] {count++
 trace("两端相同，发现一个新的回文区间",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":l,"right":r},"variables":map[string]any{"回文个数":count}})
 l--;r++}
 };return count
}''',constraints='0≤ASCII字符串长度≤1000；按字节比较',visual='array')
add(516,'longest-palindromic-subsequence','最长回文子序列','Longest Palindromic Subsequence','dp',[('s','string')],'int',[
 (['bbbab'],4,'可以跳字符'),(['cbbd'],2,'中间一对'),(['a'],1,'单字符'),([''],0,'空字符串'),(['abcba'],5,'整体回文')],
'可删除任意字符但保持剩余字符的相对顺序，求最长回文子序列长度。',
'一段文字的两端相同就可以共同包住内部答案；不同就必须至少舍弃一端。','区间状态dp[l][r]依赖更短区间，因此从短区间向长区间填表。','填dp[l][r]时，它依赖的内部和两侧子区间已经完成。',
['单字符起步：dp[i][i]=1。','两端相同：把两端计入，取内部长度加2。','两端不同：在舍左或舍右的方案中取最大。'],['子序列不要求连续，不能用最长回文子串替代。','填表顺序不对会读到尚未求出的区间。'],('O(n²)','O(n²)','有O(n²)区间，每个区间常数次转移。'),'''
func solve(s string) int {
 n:=len(s);if n==0{return 0};dp:=make([][]int,n);for i:=range dp {dp[i]=make([]int,n)}
 for l:=n-1;l>=0;l-- {dp[l][l]=1;for r:=l+1;r<n;r++ {if s[l]==s[r] {dp[l][r]=dp[l+1][r-1]+2}else{dp[l][r]=max(dp[l+1][r],dp[l][r-1])}
 trace("比较两端字符，利用已完成的更短区间",map[string]any{"matrix":dp,"cell":[]int{l,r},"variables":map[string]any{"左端":l,"右端":r}})
 }};return dp[0][n-1]
}''',constraints='0≤ASCII字符串长度≤500',visual='dp')
add(583,'delete-operation-for-two-strings','两个字符串的删除操作','Delete Operation for Two Strings','dp',[('word1','string'),('word2','string')],'int',[
 (['sea','eat'],2,'两侧各删一次'),(['abc','abc'],0,'已经相同'),(['','ab'],2,'一侧为空'),(['abc','def'],6,'无公共字符'),(['leetcode','etco'],4,'子序列完整保留')],
'每次可以从任意一个字符串删除一个字符，求使两个字符串相同的最少删除次数。',
'两份名单要删成一样，保留下来的必须是两者共有且顺序一致的部分。','前缀末字符相同时无需删除；不同时可以删第一串末尾或第二串末尾，取更少的方案。','dp[i][j]表示使前i个字符和前j个字符相同所需的最少删除数。',
['空串边界：另一串有多长，就要删除多少字符。','相同则继承：末字符相同，沿左上角的成本。','不同则删除：上方或左方成本加1，取较小值。'],['替换不是本题允许的操作。','空串对应第0行与第0列不能全设0。'],('O(mn)','O(mn)','枚举两个前缀长度组合，每格两种删除决策。'),'''
func solve(word1,word2 string) int {
 m,n:=len(word1),len(word2);dp:=make([][]int,m+1);for i:=range dp {dp[i]=make([]int,n+1);dp[i][0]=i};for j:=0;j<=n;j++{dp[0][j]=j}
 for i:=1;i<=m;i++{for j:=1;j<=n;j++{if word1[i-1]==word2[j-1]{dp[i][j]=dp[i-1][j-1]}else{dp[i][j]=min(dp[i-1][j],dp[i][j-1])+1}
 trace("比较两个前缀末字符，决定保留还是删除",map[string]any{"matrix":dp,"cell":[]int{i,j}})
 }};return dp[m][n]
}''',constraints='两串均为ASCII，长度各不超过500',visual='dp')
add(673,'number-of-longest-increasing-subsequence','最长递增子序列的个数','Number of Longest Increasing Subsequence','dp',[('nums','[]int')],'int',[
 ([[1,3,5,4,7]],2,'两条最长路径'),([[2,2,2,2]],4,'相等不能接'),([[1,2,3]],1,'唯一最长'),([[]],0,'空序列'),([[3,1,2]],1,'从中间开始')],
'求严格递增子序列中最长长度对应的方案数，不同下标选择算不同方案。空数组返回0。',
'除了记录到达某个站点的最长路线，还要记录有多少条同样长的路线。','每个结尾同时保存长度和数量：发现更长路线时替换数量，发现一样长时累加数量。','length[i]是以i结尾的最长长度，count[i]恰好统计达到该长度的不同下标序列。',
['每个数独立成序列：长度1、数量1。','检查所有前驱：只有nums[j]<nums[i]才能延长。','汇总最长结尾：把长度等于全局最长值的count相加。'],['发现更长长度时只累加数量会混入较短方案。','使用小于等于会把重复值当严格递增。'],('O(n²)','O(n)','每个结尾检查之前所有元素，保存两条状态数组。'),'''
func solve(nums []int) int {
 n:=len(nums);length,count:=make([]int,n),make([]int,n);best,total:=0,0
 for i:=0;i<n;i++{length[i]=1;count[i]=1;for j:=0;j<i;j++{if nums[j]<nums[i]{if length[j]+1>length[i]{length[i]=length[j]+1;count[i]=count[j]}else if length[j]+1==length[i]{count[i]+=count[j]}}};if length[i]>best{best=length[i];total=count[i]}else if length[i]==best{total+=count[i]}
 trace("最长长度改变时替换计数，相同长度才合并计数",map[string]any{"array":nums,"auxiliary":length,"active":[]int{i},"variables":map[string]any{"以此结尾方案数":count[i],"总方案数":total}})
 };return total
}''',constraints='0≤长度≤1000|答案保证在32位整数范围内')
