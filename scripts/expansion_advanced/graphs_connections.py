from common import add
add(133,'clone-graph','克隆图','Clone Graph','graph',[('adj','[][]int')],'[][]int',[
 ([[[2,4],[1,3],[2,4],[1,3]]],[[2,4],[1,3],[2,4],[1,3]],'四节点环'),([[]],[],'空图'),([[[]]],[[]],'孤立节点'),([[[2],[1]]],[[2],[1]],'两个节点'),([[[2,3],[1,3],[1,2]]],[[2,3],[1,3],[1,2]],'三角环')],
'输入无向连通图的邻接表，第i行对应编号i+1的节点。参考实现先建立节点对象，再深拷贝节点与连接，最后按编号序列化。本站函数返回克隆图的邻接表；本地判题只能验证拓扑，不能单凭JSON证明对象与原图不共用。',
'复印关系网不能只复制纸面连线：每个旧人物都要对应一个新人物，再把新人物之间的关系接起来。','用旧节点到新节点的映射保证每个节点只创建一次，即使图里有环也不会无限递归。','copies中每个旧节点对应一个独立新节点，复制边只连接新节点对象。',
['建立原图对象：编号映射到节点，邻接表变为指针关系。','BFS创建副本：遇到未复制邻居就创建并入队，再连接新对象。','序列化新图：按节点编号输出新对象的邻接关系。'],['直接返回原邻接表虽然JSON相同，却没有实现对象深拷贝。','只标记访问但不保存映射，会给同一节点创建多个副本。'],('O(V+E)','O(V+E)','每个节点和邻接关系复制一次，映射与新图需要线性空间。'),'''
func solve(adj [][]int) [][]int {
 if len(adj)==0{return [][]int{}}
 type Node struct{Val int;Neighbors []*Node};old:=make([]*Node,len(adj));for i:=range old{old[i]=&Node{Val:i+1}};for i,row:=range adj{for _,v:=range row{old[i].Neighbors=append(old[i].Neighbors,old[v-1])}}
 copies:=map[*Node]*Node{old[0]:{Val:old[0].Val}};q:=[]*Node{old[0]};nodes:=[]map[string]any{};edges:=[]map[string]any{}
 for h:=0;h<len(q);h++{u:=q[h];for _,v:=range u.Neighbors{if copies[v]==nil{copies[v]=&Node{Val:v.Val};q=append(q,v)};copies[u].Neighbors=append(copies[u].Neighbors,copies[v]);edges=append(edges,map[string]any{"from":strconv.Itoa(u.Val),"to":strconv.Itoa(v.Val)})};nodes=append(nodes,map[string]any{"id":strconv.Itoa(u.Val),"label":strconv.Itoa(u.Val)})
 trace("为当前旧节点连接全新的邻居副本",map[string]any{"nodes":nodes,"edges":edges,"variables":map[string]any{"已创建副本":len(copies)}})
 };out:=make([][]int,len(adj));for i,u:=range old{out[i]=[]int{};for _,v:=range copies[u].Neighbors{out[i]=append(out[i],v.Val)}};return out
}''',constraints='0≤节点数≤100；非空时所有节点从1号可达|邻居编号1到n，输入为无向图；各行顺序视为序列化约定',visual='graph')
add(684,'redundant-connection','冗余连接','Redundant Connection','graph',[('edges','[][]int')],'[]int',[
 ([[[1,2],[1,3],[2,3]]],[2,3],'三角闭环'),([[[1,2],[2,3],[3,4],[1,4],[1,5]]],[1,4],'四节点环'),([[[1,2],[2,3],[3,1]]],[3,1],'最后闭环'),([[[2,3],[1,2],[1,3]]],[1,3],'不同输入顺序'),([[[1,2],[2,3],[3,4],[4,5],[2,5]]],[2,5],'部分节点形成环')],
'无向图由一棵含n个节点的树多加一条边得到，节点编号1到n。删除一条边恢复树，若有多个选择返回输入顺序中最后可删除的那条边。',
'每加一条连接，先问两端是否早已通过别的路相连；如果是，新边就闭合了一个环。','并查集维护连通分量。顺序扫描中首次连到同一分量的边，就是唯一环中输入最晚的边。','在处理新边之前，parent准确表达此前所有边形成的连通关系。',
['每点独立成组：初始化parent为自身。','比较两端代表：代表相同说明已有通路。','连接不同分组：合并根，否则返回当前冗余边。'],['只比较端点编号相等，无法发现更长的环。','把有向图的入度判断套到无向冗余边会误判。'],('O(n·α(n))','O(n)','路径压缩和按规模合并使操作均摊近似常数。'),'''
func solve(edges [][]int) []int {
 n:=len(edges);parent,size:=make([]int,n+1),make([]int,n+1);for i:=range parent{parent[i]=i;size[i]=1};var find func(int)int;find=func(x int)int{if parent[x]!=x{parent[x]=find(parent[x])};return parent[x]}
 for _,e:=range edges{a,b:=find(e[0]),find(e[1])
 trace("检查两个端点是否已属于同一个连通分量",map[string]any{"array":parent[1:],"variables":map[string]any{"端点一":e[0],"端点二":e[1],"代表一":a,"代表二":b}})
 if a==b{return e};if size[a]<size[b]{a,b=b,a};parent[b]=a;size[a]+=size[b]};return []int{}
}''',constraints='3≤n≤1000；恰有n条边，原图为树加一条无向边|每条边含两个1到n的不同节点',visual='graph')
add(1584,'min-cost-to-connect-all-points','连接所有点的最小费用','Min Cost to Connect All Points','graph',[('points','[][]int')],'int',[
 ([[[0,0],[2,2],[3,10],[5,2],[7,0]]],20,'多点最小生成树'),([[[3,12],[-2,5],[-4,1]]],18,'负坐标'),([[[0,0]]],0,'单点无需连接'),([[[0,0],[1,1]]],2,'两点'),([[[0,0],[0,1],[1,0],[1,1]]],3,'正方形')],
'任意两点之间连线费用为曼哈顿距离，即横坐标差绝对值加纵坐标差绝对值。求让所有点连通的最小总费用。',
'从一座城市开始拉电网，每次只接入当前离电网最近的一座新城市。','Prim算法选择跨越已连接与未连接集合的最便宜边，逐步构成最小生成树。','best[v]表示未连接点v到当前生成树的最低接入成本。',
['从任一点起步：它的接入费用设为0。','选择最便宜新点：加入树并累计接入费用。','更新其他点：比较它们到新点与到原树的连接成本。'],['把每个点到固定起点的距离相加不一定最省。','欧氏距离与题目要求的曼哈顿距离不同。'],('O(n²)','O(n)','完全图不用显式建全部边，每轮在线计算新点到其他点距离。'),'''
func solve(points [][]int) int {
 n:=len(points);best:=make([]int,n);used:=make([]bool,n);for i:=range best{best[i]=int(1e15)};best[0]=0;total:=0;abs:=func(x int)int{if x<0{return -x};return x}
 for step:=0;step<n;step++{u:=-1;for i:=0;i<n;i++{if !used[i]&&(u==-1||best[i]<best[u]){u=i}};used[u]=true;total+=best[u];for v:=0;v<n;v++{if !used[v]{d:=abs(points[u][0]-points[v][0])+abs(points[u][1]-points[v][1]);best[v]=min(best[v],d)}}
 trace("接入当前费用最小的新点，再更新未接入点的最低成本",map[string]any{"array":best,"active":[]int{u},"variables":map[string]any{"累计费用":total,"新接入点":u}})
 };return total
}''',constraints='1≤点数≤1000；每项为[x,y]，坐标绝对值≤1000000',visual='graph')
add(417,'pacific-atlantic-water-flow','太平洋大西洋水流问题','Pacific Atlantic Water Flow','graph',[('heights','[][]int')],'[][]int',[
 ([[[1,2,2,3,5],[3,2,3,4,4],[2,4,5,3,1],[6,7,1,4,5],[5,1,1,2,4]]],[[0,4],[1,3],[1,4],[2,2],[3,0],[3,1],[4,0]],'两洋交集'),
 ([[[1]]],[[0,0]],'一个格子'),([[[1,1],[1,1]]],[[0,0],[0,1],[1,0],[1,1]],'平地连通'),([[[1,2,3]]],[[0,0],[0,1],[0,2]],'单行两侧触海'),([[[1,2],[3,4]]],[[0,1],[1,0],[1,1]],'逐步升高')],
'上边和左边临太平洋，下边和右边临大西洋。水可向上下左右等高或更低格子流，返回能同时流入两洋的格子坐标。',
'与其让每滴水分别找海，不如从两片海反向爬坡，找到它们各自能追溯到的源头。','反向搜索只能走向等高或更高处，两次边界搜索结果的交集就是答案。','从某海岸可反向到达的格子，恰好能沿原方向把水送到该海。',
['分别收集海岸：上左一组，下右一组。','反向向高处搜索：只走高度不低于当前的邻居。','求交集：两个访问矩阵都为真的位置返回。'],['反向搜索仍向低处走，会颠倒原来的可达关系。','只检查离两片海距离远近，没有考虑高度限制。'],('O(mn)','O(mn)','每片海的反向BFS各访问每格至多一次。'),'''
func solve(heights [][]int) [][]int {
 m,n:=len(heights),len(heights[0]);search:=func(starts [][2]int,name string)[][]bool{seen:=make([][]bool,m);for i:=range seen{seen[i]=make([]bool,n)};q:=[][2]int{};for _,p:=range starts{if !seen[p[0]][p[1]]{seen[p[0]][p[1]]=true;q=append(q,p)}};visited:=[][]int{}
 for h:=0;h<len(q);h++{r,c:=q[h][0],q[h][1];visited=append(visited,[]int{r,c})
 trace("从海岸逆流向高处寻找来源",map[string]any{"matrix":heights,"cell":[]int{r,c},"visited":visited,"variables":map[string]any{"海岸":name}})
 for _,d:=range [][2]int{{1,0},{-1,0},{0,1},{0,-1}}{a,b:=r+d[0],c+d[1];if a>=0&&a<m&&b>=0&&b<n&&!seen[a][b]&&heights[a][b]>=heights[r][c]{seen[a][b]=true;q=append(q,[2]int{a,b})}}};return seen};p,a:=[][2]int{},[][2]int{};for r:=0;r<m;r++{p=append(p,[2]int{r,0});a=append(a,[2]int{r,n-1})};for c:=0;c<n;c++{p=append(p,[2]int{0,c});a=append(a,[2]int{m-1,c})};pac,atl:=search(p,"太平洋"),search(a,"大西洋");out:=[][]int{};for r:=0;r<m;r++{for c:=0;c<n;c++{if pac[r][c]&&atl[r][c]{out=append(out,[]int{r,c})}}};return out
}''',judge='unordered',constraints='非空矩形网格，行列各≤100；高度为非负整数',visual='matrix')
add(542,'zero-one-matrix','01 矩阵','01 Matrix','graph',[('mat','[][]int')],'[][]int',[
 ([[[0,0,0],[0,1,0],[1,1,1]]],[[0,0,0],[0,1,0],[1,2,1]],'最近零距离'),([[[0]]],[[0]],'单个零'),([[[1,0,1]]],[[1,0,1]],'单行'),([[[0,1,1],[1,1,1],[1,1,0]]],[[0,1,2],[1,2,1],[2,1,0]],'多个源点'),([[[0,0],[0,0]]],[[0,0],[0,0]],'全零')],
'对0/1矩阵每个位置，计算到最近0的最少上下左右移动次数。输入保证至少有一个0。',
'所有零格同时点亮，亮光每轮向外走一格；某格首次被照到的轮数就是离最近零的距离。','把全部零同时入队的多源BFS，可一次性计算每个1到最近零的距离。','队列里的距离非递减，格子首次入队的距离已经最小。',
['收集全部零：距离设0并一起入队，其他设-1未访问。','扩展四邻居：尚未访问的格子距离为当前加1。','每格只入队一次：最终距离矩阵直接作为答案。'],['只从一个零出发，会忽略其他更近的零。','从每个1重复搜索会造成大量重复工作。'],('O(mn)','O(mn)','所有格子最多进出队列一次。'),'''
func solve(mat [][]int) [][]int {
 m,n:=len(mat),len(mat[0]);dist:=make([][]int,m);q:=[][2]int{};for i:=0;i<m;i++{dist[i]=make([]int,n);for j:=0;j<n;j++{dist[i][j]=-1;if mat[i][j]==0{dist[i][j]=0;q=append(q,[2]int{i,j})}}}
 for h:=0;h<len(q);h++{r,c:=q[h][0],q[h][1];for _,d:=range [][2]int{{1,0},{-1,0},{0,1},{0,-1}}{a,b:=r+d[0],c+d[1];if a>=0&&a<m&&b>=0&&b<n&&dist[a][b]==-1{dist[a][b]=dist[r][c]+1;q=append(q,[2]int{a,b})}}
 trace("所有零同时扩散，未访问格第一次得到最短距离",map[string]any{"matrix":dist,"cell":[]int{r,c}})
 };return dist
}''',constraints='非空矩形0/1矩阵，行列各≤100|至少存在一个0',visual='matrix')
add(909,'snakes-and-ladders','蛇梯棋','Snakes and Ladders','graph',[('board','[][]int')],'int',[
 ([[[-1,-1,-1],[-1,-1,-1],[-1,-1,-1]]],2,'普通三阶棋盘'),([[[-1,-1],[-1,-1]]],1,'两阶棋盘'),([[[-1,-1,-1],[-1,-1,-1],[-1,9,-1]]],1,'梯子直达终点'),([[[-1,1],[-1,1]]],1,'直接掷到终点'),([[[-1,-1,-1],[-1,-1,-1],[-1,8,-1]]],2,'梯子后再掷一次')],
'n×n棋盘从左下编号1，向右再折返逐行向上直到n²。每次掷骰可前进1到6格；若落点值不是-1，立即跳到该编号，但同一次掷骰只跳一次。求到终点最少掷骰次数。',
'格子编号像蛇一样在棋盘上来回排列，先把编号换成坐标，再把一次骰子和一次跳跃合并成一条边。','每次掷骰成本为1，用BFS；蛇梯跳跃已经包含在这次边的终点中，不再连跳。','dist[x]表示完成所有本次蛇梯跳跃后到达编号x所需最少掷骰次数。',
['转换蛇形编号：从底行向上计算行号，每隔一行反转列号。','枚举六种骰点：先到候选格，再执行至多一次跳跃。','访问跳后位置：首次到达终点的层数就是答案。'],['按普通从左上行优先编号会读取错误蛇梯。','一次骰子连续跳多次会违背规则。'],('O(n²)','O(n²)','每个编号最多入队一次，每次最多六个后继。'),'''
func solve(board [][]int) int {
 n:=len(board);size:=n*n;dist:=make([]int,size+1);for i:=range dist{dist[i]=-1};dist[1]=0;q:=[]int{1}
 for h:=0;h<len(q);h++{u:=q[h];if u==size{return dist[u]};for x:=u+1;x<=min(size,u+6);x++{fromBottom:=(x-1)/n;col:=(x-1)%n;if fromBottom%2==1{col=n-1-col};row:=n-1-fromBottom;v:=x;if board[row][col]!=-1{v=board[row][col]};if dist[v]==-1{dist[v]=dist[u]+1;q=append(q,v)}}
 trace("枚举骰点并执行至多一次蛇梯跳跃",map[string]any{"matrix":board,"queue":q[h:],"variables":map[string]any{"当前编号":u,"掷骰次数":dist[u]}})
 };return -1
}''',constraints='2≤n≤20；board为n×n|每格为-1或1到n²的跳转编号；编号1和n²不设置蛇梯',visual='matrix')
add(1319,'number-of-operations-to-make-network-connected','连通网络的操作次数','Number of Operations to Make Network Connected','graph',[('n','int'),('connections','[][]int')],'int',[
 ([4,[[0,1],[0,2],[1,2]]],1,'挪一条冗余线'),([6,[[0,1],[0,2],[0,3],[1,2],[1,3]]],2,'三个分量'),([6,[[0,1],[0,2],[0,3],[1,2]]],-1,'线缆不足'),([1,[]],0,'一台电脑'),([4,[[0,1],[1,2],[2,3]]],0,'已经连通')],
'n台电脑编号0到n-1，已有无向线缆connections。一次操作可拔下一条线缆改接任意两台电脑，求让网络连通的最少次数；不可能返回-1。',
'已经连通的一团电脑可以视为一个大节点，连接c个大节点至少需要c-1根可移动线。','总线缆不足n-1直接不可能；否则多余线缆足以把全部连通分量接起来。','并查集中的分量数随成功合并减少1，最终分量数决定需要的新连接数。',
['先数线缆：不足n-1时无需继续搜索。','合并已有连接：每次连接不同分量才减少计数。','连接各分量：返回components-1。'],['把每条边都当作成功合并，会把环算成减少分量。','只看分量数量而不检查线缆总量可能错误返回可行。'],('O(n+E·α(n))','O(n)','初始化n个分量，压缩路径并按大小合并。'),'''
func solve(n int,connections [][]int) int {
 if len(connections)<n-1{return -1};parent,size:=make([]int,n),make([]int,n);for i:=range parent{parent[i]=i;size[i]=1};count:=n;var find func(int)int;find=func(x int)int{if parent[x]!=x{parent[x]=find(parent[x])};return parent[x]}
 for _,e:=range connections{a,b:=find(e[0]),find(e[1]);if a!=b{if size[a]<size[b]{a,b=b,a};parent[b]=a;size[a]+=size[b];count--}
 trace("连接不同分量才减少一次分量计数",map[string]any{"array":parent,"variables":map[string]any{"连通分量":count,"还需重接":count-1}})
 };return count-1
}''',constraints='1≤n≤10000；边端点为0到n-1|无自环、无重复无向边',visual='graph',initial='"variables":map[string]any{"电脑数":n,"线缆数":len(connections)}')
add(721,'accounts-merge','账户合并','Accounts Merge','graph',[('accounts','[][]string')],'[][]string',[
 ([[['John','a@mail','b@mail'],['John','b@mail','c@mail'],['Mary','m@mail']]], [['John','a@mail','b@mail','c@mail'],['Mary','m@mail']],'共享邮箱合并'),
 ([[['A','a'],['A','b']]], [['A','a'],['A','b']],'同名不合并'),
 ([[['B','x','y'],['B','y','z'],['B','z','w']]], [['B','w','x','y','z']],'传递合并'),
 ([[]],[],'空账户列表'),
 ([[['C','z','a','z']]], [['C','a','z']],'邮箱去重排序')],
'每条账户第一个字符串是姓名，后面是邮箱。共享任一邮箱的账户属于同一人，关系可传递；同名但无共享邮箱不合并。返回姓名加升序去重邮箱，账户组之间顺序不限。',
'同一个邮箱像身份证线索，把散落的多个账户档案连到一起，最后按连通分量整理。','先用邮箱映射到账户下标，再把出现相同邮箱的账户合并；聚合时按最终根分组。','共享邮箱的账户始终处于同一并查集，分组的邮箱集合去重后完整覆盖原记录。',
['记录邮箱拥有者：首次出现保存下标，再次出现合并两账户。','按最终根收集：每个邮箱只加入它对应的分量。','排序输出：姓名在首位，邮箱按字典序排列。'],['按姓名直接合并会混淆同名不同人。','只合并直接重合而不处理传递关系，会漏掉链式连接。'],('O(M·α(N)+M log M)','O(N+M)','M为邮箱总数，并查集合并后对每组邮箱排序。'),'''
func solve(accounts [][]string) [][]string {
 n:=len(accounts);parent:=make([]int,n);for i:=range parent{parent[i]=i};var find func(int)int;find=func(x int)int{if parent[x]!=x{parent[x]=find(parent[x])};return parent[x]};owner:=map[string]int{}
 for i,a:=range accounts{for _,email:=range a[1:]{if j,ok:=owner[email];ok{parent[find(i)]=find(j)}else{owner[email]=i}}
 trace("共享邮箱把不同账户合并到同一身份分量",map[string]any{"array":parent,"active":[]int{i},"variables":map[string]any{"账户姓名":a[0],"已知邮箱数":len(owner)}})
 };groups:=map[int][]string{};for email,i:=range owner{r:=find(i);groups[r]=append(groups[r],email)};out:=[][]string{};for r,emails:=range groups{sort.Strings(emails);out=append(out,append([]string{accounts[r][0]},emails...))};sort.Slice(out,func(i,j int)bool{return strings.Join(out[i],"|")<strings.Join(out[j],"|")});return out
}''',judge='unordered',constraints='0≤账户数≤1000；每个账户至少有姓名与一个邮箱|共享邮箱的账户保证姓名一致；字符串为非空ASCII',visual='graph')
