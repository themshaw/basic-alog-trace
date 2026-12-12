from common import add
add(98,'validate-binary-search-tree','验证二叉搜索树','Validate Binary Search Tree','tree',[('root','*TreeNode')],'bool',[
 (([5,3,7,2,4,6,8],),True,'合法多层'),(([5,1,4,None,None,3,6],),False,'右子树跨层违规'),(([],),True,'空树'),(([2,2,3],),False,'不允许重复'),(([-1,-2,0],),True,'负数')],
 '判断每个节点左子树值均严格小于它、右子树值均严格大于它；整个树不允许重复。','每次进入房间都要继承祖先划定的上下界，不能只看门口两个孩子。','用开区间把全部祖先约束传到子树，或者等价检查中序严格递增。','访问节点时必须同时满足沿根路径继承的全部大小约束。',[('中序遍历','先左子树，再当前值，再右子树。'),('对照前值','当前值必须严格大于上一个中序值。'),('立即拒绝','任一逆序或相等即可判false。')],['只比较直接孩子会漏掉跨层违规。','相等也不符合严格BST。'],('O(n)','O(h)','中序访问全部节点，递归深度h。'),'''
func solve(root *TreeNode) bool {prev:=0;seen:=false;var dfs func(*TreeNode)bool;dfs=func(n *TreeNode)bool{if n==nil{return true};if !dfs(n.Left){return false};if seen&&n.Val<=prev{return false};prev=n.Val;seen=true
 trace("中序值必须比前一个更大",map[string]any{"array":treeView(root),"variables":map[string]any{"previous":prev}})
 return dfs(n.Right)};return dfs(root)}
''')
for number,slug,title,en,second in [(105,'construct-tree-preorder-inorder','从前序与中序构造二叉树','Construct Binary Tree from Preorder and Inorder Traversal','preorder'),(106,'construct-tree-inorder-postorder','从中序与后序构造二叉树','Construct Binary Tree from Inorder and Postorder Traversal','postorder')]:
 if number==105:
  params=[('preorder','[]int'),('inorder','[]int')]
  cases=[(([3,9,20,15,7],[9,3,15,20,7]),[3,9,20,None,None,15,7],'左右子树'),(([],[]),[],'空'),(([1],[1]),[1],'单节点'),(([1,2,3],[3,2,1]),[1,2,None,3],'左链'),(([1,2,3],[1,2,3]),[1,None,2,None,3],'右链')]
  body='''func solve(preorder []int,inorder []int) *TreeNode {where:=map[int]int{};for i,v:=range inorder{where[v]=i};next:=0;var build func(int,int)*TreeNode;build=func(lo,hi int)*TreeNode{if lo>=hi{return nil};v:=preorder[next];next++;mid:=where[v];n:=&TreeNode{Val:v}
 trace("前序先确定根，中序切分左右范围",map[string]any{"array":inorder,"pointers":map[string]int{"rootIndex":mid},"variables":map[string]any{"root":v,"left":lo,"right":hi-1}})
 n.Left=build(lo,mid);n.Right=build(mid+1,hi);return n};return build(0,len(inorder))}'''
 else:
  params=[('inorder','[]int'),('postorder','[]int')]
  cases=[(([9,3,15,20,7],[9,15,7,20,3]),[3,9,20,None,None,15,7],'左右子树'),(([],[]),[],'空'),(([1],[1]),[1],'单节点'),(([3,2,1],[3,2,1]),[1,2,None,3],'左链'),(([1,2,3],[3,2,1]),[1,None,2,None,3],'右链')]
  body='''func solve(inorder []int,postorder []int) *TreeNode {where:=map[int]int{};for i,v:=range inorder{where[v]=i};next:=len(postorder)-1;var build func(int,int)*TreeNode;build=func(lo,hi int)*TreeNode{if lo>=hi{return nil};v:=postorder[next];next--;mid:=where[v];n:=&TreeNode{Val:v}
 trace("逆读后序先确定根，必须先构造右子树",map[string]any{"array":inorder,"pointers":map[string]int{"rootIndex":mid},"variables":map[string]any{"root":v,"left":lo,"right":hi-1}})
 n.Right=build(mid+1,hi);n.Left=build(lo,mid);return n};return build(0,len(inorder))}'''
 add(number,slug,title,en,'tree',params,'*TreeNode',cases,
 '两份遍历来自同一棵二叉树且节点值互异，构造并返回树。'+('前序是根、左、右；中序是左、根、右。' if number==105 else '后序是左、右、根；逆读后序是根、右、左。'),
 '先从一份清单找到本部门负责人，再用另一份座位表把左组与右组分开。','中序中根的位置决定子树节点范围，另一遍历给出每个范围的根。','build(lo,hi)只创建中序半开区间[lo,hi)内的节点，遍历游标按根的顺序推进。',
 [('建立索引','把中序值映射到下标，避免反复线性搜索。'),('确定当前根','从前序头部取根。' if number==105 else '从后序尾部取根。'),('按顺序递归','前序先左后右。' if number==105 else '逆后序先右后左。')],
 ['重复值会使中序定位不唯一，本题明确互异。','后序逆读却先建左子树会错配节点。' if number==106 else '左右边界必须用中序下标。'],('O(n)','O(n)','索引表O(n)，递归栈最坏O(n)。'),body,visual='tree',limits=['两数组等长、值互异，保证是同一棵有效二叉树的遍历。'])
add(108,'convert-sorted-array-bst','有序数组转为平衡二叉搜索树','Convert Sorted Array to Binary Search Tree','tree',[('nums','[]int')],'*TreeNode',[
 (([-10,-3,0,5,9],),[0,-3,9,-10,None,5],'奇数数组'),(([],),[],'空'),(([1],),[1],'单值'),(([1,2],),[2,1],'偶数长度'),(([1,2,3],),[2,1,3],'三值')],
 '把严格递增数组转成高度平衡BST；每个节点左右子树高度差不超过1。接受任何满足这些条件且中序等于输入的树。','从排好序的书架中间抽一本作目录，再对左右半边重复。','中点让左右节点数最多差1，递归保持平衡；有序性保证BST。','build(lo,hi)的中序恰是nums[lo:hi]，且生成子树高度平衡。',[('取中点','空区间返回nil，否则用中点值建立根。'),('构建两侧','左区间建左子树，右区间建右子树。'),('允许多解','偶数区间选左中点或右中点均可。')],['要求输出固定一棵树是不必要的。','排序后再构造不能解释原输入是否严格递增。'],('O(n)','O(log n)','每值建立一次节点，平衡递归深度对数；输出树另占O(n)。'),'''
func solve(nums []int) *TreeNode {var build func(int,int)*TreeNode;build=func(lo,hi int)*TreeNode{if lo>=hi{return nil};mid:=lo+(hi-lo)/2
 trace("用中点平分节点数",map[string]any{"array":nums,"pointers":map[string]int{"mid":mid},"variables":map[string]any{"left":lo,"right":hi-1}})
 return &TreeNode{Val:nums[mid],Left:build(lo,mid),Right:build(mid+1,hi)}};return build(0,len(nums))}
''',level='easy',limits=['nums严格递增且允许为空。'])
add(109,'convert-sorted-list-bst','有序链表转为平衡二叉搜索树','Convert Sorted List to Binary Search Tree','tree',[('head','*ListNode')],'*TreeNode',[
 (([-10,-3,0,5,9],),[0,-3,9,-10,None,5],'链表中序消费'),(([],),[],'空链'),(([1],),[1],'单值'),(([1,2],),[2,1],'偶数'),(([1,2,3],),[2,1,3],'三值')],
 '输入严格递增的单链表，构造高度平衡BST，接受任意合法形状。参考解法不先复制整条链表。','先安排好左边需要几个座位，再按队伍顺序把人安置到左区、主席台和右区。','按节点数量递归定义树形，中序建树时链表游标正好顺序前进。','build(size)消耗接下来的size个链表节点，返回中序相同的平衡子树。',[('统计长度','先知道总节点数，才能划分平衡规模。'),('先建左侧','递归消耗size/2个节点。'),('使用当前值','游标值作为根，前移一次后构造右侧。')],['反复寻找每个子链中点会多出log n倍遍历。','根值必须在左子树完成后读取。'],('O(n)','O(log n)','计数一遍、中序消费一遍；递归树保持平衡。'),'''
func solve(head *ListNode) *TreeNode {n:=0;for cur:=head;cur!=nil;cur=cur.Next{n++};cur:=head;var build func(int)*TreeNode;build=func(size int)*TreeNode{if size==0{return nil};left:=build(size/2);node:=&TreeNode{Val:cur.Val,Left:left};cur=cur.Next
 trace("中序游标刚消费一个值作为根",map[string]any{"variables":map[string]any{"root":node.Val,"subtreeSize":size}})
 node.Right=build(size-size/2-1);return node};return build(n)}
''',limits=['链表无环、值严格递增；允许空链表。'])
add(114,'flatten-binary-tree-linked-list','二叉树展开为链表','Flatten Binary Tree to Linked List','tree',[('root','*TreeNode')],'*TreeNode',[
 (([1,2,5,3,4,None,6],),[1,None,2,None,3,None,4,None,5,None,6],'前序展开'),(([],),[],'空树'),(([1],),[1],'单节点'),(([1,2],),[1,None,2],'左子树'),(([1,None,2],),[1,None,2],'已经右链')],
 '原地把树展开成沿Right连接的链，所有Left为nil，顺序等于原树前序遍历。返回原根。','把文件夹的子目录整体展开到主目录后面，再接回原来的兄弟目录。','当前左子树必须排在当前右子树前；把原右子树挂到左子树最右节点，再整体搬到右侧。','已处理节点的Left为空，其Right链前缀符合前序顺序。',[('寻找接点','有左子树时找到左子树的最右节点。'),('保住右支','将原右子树接在该节点Right上。'),('搬移左支','左子树变为当前Right，Left置空，继续沿Right。')],['先覆盖Right会丢失原右子树。','展开顺序是前序，不是中序。'],('O(n)','O(1)','重连后的每条边只被常数次经过，不使用递归栈。'),'''
func solve(root *TreeNode) *TreeNode {for cur:=root;cur!=nil;cur=cur.Right{if cur.Left!=nil{tail:=cur.Left;for tail.Right!=nil{tail=tail.Right};tail.Right=cur.Right;cur.Right=cur.Left;cur.Left=nil}
 trace("当前左支已插入前序右链",map[string]any{"array":treeView(root),"variables":map[string]any{"current":cur.Val}})
 };return root}
''')
NEXT_HELP='''
type NextNode struct {Val int;Left,Right,Next *NextNode}
func cloneNext(n *TreeNode)*NextNode {if n==nil{return nil};return &NextNode{Val:n.Val,Left:cloneNext(n.Left),Right:cloneNext(n.Right)}}
func nextLevels(root *NextNode)[][]int {ans:=[][]int{};for root!=nil{row:=[]int{};var next *NextNode;for n:=root;n!=nil;n=n.Next{row=append(row,n.Val);if next==nil{if n.Left!=nil{next=n.Left}else if n.Right!=nil{next=n.Right}}};ans=append(ans,row);root=next};return ans}
'''
for n,slug,title in [(116,'populate-next-right-perfect','填充完美二叉树的右侧指针'),(117,'populate-next-right','填充二叉树的右侧指针 II')]:
 body='''func solve(root *TreeNode) [][]int {start:=cloneNext(root);for level:=start;level!=nil&&level.Left!=nil;level=level.Left{for cur:=level;cur!=nil;cur=cur.Next{cur.Left.Next=cur.Right;if cur.Next!=nil{cur.Right.Next=cur.Next.Left}}
 trace("借助上一层Next连接下一层",map[string]any{"array":treeView(root),"result":nextLevels(start)})
 };return nextLevels(start)}''' if n==116 else '''func solve(root *TreeNode) [][]int {start:=cloneNext(root);for level:=start;level!=nil;{dummy:=&NextNode{};tail:=dummy;for cur:=level;cur!=nil;cur=cur.Next{if cur.Left!=nil{tail.Next=cur.Left;tail=tail.Next};if cur.Right!=nil{tail.Next=cur.Right;tail=tail.Next}};level=dummy.Next
 trace("把下一层孩子按顺序接成Next链",map[string]any{"array":treeView(root),"result":nextLevels(start)})
 };return nextLevels(start)}'''
 tests=[(([1,2,3,4,5,6,7],),[[1],[2,3],[4,5,6,7]],'跨父节点连接'),(([],),[],'空树'),(([1],),[[1]],'单节点'),(([1,2,3],),[[1],[2,3]],'两层'),(([0,-1,2],),[[0],[-1,2]],'任意值')]
 if n==117:tests[4]=(([1,2,3,4,None,None,7],),[[1],[2,3],[4,7]],'跨过缺失孩子')
 add(n,slug,title,'Populating Next Right Pointers'+(' II' if n==117 else ''),'tree',[('root','*TreeNode')],'[][]int',tests,
 ('输入保证为完美二叉树，每个非叶节点都有两个孩子且叶子同深。' if n==116 else '输入任意二叉树。')+'给每个节点增加指向同层右邻居的Next，最右节点为nil。本地适配建立带Next节点；输出沿Next链读取的各层值。',
 '把同排座位串成横向通道，然后沿上一排的通道为下一排搭桥。',
 '已经建立的Next能遍历整层，因此无需额外队列。'+('同父兄弟直接接，跨父连接到右邻父的左孩子。' if n==116 else '用哨兵收集下一层全部非空孩子，跨过缺口。'),
 '处理某层时，该层Next链已经完整；新建立的链只包含下一层节点。',
 [('利用上一层','从层头沿Next前进。'),('连接下一层','同父与跨父分别连接。' if n==116 else '按先左后右把所有非空孩子追加到下一层。'),('更换层头','移动到下一层首节点，直到无孩子。')],
 ['不能把Next误当成树的Right。','任意树有缺口，不能只找紧邻父节点。' if n==117 else '算法依赖完美树条件，不能套到缺孩子的树。'],('O(n)','O(1) 连接算法辅助空间','本地输入适配和返回各层数值额外O(n)；连接循环不使用队列。'),body,helpers=NEXT_HELP,limits=['根以层序含null表示。'+('树必须完美。' if n==116 else '允许任意缺失孩子。')])
add(124,'binary-tree-maximum-path-sum','二叉树中的最大路径和','Binary Tree Maximum Path Sum','tree',[('root','*TreeNode')],'int',[
 (([-10,9,20,None,None,15,7],),42,'最优不经过根'),(([-3],),-3,'全负单点'),(([1,2,3],),6,'跨左右'),(([-2,-1],),-1,'选择较少负数'),(([2,-1],),2,'丢弃负贡献')],
 '路径至少包含一个节点，可从任意节点开始结束，每条边最多经过一次。求所有路径节点值之和最大值，树非空。','每个路口向上只能递交一条支线，但在路口结算时可以把左右两条好路接起来。','向父节点返回单边收益；全局答案允许在当前节点汇合左右两边，负收益舍弃。','dfs返回以当前节点为一端、可向父延伸的最大单支路径和。',[('获取两侧收益','递归左右子树并把负值截为0。'),('结算拐点','当前值加左右收益更新全局最优。'),('只返回一侧','向父节点返回当前值加较大的一边。')],['向父返回左右之和会让路径分叉。','把全局最优初始化为0会错过全负树。'],('O(n)','O(h)','每节点处理一次，递归栈深度h。'),'''
func solve(root *TreeNode) int {best:= -int(^uint(0)>>1);var dfs func(*TreeNode)int;dfs=func(n *TreeNode)int{if n==nil{return 0};a,b:=max(0,dfs(n.Left)),max(0,dfs(n.Right));best=max(best,n.Val+a+b)
 trace("当前节点结算双侧路径，向上只交单侧",map[string]any{"array":treeView(root),"variables":map[string]any{"node":n.Val,"leftGain":a,"rightGain":b,"best":best}})
 return n.Val+max(a,b)};dfs(root);return best}
''',level='hard',limits=['树非空，节点值范围-1000至1000，节点数≤1000。'])
add(129,'sum-root-to-leaf-numbers','求根节点到叶节点数字之和','Sum Root to Leaf Numbers','tree',[('root','*TreeNode')],'int',[
 (([1,2,3],),25,'12加13'),(([],),0,'空树'),(([0],),0,'零'),(([4,9,0,5,1],),1026,'495加491加40'),(([1,None,2],),12,'单侧')],
 '每个节点为0至9，根到叶的路径拼成十进制数，返回全部路径数字之和。','走过每一个路牌，就在号码末尾追加一位；到出口才把完整号码记账。','路径累计值乘10再加当前数字，只有叶节点形成一个完整数字。','dfs收到的prefix恰是根到当前节点父亲路径表示的数字。',[('追加一位','value=prefix×10+节点值。'),('叶子结算','左右都空时返回value。'),('分支求和','非叶递归两侧并相加，空子树贡献0。')],['缺少一个孩子不等于叶子。','直接相加节点值会丢失数位权重。'],('O(n)','O(h)','每节点一次，栈保存当前路径。'),'''
func solve(root *TreeNode) int {var dfs func(*TreeNode,int)int;dfs=func(n *TreeNode,prefix int)int{if n==nil{return 0};v:=prefix*10+n.Val
 trace("沿路径追加一位数字",map[string]any{"array":treeView(root),"variables":map[string]any{"digit":n.Val,"number":v}})
 if n.Left==nil&&n.Right==nil{return v};return dfs(n.Left,v)+dfs(n.Right,v)};return dfs(root,0)}
''',limits=['节点值0至9；根到叶数字及总和不超过64位int。'])
