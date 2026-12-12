from common import add
add(173,'binary-search-tree-iterator','二叉搜索树迭代器','Binary Search Tree Iterator','design',[('root','*TreeNode'),('ops','[]string')],'[]int',[
 (([7,3,15,None,None,9,20],['next','next','hasNext','next','next','next','hasNext']),[3,7,1,9,15,20,0],'按需中序'),(([],['hasNext','next']),[0,-1],'空迭代器'),(([1],['next','hasNext']),[1,0],'单节点'),(([3,2,None,1],['next','next','next']),[1,2,3],'左链'),(([1,None,2],['hasNext','next','hasNext']),[1,1,1],'查询不消费')],
 '按ops调用next或hasNext，next返回下一个中序值（耗尽时-1），hasNext返回1或0。根为无重复BST。','像读一本书，只把通往下一页的书签路径放在手边，不提前抄下整本书。','栈保存未访问祖先；先压左链，弹出节点后再压其右子树的左链。','栈顶始终是所有尚未返回节点中最小的一个。',[('初始化左链','从根持续向左压栈。'),('弹出最小','next弹栈顶作为答案。'),('接续右支','若该节点有右孩子，压入右孩子开始的整条左链。')],['next不能每次重新遍历整棵树。','hasNext不应改变栈。'],('next均摊 O(1)，hasNext O(1)','O(h)','每节点入栈出栈各一次，只保留高度h的路径；单次next最坏O(h)。'),'''
func solve(root *TreeNode,ops []string) []int {stack:=[]*TreeNode{};pushLeft:=func(n *TreeNode){for n!=nil{stack=append(stack,n);n=n.Left}};pushLeft(root);out:=[]int{};for _,op:=range ops{v:=0;if op=="hasNext"{if len(stack)>0{v=1}}else{v=-1;if len(stack)>0{n:=stack[len(stack)-1];stack=stack[:len(stack)-1];v=n.Val;pushLeft(n.Right)}};out=append(out,v)
 trace("栈顶保留下一个中序值",map[string]any{"array":treeView(root),"stack":nodeStack(stack),"result":out})
 };return out}
''',visual='tree',helpers='func nodeStack(s []*TreeNode) []int {v:=[]int{};for _,n:=range s{v=append(v,n.Val)};return v}\n',limits=['root为严格BST；ops仅next/hasNext。空next在本地合同下返回-1。'])
add(222,'count-complete-tree-nodes','完全二叉树的节点个数','Count Complete Tree Nodes','tree',[('root','*TreeNode')],'int',[
 (([1,2,3,4,5,6],),6,'最后一层未满'),(([],),0,'空树'),(([1],),1,'单节点'),(([1,2,3],),3,'满树'),(([1,2,3,4],),4,'最后层左填')],
 '输入完全二叉树：除最底层外均满，最底层节点从左到右连续。返回节点个数。','清点一座完整楼层的座位时可以直接套公式，只对没坐满的分区继续拆分。','最左与最右高度相同的完全树必为满树，可用2^h-1直接计数。','递归只进入仍未确认满的分区，满子树用节点公式结算。',[('量两侧高度','沿Left与Right分别向下计数。'),('满树捷径','高度相同返回2^h-1。'),('分拆未满','否则计数左右子树再加根。')],['本结论依赖完全树，不能用于任意树。','公式高度按节点层数计。'],('O(log² n)','O(log n)','每层量高度，并仅沿不满区域继续递归。'),'''
func solve(root *TreeNode) int {if root==nil{return 0};l,r:=0,0;for n:=root;n!=nil;n=n.Left{l++};for n:=root;n!=nil;n=n.Right{r++}
 trace("比较最左与最右高度判断是否满树",map[string]any{"array":treeView(root),"variables":map[string]any{"leftHeight":l,"rightHeight":r}})
 if l==r{return (1<<l)-1};return 1+solve(root.Left)+solve(root.Right)}
''',level='easy',limits=['保证输入为完全二叉树，节点数≤10000。'])
for number,slug,title,en in [(235,'lowest-common-ancestor-bst','二叉搜索树的最近公共祖先','Lowest Common Ancestor of a Binary Search Tree'),(236,'lowest-common-ancestor-binary-tree','二叉树的最近公共祖先','Lowest Common Ancestor of a Binary Tree')]:
 tests=[(([6,2,8,0,4,7,9,None,None,3,5],2,8),6,'根处分岔'),(([6,2,8,0,4,7,9,None,None,3,5],2,4),2,'祖先是目标'),(([2,1,3],1,3),2,'两侧孩子'),(([1],1,1),1,'同一节点'),(([3,2,None,1],1,2),2,'单链祖先')]
 body='''func solve(root *TreeNode,p int,q int) int {for root!=nil{
 trace("用BST大小关系选择共同方向",map[string]any{"array":treeView(root),"variables":map[string]any{"node":root.Val,"p":p,"q":q}})
 if p<root.Val&&q<root.Val{root=root.Left}else if p>root.Val&&q>root.Val{root=root.Right}else{return root.Val}};return -1}''' if number==235 else '''func solve(root *TreeNode,p int,q int) int {var dfs func(*TreeNode)*TreeNode;dfs=func(n *TreeNode)*TreeNode{if n==nil||n.Val==p||n.Val==q{return n};a,b:=dfs(n.Left),dfs(n.Right)
 trace("汇总左右是否找到了目标",map[string]any{"array":treeView(root),"variables":map[string]any{"node":n.Val,"leftFound":a!=nil,"rightFound":b!=nil}})
 if a!=nil&&b!=nil{return n};if a!=nil{return a};return b};n:=dfs(root);if n==nil{return -1};return n.Val}'''
 add(number,slug,title,en,'tree',[('root','*TreeNode'),('p','int'),('q','int')],'int',tests,
 '节点值互异，p和q按值标识且都存在，返回最近公共祖先的值。'+('输入为BST。' if number==235 else '输入不要求是BST。'),
 '两个人从家谱向上追溯，第一次汇合的那一代就是最近共同祖先。',
 '利用大小关系，两目标在同侧则继续深入，分居两侧或碰到目标就是答案。' if number==235 else '子树向上报告找到的目标；左右都报告找到时，当前节点就是汇合点。',
 '搜索始终停留在同时包含两个目标的最小候选子树内。' if number==235 else 'dfs返回本子树找到的目标或已确认的最近公共祖先。',
 [('定位目标','用互异节点值表示p与q。'),('缩小范围','同在左侧或右侧就移动根。' if number==235 else '后序收集左右子树的返回值。'),('识别汇合','不能继续同向则当前节点即答案。' if number==235 else '左右都非空返回当前，否则上传非空一侧。')],
 ['节点自己也可以是祖先。','任意二叉树不能利用BST大小关系。'],('O(h)' if number==235 else 'O(n)','O(1)' if number==235 else 'O(h)','BST单路径迭代。' if number==235 else '最坏遍历整树，递归栈高度h。'),body,level='medium',limits=['节点值互异；p、q都存在，允许p=q。'+('根为严格BST。' if number==235 else '')])
add(297,'serialize-deserialize-binary-tree','二叉树的序列化与反序列化','Serialize and Deserialize Binary Tree','tree',[('root','*TreeNode'),('data','string')],'[]string',[
 (([1,2,3,None,None,4,5],'8,#,9,#,#'),['1,2,#,#,3,4,#,#,5,#,#','8,#,9,#,#'],'两个方向独立输入'),(([],'#'),['#','#'],'空树'),(([7],'7,#,#'),['7,#,#','7,#,#'],'单节点'),(([-2,None,3],'-2,#,3,#,#'),['-2,#,3,#,#','-2,#,3,#,#'],'负值和右链'),(([1,2],'4,2,#,#,#'),['1,2,#,#,#','4,2,#,#,#'],'不同原树与编码')],
 '编码采用先序遍历、英文逗号分隔，空节点记#。本地接口接收root与独立data，返回[encode(root),encode(decode(data))]。data必须是这种规范有效编码；参考代码包含两个独立操作。','把树装进快递箱时，空座位也要放占位牌，否则拆箱无法知道孩子在左还是右。','先序每个节点后紧跟两棵子树，#明确终止空分支，读指针可以唯一还原结构。','decode读取一棵子树所需的完整前缀，结束时游标恰好指向下一棵子树。',[('写出结构','当前值后依次写左、右，nil写#。'),('按令牌读取','#返回nil，否则建节点。'),('递归还原','按同样顺序读左、右子树。')],['不写空标记会把不同结构编码成相同序列。','负数与多位数要用分隔符，不能逐字符读数字。'],('O(n+m)','O(n+m)','n为原树规模，m为data解码树规模；编码与还原均线性。'),'''
func solve(root *TreeNode,data string) []string {first:=serializePreorder(root);tokens:=strings.Split(data,",");i:=0;var rebuilt *TreeNode
 trace("先序编码已写出，接着从独立data还原另一棵树",map[string]any{"array":treeView(root),"variables":map[string]any{"encoded":first,"data":data}})
 var decode func(**TreeNode);decode=func(slot **TreeNode){token:=tokens[i];i++;if token=="#"{*slot=nil
 trace("#表示当前孩子为空，不创建值为#的节点",map[string]any{"array":treeView(rebuilt),"queue":tokens[i:],"variables":map[string]any{"cursor":i,"consumed":token}})
 return};v,_:=strconv.Atoi(token);*slot=&TreeNode{Val:v}
 trace("把新节点接到当前空位，再递归处理左右孩子",map[string]any{"array":treeView(rebuilt),"queue":tokens[i:],"variables":map[string]any{"cursor":i,"consumed":token}})
 decode(&(*slot).Left);decode(&(*slot).Right)};decode(&rebuilt);return []string{first,serializePreorder(rebuilt)}}
''',level='hard',helpers='''
func serializePreorder(root *TreeNode) string {out:=[]string{};var visit func(*TreeNode);visit=func(n *TreeNode){if n==nil{out=append(out,"#");return};out=append(out,strconv.Itoa(n.Val));visit(n.Left);visit(n.Right)};visit(root);return strings.Join(out,",")}
''',limits=['data为规范前序编码，空节点#，整数之间用英文逗号；没有空白。'])
add(700,'search-in-bst','二叉搜索树中的搜索','Search in a Binary Search Tree','tree',[('root','*TreeNode'),('val','int')],'*TreeNode',[
 (([4,2,7,1,3],2),[2,1,3],'返回整棵命中子树'),(([],1),[],'空'),(([2,1,3],4),[],'不存在'),(([2,1,3],2),[2,1,3],'根命中'),(([2,1,3],3),[3],'叶命中')],
 '在严格BST中找到值为val的节点，返回以它为根的子树；不存在返回空树。','根据书架编号范围，每次只进入可能包含目标的那一侧。','BST将一次大小比较转成整棵子树的排除依据。','若目标存在，它必在当前root指向的子树内。',[('比较当前值','相等时返回当前节点。'),('只走一边','目标小走左，大走右。'),('遇空结束','走到nil说明目标不存在。')],['返回节点值会丢失题目要求的子树。','这不是任意二叉树的搜索规则。'],('O(h)','O(1)','迭代只沿一条路径。'),'''
func solve(root *TreeNode,val int) *TreeNode {for root!=nil{
 trace("根据大小排除另一侧子树",map[string]any{"array":treeView(root),"variables":map[string]any{"target":val,"current":root.Val}})
 if root.Val==val{return root};if val<root.Val{root=root.Left}else{root=root.Right}};return nil}
''',level='easy',limits=['root为无重复值BST，可为空。'])
add(701,'insert-into-bst','二叉搜索树中的插入操作','Insert into a Binary Search Tree','tree',[('root','*TreeNode'),('val','int')],'*TreeNode',[
 (([4,2,7,1,3],5),[4,2,7,1,3,5],'插到右子树左叶'),(([],2),[2],'空树'),(([2],1),[2,1],'左叶'),(([2],3),[2,None,3],'右叶'),(([3,1,5],4),[3,1,5,None,None,4],'更深')],
 '将原树中不存在的值val插入严格BST，本地约定保持原节点结构，仅在搜索路径的空孩子位置创建新叶节点。','顺着编号规则找到唯一空座位，把新成员安在那里。','查找不存在的值时停下的空位置，正好满足所有祖先范围约束。','递归返回的子树包含原有节点与新值，并保持原有结构和BST性质。',[('寻找空位','目标小递归左，大递归右。'),('创建叶子','空节点返回一个新节点。'),('接回子树','把递归结果重新赋给原孩子指针。')],['递归返回后忘记赋给孩子，插入会丢失。','题面约定不允许重复值。'],('O(h)','O(h)','递归沿单一路径，最坏退化成链。'),'''
func solve(root *TreeNode,val int) *TreeNode {if root==nil{return &TreeNode{Val:val}}
 trace("沿大小关系寻找空孩子",map[string]any{"array":treeView(root),"variables":map[string]any{"insert":val,"current":root.Val}})
 if val<root.Val{root.Left=solve(root.Left,val)}else{root.Right=solve(root.Right,val)};return root}
''',limits=['严格BST；val不在原树中；按空叶插入，不旋转原结构。'])
add(450,'delete-node-bst','删除二叉搜索树中的节点','Delete Node in a BST','tree',[('root','*TreeNode'),('key','int')],'*TreeNode',[
 (([5,3,6,2,4,None,7],3),[5,4,6,2,None,None,7],'双孩子删除'),(([],1),[],'空树'),(([2,1,3],8),[2,1,3],'键不存在'),(([1],1),[],'删除唯一根'),(([2,1],2),[1],'一个孩子')],
 '删除BST中等于key的节点并返回根，key不存在时保留原树。允许使用前驱或后继替换，只需结果包含正确剩余值且仍是严格BST。','移走负责人时，可以从右组找最小成员补位，它比左组所有人都大，又不超过右组其他人。','无孩子直接删，一个孩子直接接，两个孩子用有序邻居替换并删掉邻居原位置。','递归返回子树的中序等于原中序删去key，且仍严格递增。',[('定位','按BST关系找key。'),('处理简单分支','任一孩子为空，直接返回另一孩子。'),('处理双孩子','复制右子树最小值，再从右侧删除该值。')],['只复制后继值却不删后继，会产生重复。','删除根时必须接收新的根指针。'],('O(h)','O(h)','查找与后继删除沿树高进行。'),'''
func solve(root *TreeNode,key int) *TreeNode {if root==nil{return nil}
 trace("按大小定位待删除节点",map[string]any{"array":treeView(root),"variables":map[string]any{"key":key,"current":root.Val}})
 if key<root.Val{root.Left=solve(root.Left,key)}else if key>root.Val{root.Right=solve(root.Right,key)}else{if root.Left==nil{return root.Right};if root.Right==nil{return root.Left};s:=root.Right;for s.Left!=nil{s=s.Left};root.Val=s.Val;root.Right=solve(root.Right,s.Val)};return root}
''',limits=['root为值互异BST，key可不存在。'])
add(530,'minimum-absolute-difference-bst','二叉搜索树的最小绝对差','Minimum Absolute Difference in BST','tree',[('root','*TreeNode')],'int',[
 (([4,2,6,1,3],),1,'邻近值'),(([1,None,5],),4,'两个'),(([10,5,20],),5,'左侧近'),(([0,None,100],),100,'大间隔'),(([5,1,9,None,4],),1,'跨子树边界')],
 'BST至少有两个互异节点，求任意两个值绝对差的最小值。','排好队的数里，距离最近的一对必然相邻，不必比较每两个人。','中序产生有序序列，最小差只需和前一个值比较。','best是已访问中序前缀内所有相邻差的最小值。',[('有序访问','中序遍历得到递增顺序。'),('保留前值','跳过首节点差值计算。'),('更新最小','当前值减前值，与best取较小。')],['不能仅比较父子，最近值可能跨子树。','初始化前值为0却不区分首节点会错。'],('O(n)','O(h)','每节点一次，栈随树高。'),'''
func solve(root *TreeNode) int {prev:=0;seen:=false;best:=int(^uint(0)>>1);var dfs func(*TreeNode);dfs=func(n *TreeNode){if n==nil{return};dfs(n.Left);if seen{best=min(best,n.Val-prev)};prev=n.Val;seen=true
 trace("只需比较中序相邻值",map[string]any{"array":treeView(root),"variables":map[string]any{"current":prev,"best":best}})
 dfs(n.Right)};dfs(root);return best}
''',level='easy',limits=['严格BST，至少两个节点；值范围-100000至100000。'])
add(538,'convert-bst-greater-tree','把二叉搜索树转换为累加树','Convert BST to Greater Tree','tree',[('root','*TreeNode')],'*TreeNode',[
 (([4,1,6,0,2,5,7,None,None,None,3,None,None,None,8],),[30,36,21,36,35,26,15,None,None,None,33,None,None,None,8],'逆中序累加'),(([],),[],'空'),(([1],),[1],'单值'),(([2,1,3],),[5,6,3],'三值'),(([0,-1,1],),[1,0,1],'负数')],
 '将BST每个节点的值改为原树中所有大于等于该值的节点值之和。保持树形。原节点值互异。','从最大号往回发累计账单，当前人的账单包含之前所有更大号。','右、根、左的逆中序从大到小访问，用一个累计和即可完成。','访问当前节点之前，sum等于原树中严格大于当前值的所有值之和。',[('先右子树','先累计更大的值。'),('更新当前','sum加原值，再写回节点。'),('再左子树','较小节点会继承当前累计结果。')],['中序从小到大只能得到较小值之和。','必须先把原值加入sum再覆盖。'],('O(n)','O(h)','每节点一次，递归高度h。'),'''
func solve(root *TreeNode) *TreeNode {sum:=0;var dfs func(*TreeNode);dfs=func(n *TreeNode){if n==nil{return};dfs(n.Right);sum+=n.Val;n.Val=sum
 trace("累计更大值后写回当前节点",map[string]any{"array":treeView(root),"variables":map[string]any{"sum":sum}})
 dfs(n.Left)};dfs(root);return root}
''',limits=['输入严格BST；累计和保证不溢出Go int。'])
add(654,'maximum-binary-tree','最大二叉树','Maximum Binary Tree','tree',[('nums','[]int')],'*TreeNode',[
 (([3,2,1,6,0,5],),[6,3,5,None,2,0,None,None,1],'最大数为根'),(([],),[],'空'),(([1],),[1],'单值'),(([1,2,3],),[3,2,None,1],'递增'),(([3,2,1],),[3,None,2,None,1],'递减')],
 '互异数组构造最大二叉树：最大值为根，其左侧数组递归构造左子树，右侧构造右子树。','更高的新山峰会接管前面低峰形成的右侧山脊。','递减栈保存树的右脊；新值弹出的最后一棵子树成为它的左孩子，它成为剩余栈顶的右孩子。','栈从底到顶值递减，表示当前最大树的右脊。',[('新建节点','按数组原顺序处理，保持中序等于数组。'),('接收低峰','弹出所有较小栈顶，最后弹出者接为左孩子。'),('接回高峰','若栈还有节点，它的Right指向新节点。')],['只记最后弹出节点作为左孩子；更早弹出已在其下。','按值排序会丢失原数组左右关系。'],('O(n)','O(n)','每节点入栈出栈各一次，输出树另占O(n)。'),'''
func solve(nums []int) *TreeNode {stack:=[]*TreeNode{};for _,v:=range nums{node:=&TreeNode{Val:v};for len(stack)>0&&stack[len(stack)-1].Val<v{node.Left=stack[len(stack)-1];stack=stack[:len(stack)-1]};if len(stack)>0{stack[len(stack)-1].Right=node};stack=append(stack,node)
 trace("新高峰接管较低的右脊",map[string]any{"array":treeView(stack[0]),"variables":map[string]any{"incoming":v}})
 };if len(stack)==0{return nil};return stack[0]}
''',limits=['nums互异，允许为空。'])
add(662,'maximum-width-binary-tree','二叉树最大宽度','Maximum Width of Binary Tree','tree',[('root','*TreeNode')],'int',[
 (([1,3,2,5,3,None,9],),4,'包含中间空位'),(([],),0,'空树'),(([1],),1,'单值'),(([1,3,None,5],),1,'单链'),(([1,3,2,5],),2,'根下最宽')],
 '每层宽度是最左和最右非空节点之间的位置数，包含中间缺失位置；返回最大宽度。','剧场一排最左和最右有人，中间空座也属于这排占用跨度。','给节点编号，左右孩子为2i和2i+1；每层减去首编号以防深链编号无限增长。','同一层编号差保持完全二叉树中的真实水平间隔。',[('层序遍历','队列保存节点与位置编号。'),('按层归零','本层编号减去本层首编号。'),('计算跨度','末编号减首编号加1更新最大值。')],['节点数量不等于宽度，空洞也计入。','未按层归零会让细长深树编号溢出。'],('O(n)','O(w)','每节点访问一次，队列最多保存某层非空节点。'),'''
func solve(root *TreeNode) int {if root==nil{return 0};type entry struct{n *TreeNode;i int};q:=[]entry{{root,0}};best:=1;for len(q)>0{size:=len(q);base:=q[0].i;last:=0;for j:=0;j<size;j++{e:=q[0];q=q[1:];idx:=e.i-base;last=idx;if e.n.Left!=nil{q=append(q,entry{e.n.Left,2*idx})};if e.n.Right!=nil{q=append(q,entry{e.n.Right,2*idx+1})}};best=max(best,last+1)
 trace("编号差保留中间空位",map[string]any{"array":treeView(root),"variables":map[string]any{"levelWidth":last+1,"best":best}})
 };return best}
''',limits=['树可为空；任意一层真实宽度≤1000000000。'])
