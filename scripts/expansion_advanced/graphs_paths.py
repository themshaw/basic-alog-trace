from common import add
add(127,'word-ladder','单词接龙','Word Ladder','graph',[('beginWord','string'),('endWord','string'),('wordList','[]string')],'int',[
 (['hit','cog',['hot','dot','dog','lot','log','cog']],5,'两条最短路线'),(['hit','cog',['hot','dot','dog']],0,'目标缺失'),(['same','same',[]],1,'起终点相同'),(['a','c',['a','b','c']],2,'一步变化'),(['red','tax',['ted','tex','red','tax','tad','den','rex','pee']],4,'多分支')],
'每次只能改一个字母，变化后的单词必须在词典中。返回从beginWord到endWord最短转换序列的单词数量；无法到达返回0。相同起终点返回1。',
'把每个单词看作城市，一次换字母就是一条长度相同的道路，先到的层数就是最短距离。','无权图用BFS，入队时立即标记，避免同一个单词在同一层被反复加入。','队列按距离非递减顺序处理，首次发现单词时其距离已经最短。',
['建立词典：目标不在词典且不等于起点时无解。','逐字尝试变化：每个位置替换a到z，找到可进入且未访问的词。','按层扩展：目标首次入队的距离即最短序列长度。'],['深度优先首次找到的路径不一定最短。','返回边数而非单词个数会少1。'],('O(N·L²·26)','O(NL)','每个词最多访问一次，枚举字母并构造长度L的新词。'),'''
func solve(beginWord,endWord string,wordList []string) int {
 if beginWord==endWord{return 1};dict:=map[string]bool{};for _,w:=range wordList{dict[w]=true};if !dict[endWord]{return 0};q:=[]string{beginWord};distance:=map[string]int{beginWord:1}
 for head:=0;head<len(q);head++{word:=q[head];b:=[]byte(word)
 trace("按最短距离逐层扩展当前单词",map[string]any{"queue":q[head:],"variables":map[string]any{"当前单词":word,"序列长度":distance[word]}})
 for i:=range b{old:=b[i];for c:=byte('a');c<='z';c++{b[i]=c;next:=string(b);if dict[next]&&distance[next]==0{distance[next]=distance[word]+1;if next==endWord{return distance[next]};q=append(q,next)}};b[i]=old}}
 return 0
}''',difficulty='hard',constraints='均为小写英文词且长度相同，1≤词长≤10|词典最多500个互异单词',visual='graph')
add(126,'word-ladder-ii','单词接龙 II','Word Ladder II','graph',[('beginWord','string'),('endWord','string'),('wordList','[]string')],'[][]string',[
 (['hit','cog',['hot','dot','dog','lot','log','cog']],[['hit','hot','dot','dog','cog'],['hit','hot','lot','log','cog']],'全部最短路线'),(['a','c',['a','b','c']],[['a','c']],'一步到达'),(['hit','cog',['hot']],[],'不能到达'),(['same','same',[]],[['same']],'起终点相同'),(['aa','bb',['ab','ba','bb']],[['aa','ab','bb'],['aa','ba','bb']],'两位变化')],
'返回单词接龙的所有最短转换序列。每步改一个字母，中间及终点必须在词典；每条序列内部必须按转换顺序排列。',
'先用广搜画出最短路层级，再从终点沿所有合法前驱倒着收集路线。','一个单词可以有多个同一最短层的前驱，不能首次访问后就抹掉其他等长来源。','parents只保留距离恰好小1的前驱，因此回溯不会包含绕路或环。',
['BFS定最短距离：首次发现时入队。','合并等长前驱：若另一来源也产生相同最短距离，就追加到parents。','逆向还原：从终点回到起点，反转路径后保存。'],['只保存一个前驱会漏掉其他最短路径。','直接DFS枚举所有路径会探索大量不必要绕路。'],('O(N·L²·26+答案总长度)','O(NL+前驱边数+答案总长度)','广搜构建最短路DAG，回溯仅枚举答案。'),'''
func solve(beginWord,endWord string,wordList []string) [][]string {
 out:=[][]string{};if beginWord==endWord{return [][]string{{beginWord}}};dict:=map[string]bool{};for _,w:=range wordList{dict[w]=true};if !dict[endWord]{return out};dist:=map[string]int{beginWord:0};parents:=map[string][]string{};q:=[]string{beginWord}
 for head:=0;head<len(q);head++{w:=q[head];b:=[]byte(w);for i:=range b{old:=b[i];for c:=byte('a');c<='z';c++{b[i]=c;t:=string(b);if !dict[t]{continue};d,seen:=dist[t];if !seen{dist[t]=dist[w]+1;parents[t]=append(parents[t],w);q=append(q,t)}else if d==dist[w]+1{parents[t]=append(parents[t],w)}};b[i]=old}
 trace("保留所有来自上一最短层的前驱",map[string]any{"queue":q[head:],"variables":map[string]any{"当前单词":w,"最短边数":dist[w]}})
 };if _,ok:=dist[endWord];!ok{return out};path:=[]string{};var dfs func(string)
 dfs=func(w string){path=append(path,w);if w==beginWord{p:=append([]string{},path...);for l,r:=0,len(p)-1;l<r;l,r=l+1,r-1{p[l],p[r]=p[r],p[l]};out=append(out,p)}else{for _,v:=range parents[w]{dfs(v)}};path=path[:len(path)-1]};dfs(endWord);return out
}''',difficulty='hard',judge='unordered',constraints='小写英文词且等长，词长≤8|词典最多60词；输入的最短路径总字符数≤20000',visual='graph')
add(399,'evaluate-division','除法求值','Evaluate Division','graph',[('equations','[][]string'),('values','[]float64'),('queries','[][]string')],'[]float64',[
 ([[['a','b'],['b','c']],[2.0,3.0],[['a','c'],['b','a'],['a','e'],['a','a'],['x','x']]],[6.0,0.5,-1.0,1.0,-1.0],'连乘与未知变量'),
 ([[['x','y']],[4.0],[['y','x'],['x','y']]],[0.25,4.0],'反向边'),([[],[],[['a','a']]],[ -1.0],'空关系'),
 ([[['a','b'],['c','d']],[2.0,5.0],[['a','d'],['d','c']]],[ -1.0,0.2],'不同连通块'),([[['p','q'],['q','r']],[0.5,4.0],[['p','r'],['r','p']]],[2.0,0.5],'小数权重')],
'已知equations[i][0]/equations[i][1]=values[i]，求每个查询的比值。未知变量或不连通返回-1。输入关系保证一致且除数非零。',
'换汇经过几种货币时，把每段汇率相乘；反向走则使用倒数。','把比值建为带权双向图，沿路径相乘即可得到两变量之比。','搜索到变量v时累积值表示起点除以v；每次乘边权仍维持这一关系。',
['建立正反两条边：a到b是v，b到a是1/v。','先判断变量是否存在：未知x/x也必须返回-1。','按路径连乘：搜索成功返回乘积，访问集合防止循环。'],['未知变量除自身不应该直接返回1。','反向边也使用原比值，会把倒数算错。'],('O((Q+1)·(V+E))','O(V+E)','先线性建图，每个查询独立遍历最多一个连通分量；动画布局排序只在trace辅助函数中执行。'),'''
func solve(equations [][]string,values []float64,queries [][]string) []float64 {
 type edge struct{to string;weight float64};g:=map[string][]edge{};for i,e:=range equations{g[e[0]]=append(g[e[0]],edge{e[1],values[i]});g[e[1]]=append(g[e[1]],edge{e[0],1/values[i]})};out:=[]float64{}
 names:=[]string{};for name:=range g{names=append(names,name)};graphEdges:=[]map[string]any{};for i,e:=range equations{graphEdges=append(graphEdges,map[string]any{"from":e[0],"to":e[1],"label":strconv.FormatFloat(values[i],'g',-1,64)})}
 for _,query:=range queries{start,end:=query[0],query[1];seen:=map[string]bool{};path:=[]string{};var dfs func(string,float64)float64
 dfs=func(v string,value float64)float64{path=append(path,v);defer func(){path=path[:len(path)-1]}()
 trace("沿边连乘，累计起点到当前变量的比值",divisionFrame(names,graphEdges,path,value,start,end))
 if v==end{return value};seen[v]=true
 for _,e:=range g[v]{if !seen[e.to]{if r:=dfs(e.to,value*e.weight);r!=-1{return r}}};return -1};if _,ok:=g[start];!ok{out=append(out,-1);continue};if _,ok:=g[end];!ok{out=append(out,-1);continue};out=append(out,dfs(start,1))};return out
}
func divisionFrame(names []string,edges []map[string]any,path []string,value float64,start,end string) map[string]any {
 names=append([]string{},names...);sort.Strings(names);nodes:=[]map[string]any{};for _,name:=range names{status:="idle";if len(path)>0&&name==path[len(path)-1]{status="active"};nodes=append(nodes,map[string]any{"id":name,"label":name,"status":status})}
 visible:=[]map[string]any{};for _,e:=range edges{copyEdge:=map[string]any{"from":e["from"],"to":e["to"],"label":e["label"]};for i:=1;i<len(path);i++{if e["from"]==path[i-1]&&e["to"]==path[i]{copyEdge["active"]=true};if e["to"]==path[i-1]&&e["from"]==path[i]{weight,_:=strconv.ParseFloat(e["label"].(string),64);copyEdge=map[string]any{"from":path[i-1],"to":path[i],"label":strconv.FormatFloat(1/weight,'g',-1,64),"active":true}}};visible=append(visible,copyEdge)}
 return map[string]any{"nodes":nodes,"edges":visible,"path":path,"variables":map[string]any{"起点":start,"目标":end,"累计比值":value}}
}''',judge='float',constraints='每个关系和查询恰含两个非空变量名|关系数量、查询数量各≤100；values长度与equations相同|比值为正有限数，关系相互一致',visual='graph')
add(743,'network-delay-time','网络延迟时间','Network Delay Time','graph',[('times','[][]int'),('n','int'),('k','int')],'int',[
 ([[[2,1,1],[2,3,1],[3,4,1]],4,2],2,'信号到所有节点'),([[],1,1],0,'只有起点'),([[[1,2,1]],2,2],-1,'方向不可逆'),([[[1,2,5],[1,3,1],[3,2,1]],3,1],2,'绕行更快'),([[[1,2,0]],2,1],0,'零权边')],
'times每项为[起点,终点,耗时]，节点编号1到n。从k发出信号，求全部节点收到信号的最早时刻；有节点不可达返回-1。',
'最早能确定的站点，就像当前最先收到消息的城市；从它继续把消息发向邻居。','非负边权保证当前未确定节点中距离最小者不可能再被其他绕路改善。','done中的距离已经是最终最短距离；dist是当前已知的距离上界。',
['初始化距离：起点0，其余为无穷大。','取最小未确定点：锁定它并松弛所有出边。','取最晚到达时间：所有距离最大值，不可达则-1。'],['把有向边当无向边，会传到原本不可达的节点。','返回距离总和并不是全部收到的时间。'],('O(n²+E)','O(n+E)','使用线性选最小的Dijkstra，适合本地中等规模演示。'),'''
func solve(times [][]int,n,k int) int {
 g:=make([][][2]int,n);for _,e:=range times{g[e[0]-1]=append(g[e[0]-1],[2]int{e[1]-1,e[2]})};const inf=int(1e15);dist:=make([]int,n);done:=make([]bool,n);for i:=range dist{dist[i]=inf};dist[k-1]=0
 for step:=0;step<n;step++{u:=-1;for i:=0;i<n;i++{if !done[i]&&(u==-1||dist[i]<dist[u]){u=i}};if u==-1||dist[u]==inf{return -1};done[u]=true;for _,e:=range g[u]{dist[e[0]]=min(dist[e[0]],dist[u]+e[1])}
 trace("锁定当前最早收到信号的节点，再尝试更新邻居",map[string]any{"array":dist,"active":[]int{u},"variables":map[string]any{"确定节点编号":u+1}})
 };answer:=0;for _,d:=range dist{answer=max(answer,d)};return answer
}''',constraints='1≤n≤200；1≤k≤n|times每项[u,v,w]，1≤u,v≤n，0≤w≤10000',visual='graph')
add(787,'cheapest-flights-within-k-stops','K 站中转内最便宜的航班','Cheapest Flights Within K Stops','graph',[('n','int'),('flights','[][]int'),('src','int'),('dst','int'),('k','int')],'int',[
 ([3,[[0,1,100],[1,2,100],[0,2,500]],0,2,1],200,'允许一次中转'),([3,[[0,1,100],[1,2,100],[0,2,500]],0,2,0],500,'仅直飞'),([3,[[0,1,100]],0,2,2],-1,'无法到达'),([2,[[0,1,3]],0,0,0],0,'无需出发'),([3,[[0,1,0],[1,2,0]],0,2,1],0,'零价路线')],
'节点编号0到n-1，flights每项[出发,到达,价格]。从src到dst最多经过k个中间站，即最多乘k+1段航班，求最低价格，无法到达返回-1。',
'按最多能飞几段航班逐层算账，本轮只能用上轮的价格继续飞一段。','受边数限制的Bellman-Ford每轮必须复制旧距离，避免一轮串联多段航班。','第r轮结束的dist[v]是至多r段航班到达v的最低费用。',
['起点费用为0：其他机场不可达。','逐轮放宽一段：所有航班只从上一轮dist读取。','执行k+1轮：读取目的地费用，仍无穷则无解。'],['原地修改dist会在一轮内使用多段航班。','把k个中转站误当成k段航班会少飞一段。'],('O((k+1)·(E+n))','O(n)','每轮复制n个距离并扫描全部航班。'),'''
func solve(n int,flights [][]int,src,dst,k int) int {
 const inf=int(1e15);dist:=make([]int,n);for i:=range dist{dist[i]=inf};dist[src]=0
 for round:=0;round<=k;round++{next:=append([]int{},dist...);for _,f:=range flights{if dist[f[0]]!=inf{next[f[1]]=min(next[f[1]],dist[f[0]]+f[2])}};dist=next
 trace("本轮只从上一轮费用出发，恰好多允许一段航班",map[string]any{"array":dist,"variables":map[string]any{"最多航班段数":round+1}})
 };if dist[dst]==inf{return -1};return dist[dst]
}''',constraints='1≤n≤100；0≤src,dst<n；0≤k<n|flights每项[u,v,price]，价格非负且≤10000',visual='graph',initial='"variables":map[string]any{"机场数":n,"起点":src,"终点":dst,"最多中转":k}')
add(1091,'shortest-path-in-binary-matrix','二进制矩阵中的最短路径','Shortest Path in Binary Matrix','graph',[('grid','[][]int')],'int',[
 ([[[0,1],[1,0]]],2,'允许斜走'),([[[0,0,0],[1,1,0],[1,1,0]]],4,'绕过障碍'),([[[1]]],-1,'起点受阻'),([[[0]]],1,'单格通路'),([[[0,1,1],[1,1,1],[1,1,0]]],-1,'完全隔断')],
'n×n网格中0可走、1不可走，允许横竖及对角共8方向移动。求左上到右下的最短路径经过格子数，无法到达返回-1。',
'水波从起点同时向八个方向扩散，第一次碰到终点时的波数就是最短步程。','每次移动代价相同，用BFS并在入队时标记，保证一个格子只扩展一次。','dist[r][c]保存第一次到达格子时经过的格子数，起点计1。',
['检查首尾：任一被封闭立即失败。','扩展八邻居：检查边界、障碍和访问标记。','首次到终点返回：队列保证此时路径最短。'],['只允许四方向会漏掉题目允许的对角路线。','起点计0返回的是边数，不是经过格子数。'],('O(n²)','O(n²)','每个格子最多入队一次，检查八个邻居。'),'''
func solve(grid [][]int) int {
 n:=len(grid);if grid[0][0]!=0||grid[n-1][n-1]!=0{return -1};dist:=make([][]int,n);for i:=range dist{dist[i]=make([]int,n)};dist[0][0]=1;q:=[][2]int{{0,0}};visited:=[][]int{{0,0}}
 for h:=0;h<len(q);h++{r,c:=q[h][0],q[h][1]
 trace("按最短格子数扩展八个方向",map[string]any{"matrix":grid,"cell":[]int{r,c},"visited":visited,"variables":map[string]any{"经过格子":dist[r][c]}})
 if r==n-1&&c==n-1{return dist[r][c]};for dr:=-1;dr<=1;dr++{for dc:=-1;dc<=1;dc++{nr,nc:=r+dr,c+dc;if nr>=0&&nr<n&&nc>=0&&nc<n&&grid[nr][nc]==0&&dist[nr][nc]==0{dist[nr][nc]=dist[r][c]+1;q=append(q,[2]int{nr,nc});visited=append(visited,[]int{nr,nc})}}}}
 return -1
}''',constraints='1≤n≤100，grid为n×n的0/1矩阵',visual='matrix')
add(752,'open-the-lock','打开转盘锁','Open the Lock','graph',[('deadends','[]string'),('target','string')],'int',[
 ([['0201','0101','0102','1212','2002'],'0202'],6,'绕开禁止状态'),([['8888'],'0009'],1,'可向下拨动'),([['0000'],'8888'],-1,'起点禁止'),([[],'0000'],0,'已经打开'),([['8887','8889','8878','8898','8788','8988','7888','9888'],'8888'],-1,'目标被围')],
'四位转盘从0000开始，每次将一位数字加1或减1，9与0循环。不得经过deadends中的状态，求到target的最少拨动次数；无路返回-1。',
'一把锁的每种数字组合都是一个房间，每次拨动通向八个邻居房间。','状态空间只有10000种，BFS可以找到最少拨动次数，禁止状态相当于封闭房间。','seen中的合法状态只入队一次，队列按拨动次数逐层展开。',
['先排除死起点：0000禁止就不能迈出第一步。','生成八个邻居：四个位置各尝试正反一格。','标记后入队：避免反复来回拨动形成循环。'],['忘记9与0循环会断开合法边。','目标等于0000时，仍应先检查起点是否被禁止。'],('O(10000·4)','O(10000)','每个四位状态只访问一次，生成八个邻居。'),'''
func solve(deadends []string,target string) int {
 seen:=map[string]bool{};for _,s:=range deadends{seen[s]=true};if seen["0000"]{return -1};seen["0000"]=true;q:=[]string{"0000"};depth:=0
 for head:=0;head<len(q);{end:=len(q)
 trace("同一波候选拥有相同拨动次数",map[string]any{"queue":q[head:min(end,head+12)],"variables":map[string]any{"拨动次数":depth,"本层状态数":end-head,"目标":target}})
 for head<end{s:=q[head];head++;if s==target{return depth};for i:=0;i<4;i++{for _,d:=range []int{-1,1}{b:=[]byte(s);b[i]=byte((int(b[i]-'0')+d+10)%10)+'0';t:=string(b);if !seen[t]{seen[t]=true;q=append(q,t)}}}};depth++};return -1
}''',constraints='target和deadends每项都为四位十进制数字串|deadends最多500个互异状态',visual='graph')
add(332,'reconstruct-itinerary','重新安排行程','Reconstruct Itinerary','graph',[('tickets','[][]string')],'[]string',[
 ([[['MUC','LHR'],['JFK','MUC'],['SFO','SJC'],['LHR','SFO']]],['JFK','MUC','LHR','SFO','SJC'],'单一路径'),
 ([[['JFK','KUL'],['JFK','NRT'],['NRT','JFK']]],['JFK','NRT','JFK','KUL'],'不能贪心走入死路'),
 ([[]],['JFK'],'没有航班'),([[['JFK','A'],['A','JFK'],['JFK','A']]],['JFK','A','JFK','A'],'重复票都要用'),
 ([[['JFK','B'],['JFK','A'],['A','JFK'],['B','JFK']]],['JFK','A','JFK','B','JFK'],'字典序最小')],
'从JFK出发，恰好使用每张有向机票一次。输入保证存在完整行程，返回字典序最小的机场序列；重复机票视为不同票。',
'先一路走到无路可走，再把这段放在最终行程尾部；有分支的机场会在回溯时把小环拼回主路线。','这是有向欧拉路径。按字典序消费边，后序加入机场再整体反转，可避开过早走进终点的陷阱。','每张机票只从邻接表弹出一次；节点在没有剩余出边时进入逆序答案。',
['邻接表倒序排序：从尾部弹出即得到最小目标机场。','递归用尽出边：重复票也分别消费。','后序拼接并反转：无出边后记录机场，最后反转整个序列。'],['每次走字典序最小边并立即输出，可能提前卡在终点。','把机票存成集合会丢失重复边。'],('O(E log E)','O(E)','排序邻接表，随后每张机票只处理一次。'),'''
func solve(tickets [][]string) []string {
 g:=map[string][]string{};for _,e:=range tickets{g[e[0]]=append(g[e[0]],e[1])};for v:=range g{sort.Sort(sort.Reverse(sort.StringSlice(g[v])))};reverse:=[]string{};var visit func(string)
 visit=func(v string){for len(g[v])>0{last:=len(g[v])-1;to:=g[v][last];g[v]=g[v][:last]
 trace("消费一张机票；等后续路径走完再拼接当前机场",map[string]any{"variables":map[string]any{"从":v,"到":to},"path":reverse})
 visit(to)};reverse=append(reverse,v)};visit("JFK");for l,r:=0,len(reverse)-1;l<r;l,r=l+1,r-1{reverse[l],reverse[r]=reverse[r],reverse[l]};return reverse
}''',difficulty='hard',constraints='机票数≤300，机场名为非空ASCII大写串|保证所有机票可从JFK组成一条使用每票一次的完整行程',visual='graph')
