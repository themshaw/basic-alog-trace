from common import add,write
add(4,'median-of-two-sorted-arrays','寻找两个正序数组的中位数','Median of Two Sorted Arrays','binary-search',[('nums1','[]int'),('nums2','[]int')],'float64',
'两个非递减数组合起来至少有一个元素，返回合并序列的中位数。偶数长度取中间两数平均值，要求对数时间。',
('把两排已经排好的人同时切成左右两队，左队人数合适且所有人都不高于右队，分界就是中位数。','只二分较短数组切口，另一个切口由左半总人数决定；检查交叉边界即可。','每次切分左侧人数固定为总人数的一半向上取整。',['选择短数组：让二分范围尽可能小。','检查交叉边界：左1<=右2且左2<=右1时分割正确。','移动切口：左1太大向左移，否则向右移；从分界取中位数。'],['空侧边界必须当成正负无穷。','偶数总长要先转浮点再除2。'],'为什么另一个数组的切口不必独立搜索？','左半总人数固定，一个切口决定另一个',['两个数组长度总相等','中位数一定来自短数组']),
'''a,b:=nums1,nums2;if len(a)>len(b) {a,b=b,a};left,right:=0,len(a);half:=(len(a)+len(b)+1)/2
for left<=right {i:=(left+right)/2;j:=half-i;l1,r1,l2,r2:=math.Inf(-1),math.Inf(1),math.Inf(-1),math.Inf(1);if i>0 {l1=float64(a[i-1])};if i<len(a) {r1=float64(a[i])};if j>0 {l2=float64(b[j-1])};if j<len(b) {r2=float64(b[j])}
 trace("固定左半人数，比较两个切口的交叉边界",map[string]any{"array":a,"auxiliary":b,"variables":map[string]any{"cutA":i,"cutB":j,"leftSize":half}})
 if l1<=r2&&l2<=r1 {if (len(a)+len(b))%2==1 {return math.Max(l1,l2)};return (math.Max(l1,l2)+math.Min(r1,r2))/2};if l1>r2 {right=i-1} else {left=i+1}
}
return 0''',
[(([1,3],[2]),2.0,'奇数总长'),(([1,2],[3,4]),2.5,'偶数总长'),(([],[7]),7.0,'一侧空'),(([0,0],[0,0]),0.0,'重复零'),(([-5,-3],[-2,-1]),-2.5,'负数')],('O(log min(m,n))','O(1)','只二分较短数组的切口，每轮常数次边界比较。'),'hard',judge='float',constraints=['nums1、nums2均非递减，合计长度1到10000。','元素绝对值不超过1000000。'])
add(74,'search-a-2d-matrix','搜索二维矩阵','Search a 2D Matrix','binary-search',[('matrix','[][]int'),('target','int')],'bool',
'每行递增且下一行首项大于上一行末项，判断target是否存在。把矩阵看作按行展开的有序数组，不实际复制。',
('书架上每层的书号接着上一层递增，用一个总编号就能定位层数和列数。','虚拟下标mid通过mid/列数和mid%列数映射回二维格子。','target若存在，一定仍在虚拟下标的候选闭区间。',['建立虚拟区间：从0到行数×列数-1。','映射中点：除列数得行，取余得列。','按大小二分：相等成功，否则排除半边。'],['只保证每行有序还不够，跨行也必须递增。'],'虚拟下标转行列使用什么？','行=mid/列数，列=mid%列数',['行=mid/行数，列=mid%行数','直接把mid当行号']),
'''if len(matrix)==0||len(matrix[0])==0 {trace("空矩阵没有目标",map[string]any{"result":false});return false};cols:=len(matrix[0]);l,r:=0,len(matrix)*cols-1
for l<=r {mid:=l+(r-l)/2;row,col:=mid/cols,mid%cols;v:=matrix[row][col]
 trace("把一维中点映射回矩阵格子",map[string]any{"matrix":matrix,"cell":[]int{row,col},"variables":map[string]any{"left":l,"right":r,"mid":mid,"target":target}})
 if v==target {return true};if v<target {l=mid+1} else {r=mid-1}
};return false''',
[(([[1,3,5],[7,9,11]],9),True,'后半命中'),(([[1,3,5],[7,9,11]],4),False,'间隙不存在'),(([],1),False,'空矩阵'),(([[2]],2),True,'单格'),(([[2]],1),False,'单格不等')],('O(log(mn))','O(1)','对mn个虚拟位置二分，不复制矩阵。'),visual='matrix',constraints=['matrix为矩形，每行严格递增，下一行首项大于上一行末项。','最多100行100列，可以为空。'])
add(81,'search-rotated-array-ii','搜索旋转排序数组 II','Search in Rotated Sorted Array II','binary-search',[('nums','[]int'),('target','int')],'bool',
'非递减数组经过一次旋转且可含重复值，判断target是否存在。重复边界可能让二分退化。',
('一排排序卡片被从中间切开接到前面，但重复号码可能遮住断点在哪里。','能确定有序半边时按范围排除；左右与中点相等时只缩去两端重复值。','目标若未命中，仍保留在当前搜索区间内。',['检查中点：相等立即返回true。','处理模糊重复：三端相同只能安全缩边。','利用有序半边：判断目标是否落入该半边再收缩。'],['有重复时不能永远断言某一边严格有序。'],'为什么全相同值可能需要线性时间？','比较无法确定断点，只能逐步缩掉重复边界',['二分必须先排序','数组长度总为1']),
'''l,r:=0,len(nums)-1
for l<=r {mid:=l+(r-l)/2
 trace("检查中点，并辨认可确定的有序半边",map[string]any{"array":nums,"pointers":map[string]int{"left":l,"mid":mid,"right":r},"variables":map[string]any{"target":target}})
 if nums[mid]==target {return true};if nums[l]==nums[mid]&&nums[mid]==nums[r] {l++;r--;continue};if nums[l]<=nums[mid] {if nums[l]<=target&&target<nums[mid] {r=mid-1} else {l=mid+1}} else {if nums[mid]<target&&target<=nums[r] {l=mid+1} else {r=mid-1}}
};return false''',
[(([2,5,6,0,0,1,2],0),True,'重复旋转命中'),(([2,5,6,0,0,1,2],3),False,'无目标'),(([1,0,1,1,1],0),True,'重复遮挡断点'),(([],2),False,'空数组'),(([1,1,1],2),False,'全重复无目标')],('平均O(log n)，最坏O(n)','O(1)','重复边界可能一次只能排除常数个元素。'),constraints=['nums由非递减数组旋转得到，可含重复值，长度0到10000。'])
add(154,'find-minimum-rotated-array-ii','寻找旋转排序数组中的最小值 II','Find Minimum in Rotated Sorted Array II','binary-search',[('nums','[]int')],'int',
'非递减非空数组经一次旋转，允许重复元素，返回最小值。比较中点与右端判断最小值所在半边。',
('从折过来的递增纸带找最矮处，相同高度让方向暂时不明确。','中点小于右端说明右半有序且最小值不在中点右侧；相等时去掉右端一个重复值。','最小值至少有一个副本仍在[left,right]内。',['比较中点与右端：区分左半旋转、右半有序、无法判断。','收缩确定半边：小则right=mid，大则left=mid+1。','相等时缩右端：不丢失全部最小值副本。'],['right=mid时必须保留mid，它可能就是最小值。'],'中点等于右端为何可以right--？','右端值在中点有副本，不会丢掉所有最小值',['最小值不可能重复','右端总是最大值']),
'''l,r:=0,len(nums)-1
for l<r {mid:=l+(r-l)/2
 trace("用中点与右端关系缩小最小值区间",map[string]any{"array":nums,"pointers":map[string]int{"left":l,"mid":mid,"right":r}})
 if nums[mid]<nums[r] {r=mid} else if nums[mid]>nums[r] {l=mid+1} else {r--}
};return nums[l]''',
[(([2,2,2,0,1],),0,'重复与旋转'),(([1,3,5],),1,'未旋转'),(([1,1,1],),1,'全相同'),(([3],),3,'单项'),(([3,1,3],),1,'边界重复')],('平均O(log n)，最坏O(n)','O(1)','相等时只缩一个右端，最坏退化为线性。'),'hard',constraints=['nums非空，长度1到10000，由非递减数组旋转而来。'])
add(240,'search-a-2d-matrix-ii','搜索二维矩阵 II','Search a 2D Matrix II','binary-search',[('matrix','[][]int'),('target','int')],'bool',
'矩阵每行从左到右递增、每列从上到下递增，判断target是否存在。跨行展开不一定有序。',
('站在右上角，每向左一步数字变小，每向下一步数字变大，可以用大小决定丢掉整行或整列。','右上角既是当前行最大值，又是当前列最小值。','未排除的左下矩形仍包含所有可能的目标位置。',['从右上出发：选择同时有两个单调方向的角。','大则左移：当前列从此行向下都更大，整列排除。','小则下移：当前行向左都更小，整行排除。'],['不能直接按行展开二分，行尾可能大于下一行开头。'],'右上角小于target时为什么下移？','这一行剩下的数都不超过当前值，因此整行不可能命中',['下一行一定包含目标','目标总在矩阵最后一行']),
'''if len(matrix)==0||len(matrix[0])==0 {trace("空矩阵没有候选",map[string]any{"result":false});return false};r,c:=0,len(matrix[0])-1
for r<len(matrix)&&c>=0 {v:=matrix[r][c]
 trace("从右上角排除整行或整列",map[string]any{"matrix":matrix,"cell":[]int{r,c},"variables":map[string]any{"value":v,"target":target}})
 if v==target {return true};if v>target {c--} else {r++}
};return false''',
[(([[1,4,7],[2,5,8],[3,6,9]],6),True,'左下命中'),(([[1,4,7],[2,5,8],[3,6,9]],10),False,'比全部大'),(([[1,4],[2,5]],3),False,'内部间隙'),(([[2]],2),True,'单格'),(([],3),False,'空矩阵')],('O(m+n)','O(1)','每步去掉一行或一列，最多走m+n步。'),visual='matrix',constraints=['matrix是矩形，每行及每列非递减，最多100×100，可为空。'])
add(274,'h-index','H 指数','H-Index','array',[('citations','[]int')],'int',
'给出每篇论文的非负引用次数。返回最大h，使至少h篇论文分别有至少h次引用。',
('找一个能同时满足“人数不少于h、每人分数不少于h”的门槛。','h最多是论文数量n，把超过n的引用归入n桶，再从高门槛向下累加。','累计total表示引用次数不少于当前h的论文数量。',['按上限分桶：把引用计数放到min(c,n)的桶。','降序累计：从n到0累加满足门槛的论文数。','首次达标：total>=h时该h就是最大值。'],['h不是最大引用次数，而是篇数和引用门槛的共同值。'],'为什么超过n的引用都可归到n桶？','h不可能超过论文总数n',['这些论文不需要计数','引用次数不能超过n']),
'''n:=len(citations);bucket:=make([]int,n+1);for _,c:=range citations {bucket[min(c,n)]++};total:=0
for h:=n;h>=0;h-- {total+=bucket[h]
 trace("降低引用门槛，累计达标论文数",map[string]any{"array":bucket,"active":[]int{h},"variables":map[string]any{"threshold":h,"papers":total}})
 if total>=h {return h}
};return 0''',
[(([3,0,6,1,5],),3,'经典交叉门槛'),(([1,3,1],),1,'只够一篇'),(([],),0,'无论文'),(([0,0],),0,'全部零'),(([100,100,100],),3,'引用超过篇数')],('O(n)','O(n)','建立n+1桶并扫描一次，不依赖最大引用值。'),constraints=['citations长度0到10000，每个引用次数0到1000000。'])
add(287,'find-duplicate-number','寻找重复数','Find the Duplicate Number','two-pointers',[('nums','[]int')],'int',
'长度n+1数组中每个数在1到n之间，只有一个不同数值出现多次，返回该重复值。不得修改数组，使用常数额外空间。',
('把数组值当成下一个位置的箭头，多出的一个入口让路线最终进入环，重复数就是环入口。','从下标0出发快慢指针相遇，再让一个指针回起点，两者等速走到环入口。','每个数组值都是合法下标；第二阶段两指针距入口的步数相同模环长。',['快慢相遇：慢指针一步，快指针两步，找到环内相遇点。','回到起点：把一个指针置0，另一个留在相遇点。','同步前进：每次都一步，再次相遇就是重复值。'],['这里的数组值必须落在1到n，才能作为下标链接。','重复值可能出现两次以上，不能简单用总和减去1到n。'],'为什么可以把值当作下一个位置？','题目保证每个值都是1到n中的合法下标',['因为数组已经排序','所有值都互不相同']),
'''slow,fast:=nums[0],nums[nums[0]]
for slow!=fast {slow=nums[slow];fast=nums[nums[fast]]
 trace("快慢指针在隐式链接上前进",map[string]any{"array":nums,"pointers":map[string]int{"slow":slow,"fast":fast}})
}
finder:=0
for finder!=slow {finder=nums[finder];slow=nums[slow]
 trace("从起点与相遇点同步前进，寻找环入口",map[string]any{"array":nums,"pointers":map[string]int{"finder":finder,"slow":slow}})
};return finder''',
[(([1,3,4,2,2],),2,'环入口'),(([3,1,3,4,2],),3,'另一重复值'),(([1,1],),1,'最短数组'),(([2,2,2,2,2],),2,'重复多次'),(([1,4,6,3,2,5,6],),6,'较长前缀')],('O(n)','O(1)','两阶段指针总行走线性步数，数组完全不修改。'),constraints=['nums长度n+1，1<=n<=10000，每个元素在[1,n]。','恰有一个不同数值出现至少两次，其他值最多一次。'])
add(540,'single-element-sorted-array','有序数组中的单一元素','Single Element in a Sorted Array','binary-search',[('nums','[]int')],'int',
'有序数组中除一个元素只出现一次外，其余元素恰好出现两次，返回单一元素。要求O(log n)时间、O(1)空间。',
('两人一组排队，唯一落单的人会让后面所有配对的起始奇偶位置翻转。','把mid调整到偶数位置，检查它与下一项是否成对，决定落单项在左还是右。','落单项始终留在[l,r]，边界保持奇数个候选元素。',['选偶数中点：让mid对应一对的预期起点。','核对下一项：相等说明落单项在右边；不等则在mid或左边。','缩到一项：返回该值。'],['必须保证其余值恰出现两次，不能直接用于三次重复。'],'配对成功时为何跳过mid和mid+1？','这对完整，且之前配对未错位，落单项还在右边',['这两个数一定是最大值','落单项不可能位于任何偶数下标']),
'''l,r:=0,len(nums)-1
for l<r {mid:=l+(r-l)/2;if mid%2==1 {mid--}
 trace("把中点对齐到偶数下标，检查是否成对",map[string]any{"array":nums,"pointers":map[string]int{"left":l,"mid":mid,"right":r},"active":[]int{mid,mid+1}})
 if nums[mid]==nums[mid+1] {l=mid+2} else {r=mid}
};return nums[l]''',
[(([1,1,2,3,3,4,4],),2,'中间落单'),(([3,3,7,7,10,11,11],),10,'右侧落单'),(([9],),9,'单元素'),(([0,1,1],),0,'开头落单'),(([1,1,2],),2,'结尾落单')],('O(log n)','O(1)','每轮排除约一半完整配对。'),constraints=['nums非递减、非空，长度为奇数且不超过10001。','一个元素出现一次，其余每个不同值恰好出现两次。'])
add(658,'find-k-closest-elements','找到 K 个最接近的元素','Find K Closest Elements','binary-search',[('arr','[]int'),('k','int'),('x','int')],'[]int',
'从非递减数组arr中选出最接近x的k个元素，按递增顺序返回。距离相等优先较小值，0<=k<=数组长度。',
('在排好队的数轴上放一个固定宽度框，最合适的k个数总能形成连续一段。','二分窗口左端，对比将要丢弃的左值与将要加入的右值哪个更远。','最优窗口左端始终位于[l,r]之间。',['确定窗口范围：左端可以从0到n-k。','比较两端损失：x-arr[mid]大于arr[mid+k]-x则窗口右移。','返回连续窗口：相等时保留左边，满足小值优先。'],['比较相等时不能右移，否则破坏较小值优先。'],'两边距离相同时为什么保留左窗口？','左窗口包含更小的值，符合平局规则',['左窗口总更短','右侧数组元素不能选择']),
'''l,r:=0,len(arr)-k
for l<r {mid:=l+(r-l)/2
 trace("比较左端与下一右端，寻找最优固定窗口",map[string]any{"array":arr,"variables":map[string]any{"startLeft":l,"startRight":r,"candidate":mid,"k":k,"target":x}})
 if x-arr[mid]>arr[mid+k]-x {l=mid+1} else {r=mid}
}
trace("取确定的连续窗口",map[string]any{"array":arr,"variables":map[string]any{"start":l,"k":k}})
return arr[l:l+k]''',
[(([1,2,3,4,5],4,3),[1,2,3,4],'平局选小值'),(([1,2,3,4,5],4,-1),[1,2,3,4],'目标在左侧'),(([1,2,3,4,5],2,9),[4,5],'目标在右侧'),(([1,1,2,3],2,1),[1,1],'重复值'),(([1,2],0,1),[],'取零个'),(([],0,3),[],'空数组')],('O(log(n-k+1)+k)','O(1)，不计输出','二分左端位置，返回k项切片。'),constraints=['arr非递减，长度0到10000；0<=k<=len(arr)。','arr元素及x绝对值不超过1000000。'])
add(76,'minimum-window-substring','最小覆盖子串','Minimum Window Substring','sliding-window',[('s','string'),('t','string')],'string',
'返回s中覆盖t所有字符及其重复次数的最短连续子串。不存在或t为空返回空串，允许任意并列最短合法答案。',
('从一排货架上圈出一段，清单上的每种货物数量都要够，货齐后尽量从左边退掉多余货。','右端补足缺货量，满足后不断收缩左端直到再次不足。','missing记录当前窗口仍缺少的字符总数量，重复需求逐个计算。',['建立需求：统计t每种字符次数。','扩张补货：右端加入一个字符，确有需求才减少missing。','收缩优化：missing为0时记录更短窗口，并尝试移除左端。'],['t中的重复字符需要足够次数，仅比较种类数不够。','移除左端后可能重新变得无效。'],'什么时候移除左端会让窗口失效？','该字符数量从刚好够用变为不足',['窗口长度是偶数时','移除的字符曾在t出现就一定失效']),
'''if len(t)==0 {trace("空需求按约定返回空串",map[string]any{"result":""});return ""};need:=[256]int{};for i:=0;i<len(t);i++ {need[t[i]]++};missing,left,start,best:=len(t),0,0,len(s)+1
for right:=0;right<len(s);right++ {c:=s[right];if need[c]>0 {missing--};need[c]--
 trace("右端加入字符，补齐缺少的数量",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"missing":missing}})
 for missing==0 {if right-left+1<best {start,best=left,right-left+1};c=s[left];need[c]++;if need[c]>0 {missing++};left++
 trace("货物已齐，尝试缩短左边界",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"missing":missing,"best":best}})
 }
};if best>len(s) {return ""};return s[start:start+best]''',
[(('ADOBECODEBANC','ABC'),'BANC','多次扩缩'),(('a','a'),'a','完全相同'),(('a','aa'),'','数量不足'),(('aaab','aab'),'aab','重复需求'),(('ab',''),'','空需求'),(('abxba','ab'),'ab','并列最短')],('O(n+m)','O(1)','每个指针只向右走一次，ASCII需求表固定256格。'),'hard',constraints=['s、t为ASCII字符串，长度0到2000；t为空时返回空串。'])
add(1208,'get-equal-substrings-within-budget','尽可能使字符串相等','Get Equal Substrings Within Budget','sliding-window',[('s','string'),('t','string'),('maxCost','int')],'int',
's和t等长。把s某个连续片段改为t对应片段，每个位置代价为两字符ASCII码差的绝对值，返回总代价不超过maxCost的最长片段长度。',
('沿一条路修缮每段都有成本，用移动的预算框容纳尽量长的一段。','每个位置成本非负，窗口超预算时只能缩左端；右端持续前进。','收缩完成后当前窗口成本不超过预算。',['算当前成本：右端加入两字符差值。','超支就收缩：从左端扣除成本，直到预算允许。','更新最长：仅在合法窗口里比较长度。'],['字符差必须取绝对值。','需要while持续缩，而不是只缩一次。'],'为什么可以用滑动窗口？','每个位置代价非负，移除左端不会增加成本',['两串必须完全相同','maxCost一定大于总成本']),
'''cost:=func(i int) int {d:=int(s[i])-int(t[i]);if d<0 {d=-d};return d};left,sum,best:=0,0,0
for right:=0;right<len(s);right++ {sum+=cost(right);for sum>maxCost {sum-=cost(left);left++};best=max(best,right-left+1)
 trace("在预算内维持最长可修改窗口",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"sum":sum,"budget":maxCost,"best":best}})
};return best''',
[(('abcd','bcdf',3),3,'预算限制'),(('abcd','cdef',3),1,'每格成本2'),(('abcd','acde',0),1,'零预算保留相同位'),(('','',5),0,'空串'),(('abc','abc',0),3,'无需修改')],('O(n)','O(1)','两端指针各前进至多n步。'),constraints=['s、t长度相等且0到10000，只含小写英文字母。','0<=maxCost<=1000000。'])
add(1052,'grumpy-bookstore-owner','爱生气的书店老板','Grumpy Bookstore Owner','sliding-window',[('customers','[]int'),('grumpy','[]int'),('minutes','int')],'int',
'customers[i]是第i分钟顾客数，grumpy[i]为1时这些顾客原本不满意。可连续minutes分钟压制生气一次，返回最多满意顾客数。',
('本来满意的顾客已确定，秘密技巧只用来挽回一段时间里原本不满意的人。','先算固定满意量，再找定长窗口内可挽回人数最大值。','gain只累加窗口中grumpy为1的顾客，base只统计原本满意顾客。',['分开固定收益：不生气时的顾客全部加入base。','滑动补救窗口：只计算生气位置能挽回的顾客。','合并最佳收益：base加最大gain。'],['不能把窗口内本来满意的顾客再加一次。'],'为什么窗口收益只统计生气分钟？','原本满意的顾客已经计入base，不能重复计算',['其他分钟顾客数为0','技巧会让满意顾客离开']),
'''base,gain,best:=0,0,0
for right:=0;right<len(customers);right++ {if grumpy[right]==0 {base+=customers[right]} else {gain+=customers[right]};if right>=minutes&&grumpy[right-minutes]==1 {gain-=customers[right-minutes]};best=max(best,gain)
 trace("固定满意量与窗口挽回量分开统计",map[string]any{"array":customers,"pointers":map[string]int{"left":max(0,right-minutes+1),"right":right},"variables":map[string]any{"base":base,"gain":gain,"best":best}})
};return base+best''',
[(([1,0,1,2,1,1,7,5],[0,1,0,1,0,1,0,1],3),16,'选择最后窗口'),(([1],[0],1),1,'原本满意'),(([2,3],[1,1],1),3,'选择较多顾客'),(([2,3],[1,1],2),5,'覆盖全部'),(([2,3],[0,0],1),5,'无需技巧')],('O(n)','O(1)','固定长度窗口每步加入一个、移出一个位置。'),constraints=['customers与grumpy等长且长度1到10000。','customers非负，grumpy仅0或1，1<=minutes<=长度。'])
add(930,'binary-subarrays-with-sum','和相同的二元子数组','Binary Subarrays With Sum','prefix-sum',[('nums','[]int'),('goal','int')],'int',
'nums只含0或1，统计和恰好为goal的非空连续子数组个数。不同起止位置分别计数。',
('两张累计账单的差是区间收入；相同累计值可能出现多次，每次都对应一个不同起点。','当前前缀和sum若要形成goal，需要之前出现过sum-goal；频次决定新增答案数。','seen只包含当前元素之前的前缀和，避免把空区间当答案。',['登记空前缀：seen[0]=1支持从下标0开始。','查询历史差值：答案增加seen[sum-goal]。','再登记当前和：查询必须在登记之前。'],['goal为0时，连续零会产生多个不同区间。','先登记再查询会把长度0区间计入。'],'为什么seen保存次数而不是是否出现？','不同前缀位置可以形成不同的合法子数组',['为了排序前缀和','每个和只能出现一次']),
'''seen:=map[int]int{0:1};sum,total:=0,0
for i,x:=range nums {sum+=x;added:=seen[sum-goal];total+=added;seen[sum]++
 trace("用前缀差匹配所有合法起点",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"sum":sum,"needed":sum-goal,"added":added,"total":total}})
};return total''',
[(([1,0,1,0,1],2),4,'多个起点'),(([0,0,0,0,0],0),15,'全零区间'),(([],0),0,'空数组'),(([1,1,1],2),2,'连续两项'),(([0,1,0],1),4,'两侧零扩展')],('O(n)','O(n)','每项查询和登记一次，前缀和最多n+1种。'),constraints=['nums长度0到10000且只含0和1。','0<=goal<=len(nums)。'])
write()
