from common import add
HIST='''
func histogram(h []int) int {stack:=[]int{};best:=0;for i:=0;i<=len(h);i++{cur:=0;if i<len(h){cur=h[i]};for len(stack)>0&&h[stack[len(stack)-1]]>cur{j:=stack[len(stack)-1];stack=stack[:len(stack)-1];left:=-1;if len(stack)>0{left=stack[len(stack)-1]};area:=h[j]*(i-left-1);if area>best{best=area}
 trace("较矮柱出现，确定弹出柱的最大宽度",map[string]any{"array":h,"stack":stack,"variables":map[string]any{"height":h[j],"width":i-left-1,"best":best}})
 };stack=append(stack,i)};return best}
'''
add(84,'largest-rectangle-histogram','柱状图中最大的矩形','Largest Rectangle in Histogram','stack',[('heights','[]int')],'int',[
 (([2,1,5,6,2,3],),10,'中间高柱联合'),(([],),0,'空图'),(([4],),4,'单柱'),(([2,2,2],),6,'等高'),(([0,1,0],),1,'零高度')],
 '每根柱宽为1，返回柱状图内部最大矩形面积，柱高非负。','给每根柱寻找左右两侧第一个更矮的挡板，二者之间就是它能撑起的最宽矩形。','递增栈中的柱还没遇见右侧短板；矮柱到来时，弹出的柱就同时知道左右边界。','栈内下标递增且对应高度不下降，已弹出柱的最大矩形已经结算。',[('保持递增','新柱不低于栈顶时入栈。'),('遇矮结算','反复弹出更高柱，宽度为当前下标减新栈顶再减1。'),('补零收尾','末尾假想零柱，强制结算剩余柱。')],['弹栈后再取左边界，不能使用弹出柱自身下标。','最后未清栈会漏掉递增输入。'],('O(n)','O(n)','每根柱最多入栈出栈一次。'),'''func solve(heights []int) int {return histogram(heights)}''',level='hard',helpers=HIST)
add(85,'maximal-rectangle','最大矩形','Maximal Rectangle','stack',[('matrix','[][]int')],'int',[
 (([[1,0,1,0],[1,1,1,1],[1,1,1,1]],),8,'两行完整矩形'),(([],),0,'空矩阵'),(([[0]],),0,'零格'),(([[1]],),1,'单格'),(([[1,0],[1,1]],),2,'L形不算满矩形')],
 '在只含0和1的矩形网格中，返回全1轴对齐矩形的最大面积。','把每一行当作地面，向上连续的1叠成柱子，再找最大的柱状矩形。','每个全1矩形都有一条底边，枚举底边即可覆盖全部候选。','处理完当前行后，heights[c]等于该列以当前行结尾的连续1数量。',[('累积高度','当前格为1则高度加一，为0则清零。'),('结算底边','对这一行高度数组运行单调栈最大矩形。'),('保留全局最大','比较所有底边的答案。')],['遇到0必须将该列清零。','不同底边的高度不能随意混用。'],('O(rows×cols)','O(cols)','每行直方图线性处理，只保存一行高度与栈。'),'''
func solve(matrix [][]int) int {if len(matrix)==0{return 0};heights:=make([]int,len(matrix[0]));best:=0;for r:=range matrix{for c,v:=range matrix[r]{if v==1{heights[c]++}else{heights[c]=0}};area:=histogram(heights);if area>best{best=area}
 trace("以这一行为底边的矩形已结算",map[string]any{"matrix":matrix,"auxiliary":heights,"variables":map[string]any{"row":r,"best":best}})
 };return best}
''',level='hard',visual='matrix',helpers=HIST,limits=['matrix为矩形，元素仅0或1；可为空。'])
add(155,'min-stack','最小栈','Min Stack','design',[('ops','[]string'),('values','[]int')],'[]int',[
 ((['push','push','push','getMin','pop','top','getMin'],[-2,0,-3,0,0,0,0]),[0,0,0,-3,0,0,-2],'最小值随弹出回退'),(([],[]),[],'无操作'),((['push','top','getMin'],[5,0,0]),[0,5,5],'单元素'),((['push','push','pop','getMin'],[2,2,0,0]),[0,0,0,2],'重复最小值'),((['push','push','getMin'],[1,-5,0]),[0,0,-5],'新低值')],
 '按顺序执行push/pop/top/getMin。values与ops等长，只有push读取对应值；push和pop输出0，其余输出查询值。pop/top/getMin只在非空栈调用。','每一层抽屉都贴一张便签，记录从底层到这里的最小值。','把前缀最小值与每层值一起保存，弹出时最小值自动恢复到前一层。','mins[i]始终等于从栈底到第i层所有值的最小值。',[('压入双记录','新值入主栈，同时压入它和旧最小值的较小者。'),('同步弹出','两个栈同时移除顶层。'),('常数查询','top读值栈顶，getMin读最小值栈顶。')],['只保存一个全局最小值，删除它后无法恢复。','相等的最小值也要对应保存一层。'],('每次 O(1)','O(n)','n为栈内最大元素数，两条同步栈。'),'''
func solve(ops []string,values []int) []int {s,m:=[]int{},[]int{};out:=[]int{};for i,op:=range ops{v:=0;switch op{case "push":s=append(s,values[i]);lo:=values[i];if len(m)>0&&m[len(m)-1]<lo{lo=m[len(m)-1]};m=append(m,lo);case "pop":s=s[:len(s)-1];m=m[:len(m)-1];case "top":v=s[len(s)-1];case "getMin":v=m[len(m)-1]};out=append(out,v)
 trace("值栈与前缀最小栈同步维护",map[string]any{"stack":s,"auxiliary":m,"variables":map[string]any{"operation":op},"result":out})
 };return out}
''',visual='stack',limits=['ops与values等长；操作为push/pop/top/getMin，后三者保证非空。'])
add(225,'implement-stack-using-queues','用队列实现栈','Implement Stack using Queues','design',[('ops','[]string'),('values','[]int')],'[]int',[
 ((['push','push','top','pop','empty'],[1,2,0,0,0]),[0,0,2,2,0],'后进先出'),((['empty'],[0]),[1],'初始空'),((['push','pop','empty'],[4,0,0]),[0,4,1],'清空'),((['push','push','pop','pop'],[2,2,0,0]),[0,0,2,2],'相同元素'),((['pop','top'],[0,0]),[-1,-1],'空查询')],
 '用先进先出队列模拟栈；push输出0，pop/top返回值（空时-1），empty返回1或0。values仅push使用。','新来的顾客先排到队尾，然后让前面的人依次绕到他后面，使最新的人站到队首。','push后旋转原有元素，新元素成为队首，队首就相当于栈顶。','队列从头到尾保存栈顶到栈底的顺序。',[('正常入队','把新值加入队尾。'),('旋转旧队','把旧长度个队首依次挪到队尾。'),('从头查询','pop和top只处理队首。')],['旋转次数包含新元素会把顺序转回去。','要诚实计入push的线性时间。'],('push O(n)，其余 O(1)','O(n)','数组切片模拟单队列，头部元素搬到尾部。'),'''
func solve(ops []string,values []int) []int {q:=[]int{};out:=[]int{};for i,op:=range ops{v:=0;switch op{case "push":n:=len(q);q=append(q,values[i]);for j:=0;j<n;j++{x:=q[0];q=q[1:];q=append(q,x)};case "pop","top":v=-1;if len(q)>0{v=q[0];if op=="pop"{q=q[1:]}};case "empty":if len(q)==0{v=1}};out=append(out,v)
 trace("队首保持为最近压入的值",map[string]any{"queue":q,"variables":map[string]any{"operation":op},"result":out})
 };return out}
''',level='easy',limits=['ops与values等长，合法操作push/pop/top/empty。'])
add(232,'implement-queue-using-stacks','用栈实现队列','Implement Queue using Stacks','design',[('ops','[]string'),('values','[]int')],'[]int',[
 ((['push','push','peek','pop','empty'],[1,2,0,0,0]),[0,0,1,1,0],'先进先出'),((['empty'],[0]),[1],'初始空'),((['push','pop','empty'],[4,0,0]),[0,4,1],'清空'),((['push','push','pop','push','pop'],[1,2,0,3,0]),[0,0,1,0,2],'未空不能倒新栈'),((['pop','peek'],[0,0]),[-1,-1],'空查询')],
 '两个后进先出栈模拟队列。push输出0，pop/peek返回值（空时-1），empty返回1或0。','把一叠盘子整体倒到另一叠，最先放进去的盘子就来到最上面。','只有输出栈为空时才把输入栈全部倒入，避免后来元素插到前面。','输出栈顶是队首；输入栈保存尚未转移的后来元素。',[('输入栈接收','push只加入输入栈。'),('按需翻转','读队首时若输出栈空，将输入栈全部弹入输出栈。'),('查询或移除','peek保留栈顶，pop移除栈顶。')],['输出栈没空就转移，会让新元素插队。','单次转移可为O(n)，但每个元素只转移一次。'],('均摊每次 O(1)','O(n)','每个元素至多进入两个栈并弹出各一次。'),'''
func solve(ops []string,values []int) []int {in,outStack:=[]int{},[]int{};answers:=[]int{};for i,op:=range ops{v:=0;switch op{case "push":in=append(in,values[i]);case "pop","peek":if len(outStack)==0{for len(in)>0{outStack=append(outStack,in[len(in)-1]);in=in[:len(in)-1]}};v=-1;if len(outStack)>0{v=outStack[len(outStack)-1];if op=="pop"{outStack=outStack[:len(outStack)-1]}};case "empty":if len(in)+len(outStack)==0{v=1}};answers=append(answers,v)
 trace("仅在输出栈空时整体翻转",map[string]any{"stack":outStack,"auxiliary":in,"result":answers})
 };return answers}
''',level='easy',limits=['ops与values等长；合法操作push/pop/peek/empty。'])
add(239,'sliding-window-maximum','滑动窗口最大值','Sliding Window Maximum','stack',[('nums','[]int'),('k','int')],'[]int',[
 (([1,3,-1,-3,5,3,6,7],3),[3,3,5,5,6,7],'多个窗口'),(([4],1),[4],'单个'),(([2,2,2],2),[2,2],'重复最大'),(([5,4,3],2),[5,4],'递减'),(([-3,-1,-2],3),[-1],'完整窗口')],
 '返回每个长度为k的连续窗口中的最大值。1≤k≤数组长度。','候选名单只保留有机会当最大值的人；更晚到且更大的人会淘汰前面的弱候选。','单调队列的头是最大值，尾部被新值支配的元素永远不会再获胜。','队列下标递增、对应值递减，且所有下标仍在当前窗口内。',[('清理过期','队首下标小于窗口左界则删除。'),('淘汰弱者','队尾值不大于新值则删除，新值更大且更晚过期。'),('读取队首','窗口形成后记录队首对应的值。')],['只存值难以判断哪次出现已经过期。','要先删除过期下标再输出最大值。'],('O(n)','O(k)','每个下标最多入队出队一次。'),'''
func solve(nums []int,k int) []int {q:=[]int{};ans:=[]int{};for i,v:=range nums{if len(q)>0&&q[0]<=i-k{q=q[1:]};for len(q)>0&&nums[q[len(q)-1]]<=v{q=q[:len(q)-1]};q=append(q,i);if i>=k-1{ans=append(ans,nums[q[0]])}
 trace("队首是窗口最大值的下标",map[string]any{"array":nums,"queue":q,"pointers":map[string]int{"right":i,"left":max(0,i-k+1)},"result":ans})
 };return ans}
''',level='hard',limits=['1≤k≤len(nums)≤10000。'])
add(901,'online-stock-span','股票价格跨度','Online Stock Span','stack',[('prices','[]int')],'[]int',[
 (([100,80,60,70,60,75,85],),[1,1,1,2,1,4,6],'合并被覆盖的历史跨度'),(([],),[],'无报价'),(([5],),[1],'首日'),(([2,2,2],),[1,2,3],'等价连续'),(([1,2,3],),[1,2,3],'递增')],
 '按时间依次接收价格，返回每一天向前连续价格不超过今天的天数，包含今天。','把矮于今天的历史价格牌连同它们覆盖的天数一起收起来。','栈中每个价格带一个跨度，弹出时整段合并，不用逐天回看。','栈底到栈顶价格严格下降，每个节点的跨度覆盖一段已合并的连续历史。',[('新日初始化','今天至少覆盖自己一天。'),('合并历史段','栈顶价格≤今天，弹出并累加其跨度。'),('保存压缩段','将今天价格与累积跨度入栈。')],['相等价格也属于跨度，要使用≤。','只加1会漏掉栈顶代表的整段历史。'],('总 O(n)，单次均摊 O(1)','O(n)','每个报价块只压栈与弹栈各一次。'),'''
func solve(prices []int) []int {s:=[][2]int{};ans:=[]int{};for _,p:=range prices{span:=1;for len(s)>0&&s[len(s)-1][0]<=p{span+=s[len(s)-1][1];s=s[:len(s)-1]};s=append(s,[2]int{p,span});ans=append(ans,span)
 trace("合并所有不高于今日的连续价格块",map[string]any{"array":prices,"result":ans,"variables":map[string]any{"price":p,"span":span}})
 };return ans}
''')
add(735,'asteroid-collision','行星碰撞','Asteroid Collision','stack',[('asteroids','[]int')],'[]int',[
 (([5,10,-5],),[5,10],'右侧小星被消灭'),(([8,-8],),[],'相等同归'),(([10,2,-5],),[10],'连续碰撞'),(([-2,-1,1,2],),[-2,-1,1,2],'相互远离'),(([],),[],'空')],
 '绝对值是大小，正数向右、负数向左，速度相同。相遇时小者消失，相等都消失；返回最终序列。输入无0。','一条轨道上只有右行星在左、左行星在右时才迎面相撞。','已稳定前缀放栈中，新来的左行星可能连续撞掉多个右行星。','栈内行星之间没有尚待发生的碰撞，只有新行星与栈顶可能冲突。',[('识别迎面','仅当栈顶正且新值负时碰撞。'),('比较体积','小栈顶出栈继续；相等则两者消失；新值小则结束。'),('幸存入栈','新值仍存活时追加。')],['负在左正在右不会相撞。','连续碰撞需要循环而非单次if。'],('O(n)','O(n)','每颗行星最多入栈出栈各一次。'),'''
func solve(asteroids []int) []int {s:=[]int{};for _,a:=range asteroids{alive:=true;for alive&&a<0&&len(s)>0&&s[len(s)-1]>0{top:=s[len(s)-1];if top< -a{s=s[:len(s)-1]}else{if top== -a{s=s[:len(s)-1]};alive=false}};if alive{s=append(s,a)}
 trace("当前行星的所有迎面碰撞已处理",map[string]any{"stack":s,"variables":map[string]any{"incoming":a,"survived":alive}})
 };return s}
''')
add(402,'remove-k-digits','移掉 K 位数字','Remove K Digits','stack',[('num','string'),('k','int')],'string',[
 (('1432219',3),'1219','优先删除高位大数'),(('10200',1),'200','去前导零'),(('10',2),'0','全部删除'),(('12345',2),'123','递增时删尾'),(('111',1),'11','相等')],
 '删除十进制非负整数字符串中的k个字符，使剩余数字最小。去掉前导零，空结果返回"0"。','高位越小越有优势，发现后面有更小数时，先撤掉前面的较大数。','单调栈保留尽可能小的高位；若没有逆序可删，剩余次数从尾部删。','在已处理前缀和剩余删除预算下，栈保存可达的最小前缀。',[('发现逆序','新数字小于栈顶且仍有预算，弹出较大数字。'),('补足删除','遍历后预算未用完，从末尾删除。'),('规范输出','移除前导零，空串变为0。')],['删除次数必须恰好为k。','用整数解析会溢出长字符串。'],('O(n)','O(n)','字符各进出栈至多一次。'),'''
func solve(num string,k int) string {s:=[]byte{};for i:=0;i<len(num);i++{c:=num[i];for k>0&&len(s)>0&&s[len(s)-1]>c{s=s[:len(s)-1];k--};s=append(s,c)
 trace("优先保留较小高位",map[string]any{"array":strings.Split(string(s),""),"variables":map[string]any{"remainingDeletes":k}})
 };s=s[:len(s)-k];ans:=strings.TrimLeft(string(s),"0");if ans==""{return "0"};return ans}
''',limits=['num只含数字且非空；0≤k≤len(num)；不解析为固定宽整数。'])
add(316,'remove-duplicate-letters','去除重复字母','Remove Duplicate Letters','stack',[('s','string')],'string',[
 (('cbacdcbc',),'acdb','必须考虑未来是否再出现'),(('bcabc',),'abc','字典序最小'),(('a',),'a','单字母'),(('aaaa',),'a','重复'),(('zyx',),'zyx','不可重排独有字符')],
 '小写英文字母字符串中每种字母保留一次，且保持子序列顺序，使字典序最小。','保留一个字母前先查它是否还会出现；只有未来有替补，才敢让它离队。','较大栈顶只有在后面还存在同字母时才能弹出。','每种字母在栈中至多一次，弹出的字母总能在后续补回。',[('记录尾位置','预先知道每种字母最后出现在哪。'),('安全弹出','新字母更小且栈顶仍会再出现，才弹出。'),('去重追加','已在栈中则跳过，否则追加并标记。')],['仅按大小弹栈可能丢失唯一字母。','输出是子序列，不能直接排序字母集合。'],('O(n)','O(1) 字母表空间','固定26字母，栈和位置表都有常数上限。'),'''
func solve(s string) string {last:=[26]int{};for i:=range s{last[s[i]-'a']=i};seen:=[26]bool{};stack:=[]byte{};for i:=range s{c:=s[i];if seen[c-'a']{continue};for len(stack)>0&&stack[len(stack)-1]>c&&last[stack[len(stack)-1]-'a']>i{seen[stack[len(stack)-1]-'a']=false;stack=stack[:len(stack)-1]};stack=append(stack,c);seen[c-'a']=true
 trace("只移除以后还能补回的较大字母",map[string]any{"array":strings.Split(s,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"i":i}})
 };return string(stack)}
''',limits=['s只含小写英文字母，允许空串。'])
add(853,'car-fleet','车队','Car Fleet','stack',[('target','int'),('position','[]int'),('speed','[]int')],'int',[
 ((12,[10,8,0,5,3],[2,4,1,1,3]),3,'追上前车形成队伍'),((10,[],[]),0,'无车辆'),((10,[3],[3]),1,'一车'),((10,[6,8],[4,2]),1,'后车赶上'),((10,[0,5],[1,1]),2,'同速不能赶上')],
 '车辆朝target同向行驶，不能超车，追上前车后同速组成车队。返回抵达终点的车队数；恰在终点追上也算同队。','从最靠近终点的车向后观察：后车到达得更早，也只能排到前车后面。','按位置倒序，只需维护前方车队的到达时间。','已扫描的车辆已经划分车队，最近一个车队的到达时间不小于其成员原始时间。',[('位置排序','按距终点从近到远处理。'),('算到达时间','时间=(target-position)/speed。'),('决定新队','时间大于前方队伍才新建，否则并入。')],['按速度排序不能反映道路相对位置。','到达时间相等时也会合并。'],('O(n log n)','O(n)','排序车辆占主导，保存下标和车队时间。'),'''
func solve(target int,position []int,speed []int) int {ids:=make([]int,len(position));for i:=range ids{ids[i]=i};sort.Slice(ids,func(i,j int)bool{return position[ids[i]]>position[ids[j]]});count:=0;last:=-1.0;for _,i:=range ids{t:=float64(target-position[i])/float64(speed[i]);if t>last{count++;last=t}
 trace("不能超车，较快后车并入前队",map[string]any{"array":position,"variables":map[string]any{"arrival":t,"fleetArrival":last,"fleets":count}})
 };return count}
''',visual='array',limits=['position与speed等长；位置互异且小于target；速度为正。'])
add(456,'132-pattern','132 模式','132 Pattern','stack',[('nums','[]int')],'bool',[
 (([3,1,4,2],),True,'1小于2小于4'),(([1,2,3,4],),False,'单调递增'),(([-1,3,2,0],),True,'包含负数'),(([1,1,1],),False,'严格不等'),(([],),False,'空')],
 '判断是否存在i<j<k且nums[i]<nums[k]<nums[j]。三个值不要求相邻。','先从右侧寻找一对高低台阶3和2，再向左寻找比2还小的1。','从右往左维护递减栈；被较大值弹出的最大值是合法的2候选。','third保存右侧某个3后面的最大合法2，栈保持待配对的递减3候选。',[('逆向扫描','先处理未来的k和j。'),('更新中值','当前值大于栈顶，弹出的值可担当2。'),('找到小值','若当前值小于已存在的2，三元关系成立。')],['三个下标有顺序，不能直接排序。','相等值不满足严格132关系。'],('O(n)','O(n)','每个值进出栈各一次。'),'''
func solve(nums []int) bool {s:=[]int{};third:=0;have:=false;for i:=len(nums)-1;i>=0;i--{x:=nums[i];if have&&x<third{return true};for len(s)>0&&x>s[len(s)-1]{third=s[len(s)-1];have=true;s=s[:len(s)-1]};s=append(s,x)
 trace("右侧已形成可用的3和2候选",map[string]any{"array":nums,"stack":s,"pointers":map[string]int{"i":i},"variables":map[string]any{"hasMiddle":have,"middle":third}})
 };return false}
''')
