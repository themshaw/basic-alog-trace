from common import add
LRU='''
type CacheNode struct {Key,Value int;Prev,Next *CacheNode}
func unlink(n *CacheNode){n.Prev.Next=n.Next;n.Next.Prev=n.Prev}
func cacheKeys(head,tail *CacheNode)[]int{out:=[]int{};for n:=head.Next;n!=tail;n=n.Next{out=append(out,n.Key)};return out}
'''
add(146,'lru-cache','LRU 缓存','LRU Cache','design',[('capacity','int'),('ops','[]string'),('keys','[]int'),('values','[]int')],'[]int',[
 ((2,['put','put','get','put','get','get'],[1,2,1,3,2,3],[10,20,0,30,0,0]),[0,0,10,0,-1,30],'读取更新新鲜度'),((0,['put','get'],[1,1],[5,0]),[0,-1],'零容量扩展'),((1,['put','put','get'],[1,1,1],[2,3,0]),[0,0,3],'覆盖原键'),((2,['get'],[9],[0]),[-1],'缺失键'),((1,['put','put','get','get'],[1,2,1,2],[5,6,0,0]),[0,0,-1,6],'淘汰旧键')],
 '容量capacity的LRU缓存，按ops执行put/get。put使用对应key/value且输出0；get输出缓存值或-1。三个操作数组等长。允许容量0。','桌上只能摆几本常用书，每次翻阅都移到最顺手处，放不下时移走最久没碰的那本。','哈希表定位节点，双向链表维护使用顺序，查询与移动都不必扫描。','链表从头到尾按最近使用到最久未使用排列，map与链表节点一一对应。',[('常数定位','map[key]找到值与所在链表节点。'),('更新新鲜度','get命中或put覆盖都把节点移到头部。'),('淘汰尾部','新键让容量超限时删除尾前节点并同步删map。')],['get命中不更新顺序会违反LRU。','只删链表不删map会残留过期键。'],('每操作 O(1)','O(capacity)','map查找与双向链表摘插都是常数操作。'),'''
func solve(capacity int,ops []string,keys []int,values []int) []int {head,tail:=&CacheNode{},&CacheNode{};head.Next=tail;tail.Prev=head;items:=map[int]*CacheNode{};front:=func(n *CacheNode){n.Prev=head;n.Next=head.Next;head.Next.Prev=n;head.Next=n};out:=[]int{};for i,op:=range ops{answer:=0;node,ok:=items[keys[i]];if op=="get"{answer=-1;if ok{answer=node.Value;unlink(node);front(node)}}else if capacity>0{if ok{node.Value=values[i];unlink(node);front(node)}else{node=&CacheNode{Key:keys[i],Value:values[i]};items[keys[i]]=node;front(node);if len(items)>capacity{victim:=tail.Prev;unlink(victim);delete(items,victim.Key)}}};out=append(out,answer)
 trace("左侧最近使用，右侧是下一个淘汰候选",map[string]any{"queue":cacheKeys(head,tail),"variables":map[string]any{"operation":op,"key":keys[i]},"result":out})
 };return out}
''',helpers=LRU,limits=['capacity≥0；ops仅put/get，keys、values与ops等长；值为非负整数，-1保留为缺失。'])
HEAPS='''
type NumHeap struct {A []int;Max bool}
func(h NumHeap)Len()int{return len(h.A)}
func(h NumHeap)Less(i,j int)bool{if h.Max{return h.A[i]>h.A[j]};return h.A[i]<h.A[j]}
func(h NumHeap)Swap(i,j int){h.A[i],h.A[j]=h.A[j],h.A[i]}
func(h *NumHeap)Push(x any){h.A=append(h.A,x.(int))}
func(h *NumHeap)Pop()any{n:=len(h.A);v:=h.A[n-1];h.A=h.A[:n-1];return v}
'''
add(295,'find-median-data-stream','数据流的中位数','Find Median from Data Stream','heap',[('nums','[]int')],'[]float64',[
 (([1,2,3,4],),[1,1.5,2,2.5],'每次插入后查询'),(([],),[],'空流'),(([5],),[5],'单值'),(([-3,-1,-2],),[-3,-2,-2],'负数'),(([2,2,2],),[2,2,2],'重复')],
 '依次插入nums中的值，每次插入后返回当前全部值的中位数，偶数个取中间两值平均。','两堆货物分成较小半和较大半，只需看两堆交界的顶层。','小半用最大堆，大半用最小堆；保持大小差最多1且小半不少于大半。','小半所有值≤大半所有值，小半大小等于大半或多1。',[('分配新值','与小半最大值比较决定进入哪堆。'),('平衡数量','把多的一堆顶元素移到另一堆。'),('读取边界','奇数读小半堆顶，偶数取两顶平均。')],['两个堆不能都用最小堆。','先转float64再求平均避免整数除法截断。'],('每次 O(log n)','O(n)','插入和重平衡执行常数次堆操作。'),'''
func solve(nums []int) []float64 {lo,hi:=&NumHeap{Max:true},&NumHeap{};out:=[]float64{};for _,v:=range nums{if lo.Len()==0||v<=lo.A[0]{heap.Push(lo,v)}else{heap.Push(hi,v)};if lo.Len()<hi.Len(){heap.Push(lo,heap.Pop(hi))};if lo.Len()>hi.Len()+1{heap.Push(hi,heap.Pop(lo))};median:=float64(lo.A[0]);if lo.Len()==hi.Len(){median=(float64(lo.A[0])+float64(hi.A[0]))/2};out=append(out,median)
 trace("两堆数量平衡，边界决定中位数",map[string]any{"array":lo.A,"auxiliary":hi.A,"variables":map[string]any{"median":median},"result":out})
 };return out}
''',helpers=HEAPS,judge='float',level='hard',limits=['nums可为空；值绝对值≤1000000，返回每个非空前缀的中位数。'])
add(355,'design-twitter','设计推特时间线','Design Twitter','design',[('ops','[]string'),('args','[][]int')],'[][]int',[
 ((['postTweet','getNewsFeed','follow','postTweet','getNewsFeed','unfollow','getNewsFeed'],[[1,5],[1],[1,2],[2,6],[1],[1,2],[1]]),[[],[5],[],[],[6,5],[],[5]],'关注与取消'),((['getNewsFeed'],[[1]]),[[]],'无推文'),((['postTweet','follow','getNewsFeed'],[[1,7],[1,1],[1]]),[[],[],[7]],'自己不重复'),((['follow','postTweet','postTweet','getNewsFeed'],[[1,2],[2,8],[1,9],[1]]),[[],[],[],[9,8]],'按时间而非ID'),((['unfollow','getNewsFeed'],[[1,2],[1]]),[[],[]],'取消不存在关系')],
 '操作postTweet(user,tweet)、follow(user,other)、unfollow(user,other)、getNewsFeed(user)。每个操作输出一个数组，修改操作为空，查询返回自己和关注者最近最多10条推文ID，新到旧。推文ID全局唯一。','每位作者各有一条按时间排列的新闻带，把关注作者各自最新的一条放入候选堆，取走后补上同作者上一条。','这是多条有序流的K路归并，不必收集并排序所有历史推文。','堆中最多保留每位可见作者的一条当前候选，堆顶是尚未输出的最新推文。',[('分作者记录','每次发文带全局递增时间戳存入作者列表。'),('初始化候选','每个可见作者的最后一条进入最大堆。'),('逐条补位','弹出最新后把同作者上一条入堆，最多取10次。')],['按tweetID排序不能代表发布时间。','自己不应重复加入关注集合。'],('发文/关注均摊 O(1)，查询 O(F+10 log F)','O(推文数+关注关系数)','F是可见作者数，使用heap.Init建堆后最多弹出10次。'),'''
func solve(ops []string,args [][]int) [][]int {posts:=map[int][]Post{};follows:=map[int]map[int]bool{};clock:=0;out:=[][]int{};for i,op:=range ops{a:=args[i];row:=[]int{};switch op{case "postTweet":posts[a[0]]=append(posts[a[0]],Post{a[1],clock});clock++;case "follow":if a[0]!=a[1]{if follows[a[0]]==nil{follows[a[0]]=map[int]bool{}};follows[a[0]][a[1]]=true};case "unfollow":delete(follows[a[0]],a[1]);case "getNewsFeed":users:=[]int{a[0]};for u:=range follows[a[0]]{users=append(users,u)};h:=&FeedHeap{};for _,u:=range users{p:=posts[u];if len(p)>0{j:=len(p)-1;*h=append(*h,Feed{u,j,p[j].Time,p[j].ID})}};heap.Init(h);for len(row)<10&&h.Len()>0{e:=heap.Pop(h).(Feed);row=append(row,e.ID);if e.Index>0{j:=e.Index-1;p:=posts[e.User][j];heap.Push(h,Feed{e.User,j,p.Time,p.ID})}}};out=append(out,row)
 trace("按作者保留历史，用候选堆合并最新消息",map[string]any{"array":row,"variables":map[string]any{"operation":op,"clock":clock},"result":out})
 };return out}
''',helpers='''
type Post struct {ID,Time int}
type Feed struct {User,Index,Time,ID int}
type FeedHeap []Feed
func(h FeedHeap)Len()int{return len(h)}
func(h FeedHeap)Less(i,j int)bool{return h[i].Time>h[j].Time}
func(h FeedHeap)Swap(i,j int){h[i],h[j]=h[j],h[i]}
func(h *FeedHeap)Push(x any){*h=append(*h,x.(Feed))}
func(h *FeedHeap)Pop()any{a:=*h;x:=a[len(a)-1];*h=a[:len(a)-1];return x}
''',limits=['ops与args等长；参数数量按题面操作；推文ID全局唯一。'])
add(380,'insert-delete-getrandom','常数时间插入删除和随机取值','Insert Delete GetRandom O(1)','design',[('ops','[]string'),('values','[]int')],'[]int',[
 ((['insert','remove','insert','getRandom','remove','getRandom'],[1,2,2,0,1,0]),[1,0,1,1,1,2],'删除后补位'),(([],[]),[],'无操作'),((['getRandom'],[0]),[-1],'空集合扩展'),((['insert','insert','remove','remove'],[3,3,3,3]),[1,0,1,0],'重复操作'),((['insert','getRandom','remove','getRandom'],[-1,0,-1,0]),[1,-1,1,-1],'成员负一与空状态')],
 'ops为insert/remove/getRandom，values等长。insert/remove成功返回1、失败0；getRandom返回当前任意成员，空集合本地约定-1。此练习验证集合合法结果与O(1)结构，不对随机分布作统计判定；参考使用伪随机状态选择下标。','删掉抽屉中间一个物品时，把最后一个搬进空位，并更新地址簿。','数组提供按下标访问，哈希表提供值的位置；交换末尾避免整段搬移。','map[value]恰好是该值在紧凑数组中的下标，每值只出现一次。',[('插入末端','不存在时追加并记录新下标。'),('交换删除','把末尾值搬到被删位置并修改映射，再缩短数组。'),('按位抽取','对当前长度取伪随机下标，返回对应成员。')],['交换后忘记更新末尾值下标会破坏下次删除。','直接删除数组中间需要O(n)移动。'],('每次均摊 O(1)','O(n)','哈希定位和末尾交换，动态切片追加均摊常数。'),'''
func solve(ops []string,values []int) []int {a:=[]int{};index:=map[int]int{};out:=[]int{};seed:=uint64(88172645463325252);for i,op:=range ops{v:=values[i];answer:=0;switch op{case "insert":if _,ok:=index[v];!ok{index[v]=len(a);a=append(a,v);answer=1};case "remove":if j,ok:=index[v];ok{last:=a[len(a)-1];a[j]=last;index[last]=j;a=a[:len(a)-1];delete(index,v);answer=1};case "getRandom":answer=-1;if len(a)>0{seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;answer=a[seed%uint64(len(a))]}};out=append(out,answer)
 trace("紧凑数组与值下标映射保持同步",map[string]any{"array":a,"variables":map[string]any{"operation":op},"result":out})
 };return out}
''',limits=['ops仅insert/remove/getRandom，values等长；getRandom忽略对应values项。'])
LFU='''
type FNode struct {Key,Value,Freq int;Prev,Next *FNode}
type FList struct {Head,Tail *FNode;Size int}
func newFList()*FList {h,t:=&FNode{},&FNode{};h.Next=t;t.Prev=h;return &FList{Head:h,Tail:t}}
func(l *FList)remove(n *FNode){n.Prev.Next=n.Next;n.Next.Prev=n.Prev;l.Size--}
func(l *FList)front(n *FNode){n.Prev=l.Head;n.Next=l.Head.Next;l.Head.Next.Prev=n;l.Head.Next=n;l.Size++}
func frequencyState(groups map[int]*FList,minFreq int,op string,key int,out []int)map[string]any {
 frequencies:=[]int{};for f,l:=range groups{if l.Size>0{frequencies=append(frequencies,f)}};sort.Ints(frequencies)
 rows:=[][]string{{"频次","键","值","新旧"}};candidate:="空缓存"
 for _,f:=range frequencies{l:=groups[f];rank:=1;for n:=l.Head.Next;n!=l.Tail;n=n.Next{position:="#"+strconv.Itoa(rank);if n.Prev==l.Head{position="MRU"};if n.Next==l.Tail{position="LRU";if l.Size==1{position="唯一"};if f==minFreq{candidate=strconv.Itoa(n.Key)}};rows=append(rows,[]string{strconv.Itoa(f),strconv.Itoa(n.Key),strconv.Itoa(n.Value),position});rank++}}
 return map[string]any{"matrix":rows,"variables":map[string]any{"minFrequency":minFreq,"operation":op,"key":key,"nextEviction":candidate,"order":"频次从小到大；每组从上到下 MRU → LRU"},"result":out}
}
'''
add(460,'lfu-cache','LFU 缓存','LFU Cache','design',[('capacity','int'),('ops','[]string'),('keys','[]int'),('values','[]int')],'[]int',[
 ((2,['put','put','get','put','get','get','put','get','get'],[1,2,1,3,2,3,4,1,4],[1,2,0,3,0,0,4,0,0]),[0,0,1,0,-1,3,0,-1,4],'频次优先同频LRU'),((0,['put','get'],[1,1],[9,0]),[0,-1],'零容量'),((1,['put','put','get'],[1,1,1],[2,3,0]),[0,0,3],'覆盖增加频次'),((2,['put','put','put','get','get'],[1,2,3,1,2],[1,2,3,0,0]),[0,0,0,-1,2],'同频淘汰最久未用'),((1,['get'],[4],[0]),[-1],'未命中不增频')],
 'put/get接口同LRU，但满容量时先淘汰访问次数最少的键；同频次淘汰最久未使用者。新键频次1，get命中和put覆盖都加1。修改操作输出0，缺失get输出-1。','书架先淘汰最少翻阅的书，翻阅次数相同再看谁最久没被碰过。','频次映射到双向链表，每个频次组内部按LRU排列；minFreq直接定位淘汰组。','每键只在其真实频次的链表中，minFreq指向所有缓存键的最小频次。',[('按频次分组','每组头部最新、尾部最旧。'),('访问升级','从旧频次组摘下，频次加1后放新组头。'),('最小组淘汰','从minFreq组尾删除；新插入后minFreq置1。')],['同频也有LRU规则，不能任意删除。','最小频次组被搬空时必须推进minFreq。'],('每操作 O(1)','O(capacity)','键定位、频次组定位、组内摘插都为常数；trace排序不计普通解法。'),'''
func solve(capacity int,ops []string,keys []int,values []int) []int {items:=map[int]*FNode{};groups:=map[int]*FList{};minFreq:=0;group:=func(f int)*FList{if groups[f]==nil{groups[f]=newFList()};return groups[f]};touch:=func(n *FNode){old:=groups[n.Freq];old.remove(n);if n.Freq==minFreq&&old.Size==0{minFreq++};if old.Size==0{delete(groups,n.Freq)};n.Freq++;group(n.Freq).front(n)};out:=[]int{};for i,op:=range ops{answer:=0;n,ok:=items[keys[i]];if op=="get"{answer=-1;if ok{answer=n.Value;touch(n)}}else if capacity>0{if ok{n.Value=values[i];touch(n)}else{if len(items)==capacity{l:=groups[minFreq];victim:=l.Tail.Prev;l.remove(victim);delete(items,victim.Key);if l.Size==0{delete(groups,minFreq)}};n=&FNode{Key:keys[i],Value:values[i],Freq:1};items[n.Key]=n;group(1).front(n);minFreq=1}};out=append(out,answer)
 trace("按频次分组，组内从最近使用到最久未使用；最低频组末行是淘汰候选",frequencyState(groups,minFreq,op,keys[i],out))
 };return out}
''',helpers=LFU,visual='matrix',level='hard',limits=['capacity≥0，ops仅put/get，keys/values等长；缓存值非负。'])
add(703,'kth-largest-stream','数据流中的第 K 大元素','Kth Largest Element in a Stream','heap',[('k','int'),('initial','[]int'),('adds','[]int')],'[]int',[
 ((3,[4,5,8,2],[3,5,10,9,4]),[4,5,5,8,8],'只保留最大的三项'),((1,[],[5,2,8]),[5,5,8],'第一大'),((2,[1],[1,1]),[1,1],'重复也计数'),((2,[-3],[-2,-1]),[-3,-2],'负数'),((1,[9],[]),[],'不追加')],
 '先读initial，再依次加入adds，每次返回当前第k大，重复值分别计数。保证每次查询时至少k个元素。','只留最大的k张卡片，其中最小的一张就是第k名。','容量k的最小堆保存前k大，较小新值进入后会从堆顶淘汰。','堆包含目前最大的min(k,总数)个值，堆顶是其中最小值。',[('初始化堆','逐个插入初始数据，超k就弹顶。'),('追加新值','沿同一规则更新。'),('读取第k大','元素足够时堆顶直接给答案。')],['应使用最小堆维护最大的k个。','题目不是第k种不同数。'],('每次 O(log k)','O(k)','堆大小不超过k。'),'''
func solve(k int,initial []int,adds []int) []int {h:=&NumHeap{};push:=func(v int){heap.Push(h,v);if h.Len()>k{heap.Pop(h)}};for _,v:=range initial{push(v)};out:=[]int{};for _,v:=range adds{push(v);out=append(out,h.A[0])
 trace("只保留最大的k个值，堆顶是第k大",map[string]any{"array":h.A,"variables":map[string]any{"k":k,"answer":h.A[0]},"result":out})
 };return out}
''',helpers=HEAPS,level='easy',limits=['k≥1；len(initial)+1≥k或adds为空；每次查询有至少k个元素。'])
add(981,'time-based-key-value-store','基于时间的键值存储','Time Based Key-Value Store','design',[('ops','[]string'),('keys','[]string'),('values','[]string'),('timestamps','[]int')],'[]string',[
 ((['set','get','get','set','get','get'],['foo']*6,['bar','','','bar2','',''],[1,1,3,4,4,5]),['','bar','bar','','bar2','bar2'],'查询不晚于给定时间'),((['get'],['missing'],[''],[9]),[''],'缺失键'),((['set','get'],['x','x'],['a',''],[4,3]),['',''],'早于最早记录'),((['set','set','get','get'],['a','b','a','b'],['x','y','',''],[1,2,9,9]),['','','x','y'],'多键独立'),((['set','set','get'],['k','k','k'],['v1','v2',''],[2,7,5]),['','','v1'],'两版本间')],
 'set(key,value,t)写入时间版本并输出空串，get(key,t)返回该键时间≤t的最新值，无则空串。所有set时间严格递增，四数组等长。','查历史档案时，要找到查询日期之前最后一次改动，而不是离日期最近的一次。','每键版本按时间有序，二分找第一个大于查询时间的位置，再退一步。','二分结束前，lo左侧时间≤查询值，hi及其右侧时间>查询值。',[('追加版本','set保证时间增长，直接加入键对应列表。'),('上界查找','get寻找第一个timestamp>t的位置。'),('回退读取','位置0表示没有历史，否则取前一个版本。')],['取绝对时间距离最近会错误读到未来。','查询不能改动历史列表。'],('set均摊 O(1)，get O(log m)','O(版本数)','m为查询键的版本数量。'),'''
func solve(ops []string,keys []string,values []string,timestamps []int) []string {type version struct{t int;v string};data:=map[string][]version{};out:=[]string{};for i,op:=range ops{answer:="";if op=="set"{data[keys[i]]=append(data[keys[i]],version{timestamps[i],values[i]})}else{versions:=data[keys[i]];j:=sort.Search(len(versions),func(j int)bool{return versions[j].t>timestamps[i]});if j>0{answer=versions[j-1].v}};out=append(out,answer)
 trace("时间上界的前一项是最近历史版本",map[string]any{"array":out,"variables":map[string]any{"key":keys[i],"time":timestamps[i],"operation":op}})
 };return out}
''',limits=['四数组等长；ops仅set/get；所有set时间严格递增，时间非负；键非空。'])
add(1146,'snapshot-array','快照数组','Snapshot Array','design',[('length','int'),('ops','[]string'),('args','[][]int')],'[]int',[
 ((3,['set','snap','set','get'],[[0,5],[],[0,6],[0,0]]),[0,0,0,5],'旧快照不可被覆盖'),((1,['snap','get'],[[],[0,0]]),[0,0],'初始零'),((1,['set','set','snap','get'],[[0,2],[0,7],[],[0,0]]),[0,0,0,7],'同快照多次覆盖'),((2,['set','snap','set','snap','get','get'],[[1,4],[],[1,9],[],[1,0],[1,1]]),[0,0,0,1,4,9],'多个版本'),((2,['snap','snap','get'],[[],[],[1,1]]),[0,1,0],'无修改快照')],
 '创建length个0组成的数组。set(index,value)输出0；snap()输出从0递增的快照编号；get(index,snapID)读取已完成快照的值。args按操作提供参数。','每个位置保留自己的变更日志，拍照时只记一个版本号，不复制整张表。','每索引保存有序的(快照号,值)历史，同一未完成快照内覆盖最后一条。','每位置的日志记录各已改变版本，查询取不大于snapID的最后一条。',[('局部记录','set只修改该索引当前版本条目。'),('递增编号','snap返回当前编号再加1。'),('二分历史','get找第一个版本号更大的条目再退一位。')],['每次snap复制全数组不符合本解法复杂度。','同一版本多次set应保留最后值。'],('set/snap均摊 O(1)，get O(log m)','O(length+set次数)','m为被查询索引的变更记录数。'),'''
func solve(length int,ops []string,args [][]int) []int {type change struct{id,value int};history:=make([][]change,length);for i:=range history{history[i]=[]change{{0,0}}};snap:=0;out:=[]int{};for i,op:=range ops{a:=args[i];answer:=0;switch op{case "set":h:=history[a[0]];if h[len(h)-1].id==snap{h[len(h)-1].value=a[1]}else{h=append(h,change{snap,a[1]})};history[a[0]]=h;case "snap":answer=snap;snap++;case "get":h:=history[a[0]];j:=sort.Search(len(h),func(j int)bool{return h[j].id>a[1]});answer=h[j-1].value};out=append(out,answer)
 trace("快照只推进版本，修改按位置记录",map[string]any{"array":out,"variables":map[string]any{"nextSnapshot":snap,"operation":op}})
 };return out}
''',limits=['length≥1；索引合法；get只查询已经snap完成的编号；ops与args等长。'])
add(622,'design-circular-queue','设计循环队列','Design Circular Queue','design',[('capacity','int'),('ops','[]string'),('values','[]int')],'[]int',[
 ((3,['enQueue','enQueue','enQueue','enQueue','Rear','isFull','deQueue','enQueue','Rear'],[1,2,3,4,0,0,0,4,0]),[1,1,1,0,3,1,1,1,4],'绕回复用空位'),((1,['isEmpty','Front','Rear'],[0,0,0]),[1,-1,-1],'空队列'),((1,['enQueue','deQueue','deQueue'],[7,0,0]),[1,1,0],'重复出队'),((2,['enQueue','enQueue','Front','Rear'],[5,6,0,0]),[1,1,5,6],'首尾'),((2,['enQueue','deQueue','enQueue','Front'],[2,0,3,0]),[1,1,1,3],'首下标绕回')],
 '固定容量循环队列，enQueue成功1失败0，deQueue成功1失败0，Front/Rear返回值或空时-1，isEmpty/isFull返回1或0。values仅enQueue使用。','跑道上的座位用完一圈可以回到开头，已经离开的人留下的座位能再次使用。','head和size唯一确定已用区间，下一尾位置是(head+size)%capacity。','0≤size≤capacity，逻辑第i个元素位于(head+i)%capacity。',[('记录容量与头','用固定切片和size区分满与空。'),('尾部入队','未满时写head+size对应环形位置。'),('头部出队','非空时head前进一格并减少size。')],['仅用head==tail无法同时区分空与满。','尾元素下标是head+size-1而不是head+size。'],('每操作 O(1)','O(capacity)','固定数组反复复用，无移位复制。'),'''
func solve(capacity int,ops []string,values []int) []int {a:=make([]int,capacity);head,size:=0,0;out:=[]int{};for i,op:=range ops{answer:=0;switch op{case "enQueue":if size<capacity{a[(head+size)%capacity]=values[i];size++;answer=1};case "deQueue":if size>0{head=(head+1)%capacity;size--;answer=1};case "Front":answer=-1;if size>0{answer=a[head]};case "Rear":answer=-1;if size>0{answer=a[(head+size-1)%capacity]};case "isEmpty":if size==0{answer=1};case "isFull":if size==capacity{answer=1}};out=append(out,answer)
 trace("头位置与有效数量共同定义循环区间",map[string]any{"array":a,"pointers":map[string]int{"head":head},"variables":map[string]any{"size":size,"capacity":capacity},"result":out})
 };return out}
''',limits=['capacity≥1；ops与values等长，操作名称大小写与题面一致。'])
