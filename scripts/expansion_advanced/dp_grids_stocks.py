from common import add
add(63,'unique-paths-ii','不同路径 II','Unique Paths II','dp',[('grid','[][]int')],'int',[
 ([[[0,0,0],[0,1,0],[0,0,0]]],2,'绕过中间障碍'),([[[1]]],0,'起点封闭'),([[[0]]],1,'已经到终点'),([[[0,1],[0,0]]],1,'仅一条路线'),([[[0,0],[0,1]]],0,'终点封闭')],
'0表示可通行，1表示障碍。从左上角到右下角每步只能向右或向下，返回路径数量。',
'每个路口收到从上面和左边来的路线；有障碍的格子不允许任何路线穿过。','到达当前格子的最后一步只能来自上方或左方，两个来源没有重叠。','处理一行时dp[j]更新前是上方路线数，dp[j-1]更新后是左方路线数。',
['初始化入口：dp[0]=1，其余位置为0。','遇障碍清零：当前格子不能被到达。','汇合两路：无障碍时把左侧路线数加到原有上方路线数。'],['障碍格不清零会让路线穿墙。','起点被障碍覆盖时答案也必须是0。'],('O(mn)','O(n)','扫描每个格子，复用一行状态。'),'''
func solve(grid [][]int) int {
 if len(grid)==0||len(grid[0])==0{return 0};dp:=make([]int,len(grid[0]));dp[0]=1
 for i:=range grid{for j:=range grid[i]{if grid[i][j]==1{dp[j]=0}else if j>0{dp[j]+=dp[j-1]}
 trace("障碍格清零，空格汇合上方与左方路线",map[string]any{"matrix":grid,"cell":[]int{i,j},"auxiliary":dp})
 }};return dp[len(dp)-1]
}''',constraints='非空矩形网格，行列各不超过100|元素仅0或1；结果不超过32位整数',visual='matrix')
add(97,'interleaving-string','交错字符串','Interleaving String','dp',[('s1','string'),('s2','string'),('s3','string')],'bool',[
 (['ab','cd','acbd'],True,'交错取字'),(['ab','cd','adbc'],False,'破坏内部顺序'),(['','',''],True,'全部为空'),(['a','','a'],True,'一串为空'),(['a','b','abc'],False,'长度不符')],
'判断s3能否由s1和s2的所有字符交错组成，且分别保持s1、s2内部的先后顺序。',
'两队人合并排队，可以从任意队头选人，但不能让队内后面的人越过前面的人。','走到状态(i,j)说明已从第一串取i个、第二串取j个；接下来要匹配s3[i+j]。','dp[i][j]仅表示两个前缀能否恰好组成第三串的前i+j个字符。',
['先检查总长度：长度不相等直接失败。','设置空前缀：dp[0][0]为真。','分别尝试两个来源：上方状态接s1字符或左方状态接s2字符。'],['只比较字符计数无法保留各自顺序。','用贪心固定优先取某串，遇重复字符可能走入死路。'],('O(mn)','O(mn)','二维前缀可达性覆盖每种已消费长度。'),'''
func solve(s1,s2,s3 string) bool {
 m,n:=len(s1),len(s2);if m+n!=len(s3){return false};dp:=make([][]int,m+1);for i:=range dp{dp[i]=make([]int,n+1)};dp[0][0]=1
 for i:=0;i<=m;i++{for j:=0;j<=n;j++{if i>0&&dp[i-1][j]==1&&s1[i-1]==s3[i+j-1]{dp[i][j]=1};if j>0&&dp[i][j-1]==1&&s2[j-1]==s3[i+j-1]{dp[i][j]=1}
 trace("从两个来源检查能否拼出当前前缀",map[string]any{"matrix":dp,"cell":[]int{i,j}})
 }};return dp[m][n]==1
}''',constraints='s1和s2为ASCII，各长度≤100；s3长度≤200',visual='dp')
add(120,'triangle-minimum-path','三角形最小路径和','Triangle','dp',[('triangle','[][]int')],'int',[
 ([[[2],[3,4],[6,5,7],[4,1,8,3]]],11,'经典选择'),([[[-5]]],-5,'单行负数'),([[[1],[2,3]]],3,'两行'),([[[0],[0,0],[0,0,0]]],0,'全零'),([[[-1],[2,3],[1,-1,-3]]],-1,'允许负数')],
'三角形第i行有i+1个整数。从顶点向下，每次走到下一行相同下标或下标加1的位置，求最小路径和。',
'从山脚往山顶算，每个位置只需要知道两条下山路哪条代价更小。','自底向上可以把未来所有选择压缩为两个子位置的最优代价。','处理完某行后dp[j]是从该行j位置到最底层的最小总和。',
['复制底行：最后一行的路径代价就是自身。','向上合并：当前值加下面两项最小值。','读顶点：最终dp[0]包含完整路径。'],['每行只选全局最小值可能违反相邻移动限制。','有负数时也应按状态转移，不可提前停止。'],('O(n²)','O(n)','共有n(n+1)/2个位置，单行dp自底向上复用。'),'''
func solve(triangle [][]int) int {
 n:=len(triangle);dp:=append([]int{},triangle[n-1]...)
 for i:=n-2;i>=0;i--{for j:=0;j<=i;j++{dp[j]=triangle[i][j]+min(dp[j],dp[j+1])}
 trace("当前行加上两个下方分支中更小的代价",map[string]any{"matrix":triangle,"auxiliary":dp,"variables":map[string]any{"处理行":i}})
 };return dp[0]
}''',constraints='1≤行数≤200；第i行恰有i+1个数|数值绝对值≤10000',visual='matrix')
add(221,'maximal-square','最大正方形','Maximal Square','dp',[('matrix','[][]int')],'int',[
 ([[[1,0,1],[1,1,1],[1,1,1]]],4,'右下正方形'),([[[0]]],0,'全零'),([[[1]]],1,'单格'),([[[1,1,1]]],1,'只有一行'),([[[1,1],[1,1]]],4,'完整两阶')],
'给定由0和1构成的矩阵，返回只包含1的最大正方形面积。注意返回面积而非边长。',
'把每个1看作新铺的一块砖，它能扩成多大的方形取决于左、上、左上最薄弱的一侧。','以当前格为右下角的正方形边长等于三个相邻方向最小边长加1。','dp[i][j]是以原矩阵(i-1,j-1)为右下角的最大全1正方形边长。',
['补一圈零：边界转移不需额外判断。','遇1扩大：取上、左、左上三个状态的最小值加1。','把边长转成面积：全局最大边长平方即答案。'],['三个方向取最大值会把缺角错误地补齐。','直接返回最大边长没有回答面积。'],('O(mn)','O(mn)','每个格子做一次三邻域转移。'),'''
func solve(matrix [][]int) int {
 if len(matrix)==0||len(matrix[0])==0{return 0};m,n:=len(matrix),len(matrix[0]);dp:=make([][]int,m+1);for i:=range dp{dp[i]=make([]int,n+1)};best:=0
 for i:=1;i<=m;i++{for j:=1;j<=n;j++{if matrix[i-1][j-1]==1{dp[i][j]=1+min(dp[i-1][j],min(dp[i][j-1],dp[i-1][j-1]));best=max(best,dp[i][j])}
 trace("由三个方向最小边长决定能扩大的正方形",map[string]any{"matrix":dp,"cell":[]int{i,j},"variables":map[string]any{"最大边长":best,"最大面积":best*best}})
 }};return best*best
}''',constraints='矩形0/1整数矩阵，行列各≤300',visual='dp')
stockstory='交易结束时手里有股票和没有股票，是两种不同的财务状态；今天的选择由昨天的状态转移而来。'
add(123,'stock-at-most-two','买卖股票的最佳时机 III','Best Time to Buy and Sell Stock III','dp',[('prices','[]int')],'int',[
 ([[3,3,5,0,0,3,1,4]],6,'两次交易'),([[1,2,3,4,5]],4,'合并上涨'),([[7,6,4,3,1]],0,'不交易'),([[]],0,'没有天数'),([[2,1,4,5,2,9,7]],11,'两段获利')],
'最多完成两次买入卖出交易；同一时刻最多持有一股，不能交叠交易，返回最大利润。',stockstory,
'把至多两次交易拆成第一次持有、第一次卖出、第二次持有、第二次卖出四个状态。','每个状态都是处理完当前天并处于相应交易阶段时可以拥有的最大净现金。',
['建立四状态：买入状态设为极小值，卖出状态为0。','按天更新：买入扣钱、卖出加钱，保留不操作的选项。','返回第二次卖出：至多两次包含一次或零次的最优收益。'],['未先卖出就开启第二笔买入会违反只持一股。','把两次最高价差直接相加可能让交易时间重叠。'],('O(n)','O(1)','每天只更新四个有限状态。'),'''
func solve(prices []int) int {
 b1,b2,s1,s2:=-int(1e15),-int(1e15),0,0
 for i,p:=range prices {ob1,os1,ob2,os2:=b1,s1,b2,s2;b1=max(ob1,-p);s1=max(os1,ob1+p);b2=max(ob2,os1-p);s2=max(os2,ob2+p)
 trace("使用昨天的四个状态，分别比较今天操作或等待",map[string]any{"array":prices,"active":[]int{i},"variables":map[string]any{"首次持有":b1,"首次卖出":s1,"二次持有":b2,"二次卖出":s2}})
 };return s2
}''',difficulty='hard',constraints='0≤天数≤10000；价格在0到100000之间')
add(188,'stock-at-most-k','买卖股票的最佳时机 IV','Best Time to Buy and Sell Stock IV','dp',[('k','int'),('prices','[]int')],'int',[
 ([2,[3,2,6,5,0,3]],7,'两段利润'),([0,[1,5]],0,'零次额度'),([1,[1,2,4,2,5]],4,'一次额度'),([10,[1,2,3]],2,'额度充足'),([2,[]],0,'空价格')],
'最多完成k次买卖，每次买入后才能卖出，任意时刻最多持有一股，返回最大利润。',stockstory,
'把两次交易推广成k层：第t次持有可从第t-1次卖出扣去今日价得到。','buy[t]和sell[t]分别记录至多t次交易阶段中的持股与空仓最佳现金。',
['限制有效次数：n天最多完成n/2笔完整交易。','从高次数往低更新：卖出依赖旧买入，买入依赖前一次卖出。','读卖出状态：返回sell[k]，不强制把额度用完。'],['把k笔解释为必须恰好交易，会在下跌市场强迫亏损。','先覆盖前一层再读取容易混用当天状态。'],('O(n·min(k,n))','O(min(k,n))','每一天更新有效交易次数范围内的买卖状态。'),'''
func solve(k int,prices []int) int {
 k=min(k,len(prices)/2);if k==0{return 0};buy,sell:=make([]int,k+1),make([]int,k+1);for t:=1;t<=k;t++{buy[t]=-int(1e15)}
 for i,p:=range prices{for t:=k;t>=1;t--{sell[t]=max(sell[t],buy[t]+p);buy[t]=max(buy[t],sell[t-1]-p)}
 trace("逐个交易额度更新买入与卖出状态",map[string]any{"array":prices,"active":[]int{i},"auxiliary":sell,"variables":map[string]any{"交易上限":k}})
 };return sell[k]
}''',difficulty='hard',constraints='0≤k≤100；0≤天数≤1000；价格非负且≤100000',initial='"array":prices')
add(309,'stock-with-cooldown','最佳买卖股票时机含冷冻期','Best Time to Buy and Sell Stock with Cooldown','dp',[('prices','[]int')],'int',[
 ([[1,2,3,0,2]],3,'卖后休息'),([[1]],0,'无法完成交易'),([[2,1,4]],3,'等待买入'),([[]],0,'空记录'),([[1,2,4]],3,'持续持有')],
'可多次交易但卖出后的下一天不能买入，每次只持一股，返回最大利润。',stockstory,
'空仓要进一步区分刚卖出和可自由买入，否则会遗漏冷冻期限制。','hold为持股现金，sold为今天刚卖出现金，rest为今天空仓且可等待的现金。',
['划分三种状态：持有、今天卖出、休息。','使用旧状态更新：今天买入只能从昨天休息转来。','取空仓最优：最后持股不是已兑现利润。'],['卖出后的第二天直接买入违反冷冻规则。','只设持有和空仓两状态却不保留历史，会丢失限制。'],('O(n)','O(1)','三个状态逐日滚动。'),'''
func solve(prices []int) int {
 hold,sold,rest:=-int(1e15),-int(1e15),0
 for i,p:=range prices{h,s,r:=hold,sold,rest;hold=max(h,r-p);sold=h+p;rest=max(r,s)
 trace("只有昨天处于休息状态，今天才允许买入",map[string]any{"array":prices,"active":[]int{i},"variables":map[string]any{"持有":hold,"刚卖出":sold,"休息":rest}})
 };return max(rest,sold)
}''',constraints='0≤天数≤10000；价格非负且≤100000')
add(714,'stock-with-fee','买卖股票的最佳时机含手续费','Best Time to Buy and Sell Stock with Transaction Fee','dp',[('prices','[]int'),('fee','int')],'int',[
 ([[1,3,2,8,4,9],2],8,'两次有利交易'),([[1,3,7,5,10,3],3],6,'避免碎交易'),([[4],1],0,'一天'),([[],2],0,'空记录'),([[1,2,3],0],2,'零手续费')],
'可进行多次不重叠买卖，每笔交易卖出时收取一次fee，求最大利润。',stockstory,
'每次涨价都卖出可能被手续费吃掉收益，状态转移会自动比较继续持有与兑现。','cash为空仓最大现金，hold为持股最大现金；手续费只在卖出转移中扣一次。',
['初始化持有与空仓：空仓0，尚未买入的持有状态为极小值。','比较今天操作：买入扣价，卖出加价再扣fee。','返回空仓现金：这是已完成交易的最大利润。'],['买入卖出各扣一次手续费会重复收费。','忽略等待选项会频繁交易而损失收益。'],('O(n)','O(1)','每天更新持有与空仓两个状态。'),'''
func solve(prices []int,fee int) int {
 cash,hold:=0,-int(1e15)
 for i,p:=range prices{old:=cash;cash=max(cash,hold+p-fee);hold=max(hold,old-p)
 trace("卖出只扣一次手续费，再与继续持有比较",map[string]any{"array":prices,"active":[]int{i},"variables":map[string]any{"空仓现金":cash,"持股现金":hold,"手续费":fee}})
 };return cash
}''',constraints='0≤天数≤10000；价格和手续费在0到100000之间')
