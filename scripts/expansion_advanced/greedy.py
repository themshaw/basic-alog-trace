from common import add
add(57,'insert-interval','插入区间','Insert Interval','greedy',[('intervals','[][]int'),('newInterval','[]int')],'[][]int',[
 ([[[1,3],[6,9]],[2,5]],[[1,5],[6,9]],'与左侧合并'),([[[1,2],[3,5],[6,7],[8,10],[12,16]],[4,8]],[[1,2],[3,10],[12,16]],'跨多个区间'),([[],[2,4]],[[2,4]],'空列表'),([[[1,5]],[2,3]],[[1,5]],'新段被包含'),([[[1,2],[5,6]],[3,4]],[[1,2],[3,4],[5,6]],'不重叠')],
'已有闭区间按起点升序且互不重叠。插入一个新区间，合并所有重叠区间，返回仍有序且互不重叠的闭区间列表；端点相接视为重叠。',
'把新的一段橡皮带放到有序线段中，先跳过完全在左的，再吸收碰到的，最后接回右侧。','有序性把扫描分为左侧、重叠、右侧三段，重叠期间只需扩大新区间两端。','已输出区间与待合并新区间互不重叠，所有扫描过的重叠段已被新区间覆盖。',
['保留左侧：结束点小于新起点的区间直接输出。','吸收交叠：起点不大于当前新终点时扩大左右边界。','接上右侧：输出合并段，再原样追加剩余区间。'],['闭区间端点相接时不能当作分离。','只和一个相邻区间合并，会漏掉跨越多段的情况。'],('O(n)','O(n)，含返回值','每个原区间只扫描一次，输出最多n+1段。'),'''
func solve(intervals [][]int,newInterval []int) [][]int {
 out:=[][]int{};i:=0;start,end:=newInterval[0],newInterval[1];for i<len(intervals)&&intervals[i][1]<start{out=append(out,intervals[i]);i++}
 for i<len(intervals)&&intervals[i][0]<=end{start=min(start,intervals[i][0]);end=max(end,intervals[i][1]);i++
 trace("吸收与新区间相交的段，扩大当前覆盖范围",map[string]any{"matrix":intervals,"variables":map[string]any{"合并左端":start,"合并右端":end,"已处理":i}})
 };out=append(out,[]int{start,end});out=append(out,intervals[i:]...);return out
}''',constraints='0≤区间数≤1000；各区间恰含起止两整数且起点≤终点|原区间已按起点排序并互不重叠',visual='matrix')
add(406,'queue-reconstruction-by-height','根据身高重建队列','Queue Reconstruction by Height','greedy',[('people','[][]int')],'[][]int',[
 ([[[7,0],[4,4],[7,1],[5,0],[6,1],[5,2]]],[[5,0],[7,0],[5,2],[6,1],[4,4],[7,1]],'高个先站位'),([[[5,0]]],[[5,0]],'只有一人'),([[]],[],'空队列'),([[[5,1],[5,0]]],[[5,0],[5,1]],'相同身高'),([[[6,0],[5,0]]],[[5,0],[6,0]],'矮个插在前面')],
'每人用[身高h,前方身高至少h的人数k]表示，输入打乱且保证可构成合法队列。返回一个符合每人条件的队列。',
'先让高个站好，后来的矮个即使插在他们前面，也不会改变高个眼中的人数。','按身高降序、同高按k升序处理，当前队列全是至少同样高的人，因此直接插入下标k。','已安置每个人的k条件已满足，后插入的更矮人不会影响他们的计数。',
['先排序：高的先来，同高的k小先来。','按k插入：当前队伍中每个人都能计入当前人的前方人数。','保持已满足条件：较矮的人插入不会增加高个计数。'],['按身高升序插入时，后来的高个会破坏已有人的k。','同高按k降序可能在队列长度不足时插入。'],('O(n²)','O(n)','排序O(n log n)，数组插入每次最坏移动O(n)项。'),'''
func solve(people [][]int) [][]int {
 sort.Slice(people,func(i,j int)bool{if people[i][0]==people[j][0]{return people[i][1]<people[j][1]};return people[i][0]>people[j][0]});out:=[][]int{}
 for _,p:=range people{k:=p[1];out=append(out,nil);copy(out[k+1:],out[k:len(out)-1]);out[k]=p
 trace("当前队伍都至少一样高，直接插入下标k",map[string]any{"matrix":out,"cell":[]int{k,0},"variables":map[string]any{"身高":p[0],"要求前方人数":k}})
 };return out
}''',constraints='0≤人数≤1000；每人[h,k]，h非负|保证输入存在合法队列，允许相同身高',visual='matrix')
add(621,'task-scheduler','任务调度器','Task Scheduler','greedy',[('tasks','[]string'),('n','int')],'int',[
 ([['A','A','A','B','B','B'],2],8,'需要空闲'),([['A','A','A','B','B','B'],0],6,'无冷却'),([['A'],3],1,'单任务'),([[],2],0,'空任务'),([['A','A','A','A','B','B','C'],2],10,'主频决定长度')],
'每个任务耗时1，同类任务之间至少隔n个时间单位，允许空闲。任务可任意重排，求完成全部任务的最短总时长。',
'出现最多的任务像书架隔板，先固定它们之间的冷却空位，再用其他任务填空。','最高频f形成f-1个长度n+1的完整块，末尾还有所有同最高频任务；最终不能短于任务总数。','最短时长同时受总任务量和最高频冷却骨架两个下界约束，取最大即可达到。',
['统计最高频：同时数出有多少任务达到这个频率。','搭冷却骨架：长度为(f-1)×(n+1)+同最高频种数。','与总量比较：任务足够填满空位时，直接连续执行。'],['只用最高频公式可能小于实际任务数。','最后一组后面不需要再强行填完整冷却间隔。'],('O(T+26)','O(26)','扫描任务频次后按最高频计算；仅26种大写字母。'),'''
func solve(tasks []string,n int) int {
 freq:=map[string]int{};for _,t:=range tasks{freq[t]++};highest,kinds:=0,0
 for _,count:=range freq{if count>highest{highest=count;kinds=1}else if count==highest{kinds++}}
 if len(tasks)==0{return 0};skeleton:=(highest-1)*(n+1)+kinds
 trace("最高频任务撑开冷却骨架，其他任务填入空位",map[string]any{"array":tasks,"variables":map[string]any{"最高频率":highest,"并列种数":kinds,"骨架长度":skeleton,"任务总数":len(tasks)}})
 return max(len(tasks),skeleton)
}''',constraints='0≤任务数≤10000；每项为一个A到Z字符|0≤冷却间隔n≤100',visual='array')
add(846,'hand-of-straights','一手顺子','Hand of Straights','greedy',[('hand','[]int'),('groupSize','int')],'bool',[
 ([[1,2,3,6,2,3,4,7,8],3],True,'三组顺子'),([[1,2,3,4],3],False,'总数不整除'),([[1,2,3,4],2],True,'两组'),([[1,2,2,3,3,4],3],True,'重叠取值'),([[],3],True,'空牌组')],
'把全部牌分成长度为groupSize的组，每组数字必须连续。牌值可以重复，但每张只能使用一次。空牌组约定可以划分。',
'当前最小的牌不可能放在某个更大起点的顺子里，因此它必须成为新组起点。','每次从最小剩余值开始，按它的剩余张数同时扣除后面连续牌的同等数量。','处理完一个最小剩余值后，它及所有更小值都已经完整分组。',
['先检查张数：总数必须能整除组长。','按值升序：最小剩余牌被迫作为组起点。','扣除连续值：任一后续牌数量不足就失败。'],['只检查最大最小差或总张数不足以保证每种牌数量。','把重复牌当成一个值会丢失必须分配的副本。'],('O(n log n)','O(n)','排序后每次成功扣减至少消费一张牌，哈希保存计数。'),'''
func solve(hand []int,groupSize int) bool {
 if len(hand)%groupSize!=0{return false};sort.Ints(hand);count:=map[int]int{};for _,x:=range hand{count[x]++}
 for _,x:=range hand{c:=count[x];if c==0{continue};for y:=x;y<x+groupSize;y++{if count[y]<c{return false};count[y]-=c}
 trace("最小剩余牌必须开组，一次消耗对应数量的连续值",map[string]any{"array":hand,"variables":map[string]any{"起点":x,"终点":x+groupSize-1,"本轮组数":c}})
 };return true
}''',constraints='0≤牌数≤10000；1≤groupSize≤1000|牌值0到1000000000',visual='array')
add(678,'valid-parenthesis-string','有效的括号字符串','Valid Parenthesis String','greedy',[('s','string')],'bool',[
 (['(*)'],True,'星号可为空'),(['(*))'],True,'星号作左括号'),(['('],False,'未闭合'),([''],True,'空串合法'),(['*)('],False,'顺序无法修复')],
'字符串含左括号、右括号和星号。星号可表示左括号、右括号或空串，判断能否解释成合法括号字符串。',
'星号让未闭合左括号数量变得不确定，但这些可能数量可以用一个最小值和最大值包住。','维护可行余额区间，右括号让两端减1，星号让下界减1上界加1；下界最低截为0。','处理每个前缀后，所有可行的未闭合数量都落在[low,high]内；high<0说明没有合法解释。',
['余额从0开始：表示尚无未闭合括号。','更新可能区间：普通括号确定改变，星号展开多种解释。','检查能否归零：过程中high不能负，结束时low必须为0。'],['只统计总括号数量而忽略前缀，会接受先右后左的非法串。','把low允许为负，会保留不合法的解释。'],('O(n)','O(1)','只保存未匹配左括号数量的上下界。'),'''
func solve(s string) bool {
 low,high:=0,0
 for i,c:=range s{switch c{case '(':low++;high++;case ')':low--;high--;default:low--;high++};if high<0{return false};low=max(0,low)
 trace("保留所有可能的未闭合数量范围，而不固定星号解释",map[string]any{"array":strings.Split(s,""),"active":[]int{i},"variables":map[string]any{"最少未闭合":low,"最多未闭合":high}})
 };return low==0
}''',constraints='0≤长度≤10000；仅含(、)、*',visual='array')
add(649,'dota2-senate','Dota2 参议院','Dota2 Senate','greedy',[('senate','string')],'string',[
 (['RDD'],'Dire','夜魇人数优势'),(['RD'],'Radiant','先手禁用'),(['D'],'Dire','仅一派'),(['RRDDD'],'Radiant','先手连续禁用'),(['DR'],'Dire','另一派先手')],
'R与D两派议员按字符串顺序循环行动，每次可永久禁止一名对方议员，双方采用最优策略。返回获胜方Radiant或Dire。',
'两派各排一条按出场时间排序的队伍，谁先行动就禁止对方最近将行动的人。','当前最早可行动者优先禁用对方最早者最有利，胜出的人下一轮时间加总人数。','两个队列的下标表示仍可行动议员的未来出场顺序。',
['按派别收集下标：下标越小越早行动。','比较两队队首：早者禁止晚者。','早者排到下一轮：下标加n再入自己的队列，直到一方为空。'],['只比较两派总人数会忽略出场先后。','获胜本轮者不重新入队，会漏掉下一轮权利。'],('O(n)','O(n)','每轮永久移除一个议员，因此比较次数线性。'),'''
func solve(senate string) string {
 r,d:=[]int{},[]int{};n:=len(senate);for i,c:=range senate{if c=='R'{r=append(r,i)}else{d=append(d,i)}};a,b:=0,0
 for a<len(r)&&b<len(d){ri,di:=r[a],d[b];a++;b++;if ri<di{r=append(r,ri+n)}else{d=append(d,di+n)}
 trace("较早行动者禁止对方队首，并进入下一轮",map[string]any{"array":strings.Split(senate,""),"queue":r[a:],"auxiliary":d[b:],"variables":map[string]any{"天辉出场":ri,"夜魇出场":di}})
 };if a<len(r){return "Radiant"};return "Dire"
}''',constraints='1≤字符串长度≤10000；只含R或D',visual='array')
add(455,'assign-cookies','分发饼干','Assign Cookies','greedy',[('g','[]int'),('s','[]int')],'int',[
 ([[1,2,3],[1,1]],1,'只能满足一个'),([[1,2],[1,2,3]],2,'足够饼干'),([[],[1]],0,'没有孩子'),([[1],[]],0,'没有饼干'),([[2,2,3],[1,2,2]],2,'重复需求')],
'g是孩子的最低满足尺寸，s是饼干尺寸，每个孩子最多一块，每块最多给一个孩子，求最多能满足多少个孩子。',
'先照顾要求最小的孩子，用刚好够用的最小饼干，把大饼干留给要求更高的人。','排序后扫描饼干，当前饼干若满足最小未满足需求就配对，不满足则跳过。','已经使用的饼干满足了尽可能多的最小需求，未使用大饼干保留给后续孩子。',
['两边排序：需求与尺寸都从小到大。','对照最小未满足需求：太小的饼干不能帮助任何剩余孩子。','满足则前进：分配一块后移动孩子指针。'],['把最大饼干先给最小需求，可能浪费尺寸。','一块饼干不能重复满足多个孩子。'],('O(G log G+S log S)','O(log G+log S)','排序占用递归栈，随后双序列线性扫描。'),'''
func solve(g,s []int) int {
 sort.Ints(g);sort.Ints(s);child:=0
 for _,cookie:=range s{if child<len(g)&&cookie>=g[child]{child++}
 trace("尽量用最小可用饼干满足最小尚未满足的需求",map[string]any{"array":g,"auxiliary":s,"variables":map[string]any{"当前饼干":cookie,"满足人数":child}})
 };return child
}''',difficulty='easy',constraints='需求与饼干数量各≤10000；所有尺寸为正整数',visual='array')
add(665,'non-decreasing-array','非递减数列','Non-decreasing Array','greedy',[('nums','[]int')],'bool',[
 ([[4,2,3]],True,'降低前值'),([[4,2,1]],False,'两次下降'),([[3,4,2,3]],False,'局部修改仍冲突'),([[5,7,1,8]],True,'提高当前值'),([[]],True,'空数组')],
'最多修改数组中的一个元素，判断是否能使整个数组非递减，即nums[i]≤nums[i+1]。空数组视为满足。',
'发现一次下坡时，优先把前面的台阶降低；若降低会碰坏更前面的顺序，就只能抬高当前台阶。','下降发生在i-1和i之间，修改必须照顾i-2：能降低前项就降低，否则抬高当前项。','每次扫描后，处理过的前缀已非递减，修改次数不超过已记录的次数。',
['寻找下降点：相邻值逆序才需要修改。','决定改哪边：前前项不大于当前时降低前项，否则提高当前。','限制一次：出现第二次必须修改就失败。'],['每次都降低前项，可能破坏与前前项的关系。','只数下降点为1仍不能保证一次修改可修好。'],('O(n)','O(1)','单次扫描，参考实现原地修正测试副本。'),'''
func solve(nums []int) bool {
 changes:=0
 for i:=1;i<len(nums);i++{if nums[i]<nums[i-1]{changes++;if changes>1{return false};if i<2||nums[i-2]<=nums[i]{nums[i-1]=nums[i]}else{nums[i]=nums[i-1]}}
 trace("修复下降时兼顾前前项，优先降低前值",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"已修改次数":changes}})
 };return true
}''',constraints='0≤长度≤10000；元素绝对值≤100000',visual='array')
add(376,'wiggle-subsequence','摆动序列','Wiggle Subsequence','greedy',[('nums','[]int')],'int',[
 ([[1,7,4,9,2,5]],6,'连续交替'),([[1,2,3,4,5]],2,'单调只有两端'),([[1,1,1]],1,'相等不形成方向'),([[]],0,'空序列'),([[3]],1,'单元素')],
'选出保持相对顺序的最长子序列，使相邻差值正负交替，差值不能为0。返回其长度。',
'上坡时只需要保留更高的峰，下坡时只保留更低的谷；真正增加长度的是方向反转。','用up与down表示最后一步向上或向下的最佳长度，遇相反方向时从另一状态加1。','up和down分别保留已处理前缀内以正差、负差结束的最长摆动长度。',
['单元素起步：非空时两种状态都记1。','上升更新up：接在之前下降结束的序列后。','下降更新down：接在之前上升结束的序列后，相等不更新。'],['相等的差值不能作为摆动方向。','累计每个升降动作会在连续同向时过度计数。'],('O(n)','O(1)','只扫描相邻关系并维护两个长度。'),'''
func solve(nums []int) int {
 if len(nums)==0{return 0};up,down:=1,1
 for i:=1;i<len(nums);i++{if nums[i]>nums[i-1]{up=down+1}else if nums[i]<nums[i-1]{down=up+1}
 trace("只有转向才增加有效的峰谷数量，相等时保持状态",map[string]any{"array":nums,"active":[]int{i-1,i},"variables":map[string]any{"向上结尾":up,"向下结尾":down}})
 };return max(up,down)
}''',constraints='0≤数组长度≤10000；元素绝对值≤100000',visual='array')
add(738,'monotone-increasing-digits','单调递增的数字','Monotone Increasing Digits','greedy',[('n','int')],'int',[
 ([332],299,'连锁借位'),([10],9,'两位变一位'),([1234],1234,'已满足'),([0],0,'零'),([1000],999,'多位归九')],
'返回不大于n的最大整数，且从左到右每一位数字非递减。这里“单调递增”允许相等数字。',
'一串数字从左到右不能下坡。某位太大时让它退一格，后面全部填9，就能尽量接近原数。','从右往左找下降点，前一位减1可能继续向左传播；标记最早需要填9的位置。','扫描到某位时，右侧需要调整的后缀已被记录，减小更高位后后缀可全部取9。',
['转成数字字符：便于逐位比较。','从右向左修复下降：前位大于后位就前位减1并标记后缀。','后缀统一填9：得到约束下尽可能大的值。'],['只从左往右修复一次，会漏掉332变成329后仍有下降。','把后缀填成前位而非9，会丢失可获得的更大数字。'],('O(log n)','O(log n)','十进制位数为O(log n)，扫描和构造均线性于位数。'),'''
func solve(n int) int {
 digits:=[]byte(strconv.Itoa(n));mark:=len(digits)
 for i:=len(digits)-1;i>0;i--{if digits[i-1]>digits[i]{digits[i-1]--;mark=i}
 trace("从右向左传播借位，记录可以最大化为9的后缀",map[string]any{"array":strings.Split(string(digits),""),"active":[]int{i-1,i},"variables":map[string]any{"填9起点":mark}})
 };for i:=mark;i<len(digits);i++{digits[i]='9'};value,_:=strconv.Atoi(string(digits));return value
}''',constraints='0≤n≤1000000000',visual='array')
