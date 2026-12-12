from common import add
add(23,'merge-k-sorted-lists','合并 K 个有序链表','Merge k Sorted Lists','linked-list',[('lists','[][]int')],'[]int',[
(([[1,4,7],[2,5],[3,6]],),[1,2,3,4,5,6,7],'三条链交错'),(([],),[],'无链表'),(([[],[]],),[],'空链表'),(([[2,2],[2]],),[2,2,2],'重复值'),(([[-3,0],[1]],),[-3,0,1],'负数')],
'输入每条升序链表的数值序列，按分治两两合并，返回合并后的升序数值序列。本地接口使用二维数组编码各链表。','把多条排好队的通道合成一条队伍，每次只合并两队。','每条记录每轮只移动一次；合并轮数由链表条数的对数决定。','一轮结束后，每个仍保留的序列均有序且包含对应分组的全部元素。',[('配对','相邻两条有序序列组成一组。'),('合并','两个头部比较，较小者先进入新序列。'),('缩小问题','用合并结果继续配对，直到只剩一条。')],['把所有数反复插入结果中间可能退化。','空链表也是合法输入。'],('O(N log k)','O(N)','N是总节点数；每层合并遍历N个值，使用新切片保存合并结果。'),'''
func solve(lists [][]int) []int {
 if len(lists)==0{return []int{}}
 work:=append([][]int(nil),lists...)
 for len(work)>1 {next:=[][]int{};for i:=0;i<len(work);i+=2 {if i+1==len(work){next=append(next,work[i]);continue};a,b:=work[i],work[i+1];out:=[]int{};x,y:=0,0;for x<len(a)&&y<len(b){if a[x]<=b[y]{out=append(out,a[x]);x++}else{out=append(out,b[y]);y++}};out=append(out,a[x:]...);out=append(out,b[y:]...);next=append(next,out)
 trace("两个有序分组已经合并",map[string]any{"array":out,"variables":map[string]any{"remainingGroups":len(work)}})
 };work=next};return work[0]
}''',level='hard',visual='array')
add(25,'reverse-nodes-in-k-group','K 个一组翻转链表','Reverse Nodes in k-Group','linked-list',[('head','*ListNode'),('k','int')],'*ListNode',[
(([1,2,3,4,5],2),[2,1,4,3,5],'尾部不足一组'),(([],3),[],'空链'),(([1],1),[1],'一组一个'),(([1,2],3),[1,2],'不足首组'),(([1,2,3,4,5,6],3),[3,2,1,6,5,4],'完整两组')],
'每连续 k 个节点翻转连接；最后不足 k 个的部分原样保留。k为正整数，不能仅交换值。','每三节车厢一起调转，最后剩两节时原封不动。','先确定这一组足够长，再以组后继为终点反转，避免回滚。','已经完成的前缀连接正确，待处理后缀仍保持原顺序。',[('探测组尾','从组前节点向后走k步，不足则结束。'),('局部反转','把组后继记为终点，逐节点改Next。'),('拼回整链','前驱接新组头，旧组头成为下一组的前驱。')],['没有预先检查长度就反转，会错误处理短尾。','重接后仍要保留旧组头作为新组尾。'],('O(n)','O(1)','每组只探测和翻转常数次；算法本身O(1)辅助空间。动画额外保存O(n)节点身份用于稳定展示，不计入算法辅助空间。'),'''
func solve(head *ListNode,k int) *ListNode {ids:=chainIDs(head);_ = ids
 trace("先固定节点身份，后续只改Next",chainState(ids,map[string]*ListNode{"head":head}))
 dummy:=&ListNode{Next:head};pre:=dummy
 for {end:=pre;for i:=0;i<k&&end!=nil;i++{end=end.Next};if end==nil{break};after:=end.Next;start:=pre.Next;prev,cur:=after,start;for cur!=after{next:=cur.Next;cur.Next=prev;prev=cur;cur=next};pre.Next=end;pre=start
 trace("完整一组已经调转并接回",chainState(ids,map[string]*ListNode{"head":dummy.Next,"groupTail":start}))
 };return dummy.Next}
''',level='hard',limits=['1 ≤ k ≤ 1000；链表无环。'])
add(61,'rotate-list','旋转链表','Rotate List','linked-list',[('head','*ListNode'),('k','int')],'*ListNode',[
(([1,2,3,4,5],2),[4,5,1,2,3],'右移两格'),(([],4),[],'空链'),(([8],20),[8],'单节点'),(([1,2,3],3),[1,2,3],'完整一圈'),(([1,2,3],4),[3,1,2],'超过长度')],
'把链表向右旋转k个位置，k非负。返回新的头节点。','把一串珠子暂时连成环，再换一个开口位置。','向右转k步，相当于在第n-k个节点后断开；完整圈不改变顺序。','成环后只需找到唯一的新尾并切断一次连接。',[('计数','遍历得到长度n和旧尾。'),('消去整圈','k对n取余；余数为0直接返回。'),('开环','新尾在n-k-1次Next后，记录新头再断开。')],['忘记断开临时环会产生无限遍历。','空链不能先对长度取模。'],('O(n)','O(1)','计数和寻找切点各一遍。'),'''
func solve(head *ListNode,k int) *ListNode {if head==nil{return nil};n:=1;tail:=head;for tail.Next!=nil{tail=tail.Next;n++};k%=n
 trace("完整圈不改变顺序，只保留余数",map[string]any{"array":listView(head),"variables":map[string]any{"length":n,"shift":k}})
 if k==0{return head};tail.Next=head;newTail:=head;for i:=0;i<n-k-1;i++{newTail=newTail.Next};newHead:=newTail.Next;newTail.Next=nil
 trace("在新尾处断开环",map[string]any{"array":listView(newHead)})
 return newHead}
''')
add(82,'remove-duplicates-sorted-list-ii','删除排序链表中的重复元素 II','Remove Duplicates from Sorted List II','linked-list',[('head','*ListNode')],'*ListNode',[
(([1,2,2,3,4,4,5],),[1,3,5],'删除完整重复段'),(([],),[],'空链'),(([1,1],),[],'全部重复'),(([1,2,3],),[1,2,3],'全部唯一'),(([1,1,2,3,3],),[2],'首尾重复')],
'升序链表中只保留出现恰好一次的值；重复值的所有节点都删除。','点名册里重名的整组都划掉，而不是只留一个代表。','用前驱站在已确认唯一的节点上，扫描后续相等值的整段。','pre之前全是唯一值，pre.Next是第一段尚未分类的数据。',[('比较相邻','当前节点与后继相等，说明它属于重复段。'),('跳过整段','保存重复值并一直走到不同值。'),('接回或推进','重复段用pre.Next跳过；唯一节点则让pre前进。')],['只删除后继会保留一个本应删除的重复值。','首段也可能重复，需要哨兵。'],('O(n)','O(1)','每个节点只检查一次。'),'''
func solve(head *ListNode) *ListNode {dummy:=&ListNode{Next:head};pre:=dummy;for head!=nil {if head.Next!=nil&&head.Val==head.Next.Val{v:=head.Val;for head!=nil&&head.Val==v{head=head.Next};pre.Next=head}else{pre=head;head=head.Next}
 trace("当前值的一整段已分类",map[string]any{"array":listView(dummy.Next)})
 };return dummy.Next}
''')
add(86,'partition-list','分隔链表','Partition List','linked-list',[('head','*ListNode'),('x','int')],'*ListNode',[
(([1,4,3,2,5,2],3),[1,2,2,4,3,5],'稳定分两组'),(([],2),[],'空链'),(([3,4],2),[3,4],'全在大组'),(([1,2],4),[1,2],'全在小组'),(([2,1,2],2),[1,2,2],'等于分界')],
'小于x的节点排在前面，其余排在后面，两组内部保持原始相对顺序。','两个检票口分别接收小号和大号，最后把两队首尾接起来。','两个尾指针保证只追加不插队，从而稳定。','两条临时链分别包含所有已扫描的小值节点和其余节点，顺序不变。',[('准备双链','各用哨兵和尾指针。'),('逐个追加','保存next后断开旧Next，按值追加。'),('接合','小链尾接大链头，返回小链哨兵后继。')],['直接头插会逆转组内顺序。','不切断旧Next可能留下错误环。'],('O(n)','O(1)','节点原地重新连接，只增加两个哨兵。'),'''
func solve(head *ListNode,x int) *ListNode {a,b:=&ListNode{},&ListNode{};at,bt:=a,b;for head!=nil{next:=head.Next;head.Next=nil;if head.Val<x{at.Next=head;at=head}else{bt.Next=head;bt=head};head=next
 trace("按分界追加到两条稳定队列",map[string]any{"array":listView(a.Next),"auxiliary":listView(b.Next),"variables":map[string]any{"pivot":x}})
 };at.Next=b.Next;return a.Next}
''')
add(92,'reverse-linked-list-ii','反转链表 II','Reverse Linked List II','linked-list',[('head','*ListNode'),('left','int'),('right','int')],'*ListNode',[
(([1,2,3,4,5],2,4),[1,4,3,2,5],'中间区间'),(([5],1,1),[5],'无需反转'),(([1,2,3],1,3),[3,2,1],'全链'),(([1,2,3],1,2),[2,1,3],'包含头'),(([1,2,3],2,3),[1,3,2],'包含尾')],
'将第left到第right个节点的连接顺序反转，位置从1开始；位置有效且链表非空。','只调换书架中间一段，段外的两端仍接在原处。','固定区间前驱，不断把区间内下一个节点摘到最前面。','cur始终是已反转段的尾，它后面是尚未移动的节点。',[('找前驱','移动left-1次定位哨兵或区间前节点。'),('摘取后继','把cur.Next从原位置取出。'),('头插区间','将摘出的节点插到pre后，共做right-left次。')],['left从1计数，不是数组下标。','先丢失摘出节点的Next会断链。'],('O(n)','O(1)','前驱定位加区间头插，最多线性次数。'),'''
func solve(head *ListNode,left int,right int) *ListNode {d:=&ListNode{Next:head};pre:=d;for i:=1;i<left;i++{pre=pre.Next};cur:=pre.Next
 trace("固定区间前驱和原区间头",map[string]any{"array":listView(d.Next),"variables":map[string]any{"left":left,"right":right}})
 for i:=0;i<right-left;i++{node:=cur.Next;cur.Next=node.Next;node.Next=pre.Next;pre.Next=node
 trace("把后继摘到区间最前面",map[string]any{"array":listView(d.Next)})
 };return d.Next}
''')
CYCLE='''
func cycleBuild(values []int,pos int)(*ListNode,map[*ListNode]int){nodes:=[]*ListNode{};ids:=map[*ListNode]int{};for i,v:=range values{node:=&ListNode{Val:v};ids[node]=i;nodes=append(nodes,node);if i>0{nodes[i-1].Next=node}};if len(nodes)==0{return nil,ids};if pos>=0&&pos<len(nodes){nodes[len(nodes)-1].Next=nodes[pos]};return nodes[0],ids}
'''
for num,slug,title,ret in [(141,'linked-list-cycle','环形链表','bool'),(142,'linked-list-cycle-ii','环形链表 II','int')]:
 body='''func solve(values []int,pos int) RET {head,ids:=cycleBuild(values,pos);slow,fast:=head,head
 trace("保留尾部回边，双指针从头出发",chainState(ids,map[string]*ListNode{"slow":slow,"fast":fast}))
 for fast!=nil&&fast.Next!=nil{slow=slow.Next;fast=fast.Next.Next
 trace("慢指针走一步，快指针走两步",chainState(ids,map[string]*ListNode{"slow":slow,"fast":fast}))
 if slow==fast{FOUND}}
 return MISSING
 }'''.replace('RET',ret).replace('MISSING','false' if num==141 else '-1')
 found='return true' if num==141 else '''entry:=head;for entry!=slow{entry=entry.Next;slow=slow.Next
 trace("头指针与相遇指针同步前进",chainState(ids,map[string]*ListNode{"entry":entry,"meeting":slow}))
 };return ids[entry]'''
 body=body.replace('FOUND',found).replace('head,ids:=','head,ids:=')
 # ids is also used outside trace so clean teaching code compiles.
 body=body.replace('slow,fast:=head,head','_ = ids;slow,fast:=head,head')
 add(num,slug,title,'Linked List Cycle'+(' II' if num==142 else ''),'linked-list',[('values','[]int'),('pos','int')],ret,[
 (([3,2,0,-4],1),True if num==141 else 1,'中部入环'),(([], -1),False if num==141 else -1,'空链'),(([1],0),True if num==141 else 0,'自环'),(([1,2],-1),False if num==141 else -1,'无环'),(([1,2,3],0),True if num==141 else 0,'头部入环')],
 'values编码节点值，pos是尾节点Next指向的下标，-1表示无环。'+('返回是否存在环。' if num==141 else '返回环入口的下标，无环返回-1。')+'内部构造真实链表；pos仅用于构造，查找阶段不读取它。',
 '两人在环形跑道上分别以一步和两步的速度前进，快者终会追上慢者。',
 '快慢指针在环中每轮缩短一格相对距离。'+('离开链表就说明不存在环。' if num==141 else '相遇后，从头与相遇点各走一步，会在入口相遇。'),
 '快指针每轮走两条Next，慢指针走一条Next，比较的是节点身份而非节点值。',
 [('构造连接','用pos建立尾部连接，随后仅沿Next探索。'),('寻找相遇','快指针及其Next非空时继续，节点相同才算相遇。'),('得出结论','无环走到nil；有环按相遇条件返回。' if num==141 else '相遇后重置一根指针到头，同速找入口。')],
 ['相同节点值不代表相同节点。','没有检查fast.Next便连走两步会空指针。'],('O(n)','O(1) 算法辅助空间','快慢指针只占常数空间；本地输入适配额外建立节点和下标表O(n)。'),body,level='easy' if num==141 else 'medium',helpers=CYCLE,limits=['values长度0至1000；pos为-1或有效节点下标。'])
add(138,'copy-list-random-pointer','复制带随机指针的链表','Copy List with Random Pointer','linked-list',[('values','[]int'),('random','[]int')],'[][]int',[
 (([7,3,9],[-1,0,1]),[[7,-1],[3,0],[9,1]],'交叉随机引用'),(([],[]),[],'空链'),(([2],[0]),[[2,0]],'自引用'),(([1,1],[1,0]),[[1,1],[1,0]],'同值不同节点'),(([4,5],[-1,-1]),[[4,-1],[5,-1]],'全无随机指针')],
 'values为节点值，random[i]为第i个节点随机引用的下标，-1表示空。创建全新节点并复制Next和Random，返回复制链表的[value,randomIndex]序列。本地序列化输出验证结构；对象不共享由参考解法的分配过程说明。','复印一份带交叉注释的文件，注释必须指向新副本里的页码。','先创建全部副本建立旧到新的映射，再补连接，前后引用都已可找到。','每个原节点恰好对应一个独立新节点，所有新连接只指向副本节点。',[('创建原结构','将数值及下标编码转成节点引用。'),('分配副本','先只复制值，保存旧节点到新节点的映射。'),('复制连接','通过映射重建Next和Random，再序列化新链。')],['Random指回原链表会造成浅拷贝。','以节点值作映射键会合并相同值的不同节点。'],('O(n)','O(n)','两次线性扫描，用映射保存n个节点对应关系。'),'''
func solve(values []int,random []int) [][]int {nodes:=make([]*RNode,len(values));for i,v:=range values{nodes[i]=&RNode{Val:v}};for i,node:=range nodes{if i+1<len(nodes){node.Next=nodes[i+1]};if random[i]>=0{node.Random=nodes[random[i]]}}
 copies:=map[*RNode]*RNode{}
 trace("旧节点的Next和Random都指向原链，先建立完整原结构",randomCopyState(nodes,copies,nil))
 for _,node:=range nodes{copies[node]=&RNode{Val:node.Val}
 trace("分配一个新节点；映射边表示旧节点与副本的对应关系",randomCopyState(nodes,copies,node))
 };for _,node:=range nodes{copies[node].Next=copies[node.Next];copies[node].Random=copies[node.Random]
 trace("通过旧到新映射接回Next与Random，新连接只进入副本",randomCopyState(nodes,copies,node))
 };ids:=map[*RNode]int{};for i,node:=range nodes{ids[copies[node]]=i};out:=[][]int{};for _,node:=range nodes{c:=copies[node];r:=-1;if c.Random!=nil{r=ids[c.Random]};out=append(out,[]int{c.Val,r})};return out}
''',helpers='''
type RNode struct {Val int;Next,Random *RNode}
func randomCopyState(original []*RNode,copies map[*RNode]*RNode,current *RNode) map[string]any {
 nodes:=[]map[string]any{};edges:=[]map[string]any{};ids:=map[*RNode]string{}
 for i,n:=range original{ids[n]="old:"+strconv.Itoa(i);if c:=copies[n];c!=nil{ids[c]="new:"+strconv.Itoa(i)}}
 for pass:=0;pass<2;pass++{for i,old:=range original{n:=old;prefix:="旧";if pass==1{n=copies[old];prefix="新"};if n==nil{continue};status:="";if old==current{status="active"};nodes=append(nodes,map[string]any{"id":ids[n],"label":prefix+strconv.Itoa(i)+":"+strconv.Itoa(n.Val),"status":status});if n.Next!=nil{edges=append(edges,map[string]any{"from":ids[n],"to":ids[n.Next],"label":"Next","active":old==current})};if n.Random!=nil{edges=append(edges,map[string]any{"from":ids[n],"to":ids[n.Random],"label":"Random","active":old==current})};if pass==0&&copies[old]!=nil{edges=append(edges,map[string]any{"from":ids[old],"to":ids[copies[old]],"label":"映射"})}}}
 return map[string]any{"nodes":nodes,"edges":edges,"variables":map[string]any{"originalNodes":len(original),"copiedNodes":len(copies),"legend":"旧/新编号标识身份；Next为后继，Random为随机引用，映射仅表示副本关系"}}
}
''',visual='graph',limits=['values与random等长；每个random值为-1或合法下标。'])
add(143,'reorder-list','重排链表','Reorder List','linked-list',[('head','*ListNode')],'*ListNode',[
 (([1,2,3,4,5],),[1,5,2,4,3],'奇数长度'),(([],),[],'空链'),(([1],),[1],'单节点'),(([1,2],),[1,2],'两个节点'),(([1,2,3,4],),[1,4,2,3],'偶数长度')],
 '把链表改为首节点、末节点、第二节点、倒数第二节点交替连接。只能改连接，返回原头。','把一摞卡片的前半和倒序后半像拉链一样交错扣上。','中点把链分两半，反转后半后，交替合并即可实现首尾顺序。','前半与反转后半中的剩余节点都是待拼接部分，已经拼好的前缀顺序正确。',[('分半','快慢指针找前半尾，切断连接。'),('逆转后半','普通链表反转使最末节点来到后半头部。'),('交替插入','每次保存两边后继，把后半当前节点插入前半两个节点之间。')],['分半后不切断会在合并时成环。','奇数长度时中间节点属于前半。'],('O(n)','O(1)','找中点、反转与合并都是线性，节点原地重连；算法O(1)辅助空间，动画另存O(n)节点身份用于稳定展示。'),'''
func solve(head *ListNode) *ListNode {if head==nil||head.Next==nil{return head};ids:=chainIDs(head);_ = ids;slow,fast:=head,head;for fast.Next!=nil&&fast.Next.Next!=nil{slow=slow.Next;fast=fast.Next.Next};second:=slow.Next;slow.Next=nil;var prev *ListNode;for second!=nil{next:=second.Next;second.Next=prev;prev=second;second=next}
 trace("后半段已逆转，准备拉链合并",chainState(ids,map[string]*ListNode{"first":head,"second":prev}))
 first:=head;for prev!=nil{a,b:=first.Next,prev.Next;first.Next=prev;prev.Next=a;first=a;prev=b
 trace("交替接入一个尾部节点",chainState(ids,map[string]*ListNode{"first":first,"second":prev}))
 };return head}
''')
add(148,'sort-list','排序链表','Sort List','linked-list',[('head','*ListNode')],'*ListNode',[
 (([4,2,1,3],),[1,2,3,4],'无序四节点'),(([],),[],'空链'),(([1],),[1],'单节点'),(([3,3,1],),[1,3,3],'重复'),(([-1,5,0],),[-1,0,5],'负数')],
 '将链表按值升序排序。本课程采用递归归并，复用节点，递归栈为O(log n)。','把长队分成两小队，各自排好再从队首合并。','链表分割与合并只需改Next，无需数组随机访问。','merge接入的节点总是两条剩余有序链表头部的较小者。',[('拆分','快慢指针找中点并断开。'),('递归','两半分别排序，单节点自然有序。'),('合并','哨兵后追加较小头，最后接剩余链。')],['不切断中点，递归规模不会缩小。','本递归实现不是严格O(1)额外空间。'],('O(n log n)','O(log n)','每层合并总长度n，递归深度对数；数据节点复用。'),'''
func solve(head *ListNode) *ListNode {if head==nil||head.Next==nil{return head};slow,fast:=head,head.Next;for fast!=nil&&fast.Next!=nil{slow=slow.Next;fast=fast.Next.Next};right:=slow.Next;slow.Next=nil;a,b:=solve(head),solve(right);d:=&ListNode{};tail:=d;for a!=nil&&b!=nil{if a.Val<=b.Val{tail.Next=a;a=a.Next}else{tail.Next=b;b=b.Next};tail=tail.Next};if a!=nil{tail.Next=a}else{tail.Next=b}
 trace("两半归并成有序链",map[string]any{"array":listView(d.Next)})
 return d.Next}
''')
add(160,'intersection-of-two-linked-lists','相交链表','Intersection of Two Linked Lists','linked-list',[('prefixA','[]int'),('prefixB','[]int'),('shared','[]int')],'int',[
 (([4,1],[5,6,1],[8,4,5]),8,'不同前缀共享尾'),(([],[],[]),-1,'均空'),(([1],[1],[]),-1,'值相同未相交'),(([],[2],[3]),3,'一链从交点开始'),(([1,2],[],[7]),7,'另一链从交点开始')],
 '用prefixA、prefixB分别构造独立前缀，再让它们连接同一个shared尾链。返回相交节点的值；shared为空返回-1。节点值非负。查找过程仅用头指针，不读取shared。','两位行者走完自己的道路后换到对方道路，总里程相同后会在共有路段同步。','各走一遍A再B或B再A，就抵消了前缀长度差。','两个指针分别遍历A+B和B+A，总步数一致，最终相遇于交点或nil。',[('建立共享尾','两个前缀必须指向同一批尾节点。'),('双指针走路','走到nil后切换到另一链的头。'),('比较身份','指针相同则结束；值相同不够。')],['比较节点值会把两个独立同值节点误判为相交。','切换头时不能只重置到自己的头。'],('O(m+n)','O(1) 算法辅助空间','本地构造链表需要O(m+n)空间；查找本身只用两个指针。'),'''
func solve(prefixA []int,prefixB []int,shared []int) int {makeList:=func(values []int,tail *ListNode)*ListNode{for i:=len(values)-1;i>=0;i--{tail=&ListNode{Val:values[i],Next:tail}};return tail};tail:=makeList(shared,nil);a,b:=makeList(prefixA,tail),makeList(prefixB,tail);x,y:=a,b;steps:=0;for x!=y{if x==nil{x=b}else{x=x.Next};if y==nil{y=a}else{y=y.Next};steps++
 trace("走到链尾后切换另一条链",map[string]any{"array":prefixA,"auxiliary":prefixB,"variables":map[string]any{"steps":steps,"sameNode":x==y}})
 };if x==nil{return -1};return x.Val}
''',level='easy',limits=['三个数组的值均非负；各长度不超过1000。'])
