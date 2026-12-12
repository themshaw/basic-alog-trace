from common import add,write
add(18,'four-sum','四数之和','4Sum','two-pointers',[('nums','[]int'),('target','int')],'[][]int',
'从nums中选择四个不同下标，使对应数之和为target，返回所有不重复的数值四元组。组顺序不限，重复值可来自不同位置。',
('四个人分摊账单，先固定前两个人，再让剩下两个人从便宜与昂贵两端寻找平衡。','排序后枚举前两项，用双指针找后两项，跳过同层重复值。','固定i、j时，只需在j之后的闭区间内寻找剩余两个数。',['排序与固定：排序后枚举前两项，避免同层重复。','两端求和：和小移左，和大移右，相等时记录。','跳过重复：命中后移动两端并越过相同值。'],['去重按数值组合，但四个下标必须不同。','用int64求和避免四个大整数溢出。'],'为什么内层左指针从j+1开始？','保证四个下标互不相同且每组只按一个顺序枚举',['为了跳过所有负数','因为j之前的值都无效']),
'''sort.Ints(nums);out:=[][]int{};n:=len(nums)
for i:=0;i<n-3;i++ {if i>0&&nums[i]==nums[i-1] {continue};for j:=i+1;j<n-2;j++ {if j>i+1&&nums[j]==nums[j-1] {continue};left,right:=j+1,n-1
 for left<right {sum:=int64(nums[i])+int64(nums[j])+int64(nums[left])+int64(nums[right])
 trace("固定前两项，比较后两端的总和",map[string]any{"array":nums,"pointers":map[string]int{"first":i,"second":j,"left":left,"right":right},"variables":map[string]any{"sum":sum,"target":target}})
 if sum<int64(target) {left++} else if sum>int64(target) {right--} else {out=append(out,[]int{nums[i],nums[j],nums[left],nums[right]});left++;right--;for left<right&&nums[left]==nums[left-1] {left++};for left<right&&nums[right]==nums[right+1] {right--}}
 }
}}
return out''',
[(([1,0,-1,0,-2,2],0),[[-2,-1,1,2],[-2,0,0,2],[-1,0,0,1]],'多种组合'),(([2,2,2,2,2],8),[[2,2,2,2]],'重复去重'),(([],0),[],'空数组'),(([1,2,3],6),[],'不足四项'),(([1,2,3,4],50),[],'无解')],('O(n³)','O(log n)，不计输出','排序后两层固定、一层双指针，总工作量为立方级。'),judge='unorderedNested',constraints=['nums长度0到200，数值与target绝对值不超过1000000000。'])
base=['123456789','456789123','789123456','234567891','567891234','891234567','345678912','678912345','912345678']
empty=['.........']*9
add(36,'valid-sudoku','有效的数独','Valid Sudoku','array',[('board','[]string')],'bool',
'board是9行字符串，每行9个字符；数字1到9表示已填数字，点表示空格。判断每行、每列、每个3×3宫中已填数字是否重复；不要求证明可以完成数独。',
('同一个号码要同时通过行名单、列名单和小宫名单三道登记。','为三种区域分别保存出现过的数字，任何名单重复就失败。','处理过的数字在所属行、列、宫都只登记一次。',['定位三个区域：宫编号=(row/3)*3+col/3。','检查重复：任意区域已有这个数字则无效。','登记当前数字：三个记录同时置为已见。'],['局部合法不代表存在完整解。','点是空位，不应加入数字记录。'],'第4行第5列的格子属于哪个宫（下标从0开始）？','中间宫，编号4',['左上宫，编号0','右下宫，编号8']),
'''rows,cols,boxes:=[9][9]bool{},[9][9]bool{},[9][9]bool{}
for r:=0;r<9;r++ {for c:=0;c<9;c++ {if board[r][c]=='.' {continue};v:=int(board[r][c]-'1');box:=(r/3)*3+c/3;if rows[r][v]||cols[c][v]||boxes[box][v] {return false};rows[r][v]=true;cols[c][v]=true;boxes[box][v]=true
 trace("这个数字在行、列、小宫都未重复",map[string]any{"array":board,"active":[]int{r},"variables":map[string]any{"row":r,"column":c,"box":box,"digit":v+1}})
}}
return true''',
[((base,),True,'完整合法棋盘'),((empty,),True,'全空棋盘'),((['11.......']+empty[1:],),False,'行重复'),((['1........','1........']+empty[2:],),False,'列重复'),((['1........','.1.......']+empty[2:],),False,'同宫重复')],('O(81)','O(1)','棋盘固定81格，三组固定大小布尔表。'),constraints=['board恰有9项，每项恰有9个字符。','每个字符是1到9或点。'])
add(41,'first-missing-positive','缺失的第一个正数','First Missing Positive','array',[('nums','[]int')],'int',
'返回数组中没有出现过的最小正整数，要求线性时间、常数额外空间。允许修改nums。',
('给1到n号物品安排对应抽屉，把每件能放的物品送到自己的编号位置。','长度n的数组答案最多n+1，让数字x归位到下标x-1。','结束归位后，如果数值i+1存在，就一定出现在位置i。',['归位有效数字：只处理1到n范围内的值。','防止重复交换：目标位置已经等于当前值就停止。','扫描缺口：第一个不等于i+1的位置就是答案。'],['负数和大于n的数没有对应抽屉。','重复值若不判断会无限交换。'],'长度n的数组为何答案不会大于n+1？','n个位置最多覆盖前n个正整数',['数组元素都不超过n','最小正数总是1']),
'''n:=len(nums)
for i:=0;i<n;i++ {for nums[i]>=1&&nums[i]<=n&&nums[nums[i]-1]!=nums[i] {j:=nums[i]-1;nums[i],nums[j]=nums[j],nums[i]}
 trace("把当前可归位数字送回对应下标",map[string]any{"array":nums,"active":[]int{i}})
}
for i,v:=range nums {if v!=i+1 {return i+1}};return n+1''',
[(([3,4,-1,1],),2,'中间缺口'),(([1,2,0],),3,'前缀完整'),(([7,8,9,11,12],),1,'缺1'),(([1,1],),2,'重复'),(([],),1,'空数组'),(([2,1],),3,'全覆盖')],('O(n)','O(1)','每次有效交换使至少一个数归位，因此交换总数线性。'),'hard',constraints=['nums长度0到10000，元素为32位有符号整数；允许修改数组。'])
add(42,'trapping-rain-water','接雨水','Trapping Rain Water','two-pointers',[('height','[]int')],'int',
'给出宽度都为1的非负柱子高度，计算下雨后各柱子之间可以积存的总水量。',
('每个凹槽能装多高的水，取决于左右最高挡板中较矮的一块。','从两侧维护已知最高挡板，较低的一侧已经能确定水量。','两指针外侧的积水已经结算，内部仍待更高挡板决定。',['建立边界：两端指针和各自最高墙从两侧推进。','结算较低侧：短侧最高墙减当前柱高就是该格水量。','向内推进：更新最高墙并持续累加。'],['这里是多格凹槽积水，与选两墙最大容器不是同一题。','水量不能为负，先更新侧边最高墙。'],'为什么较低的左最高墙可以结算左格？','右侧已有不低于它的挡板，水位上限由左侧决定',['右边柱子从来不重要','因为左边位置总更低']),
'''l,r:=0,len(height)-1;leftMax,rightMax,total:=0,0,0
for l<=r {leftMax=max(leftMax,height[l]);rightMax=max(rightMax,height[r]);added:=0
 if leftMax<=rightMax {added=leftMax-height[l];total+=added;l++} else {added=rightMax-height[r];total+=added;r--}
 trace("短侧挡板足够确定一格积水",map[string]any{"array":height,"pointers":map[string]int{"left":l,"right":r},"variables":map[string]any{"leftMax":leftMax,"rightMax":rightMax,"added":added,"water":total}})
}
return total''',
[(([0,1,0,2,1,0,1,3,2,1,2,1],),6,'多凹槽'),(([4,2,0,3,2,5],),9,'两侧挡板'),(([],),0,'空数组'),(([1,2,3],),0,'单调上升'),(([3,0,3],),3,'一个凹槽')],('O(n)','O(1)','每轮只推进一个端点，总共处理n格。'),'hard',constraints=['height长度0到10000，柱高0到100000。'])
add(48,'rotate-image','旋转图像','Rotate Image','array',[('matrix','[][]int')],'[][]int',
'将n×n矩阵顺时针旋转90度，修改并返回矩阵。位置(row,col)应变为(col,n-1-row)。空矩阵返回空矩阵。',
('把透明方格纸先沿主对角线翻面，再把每一行左右翻过来。','转置交换行列，逐行反转把上下方向转换为顺时针。','转置完成后元素在(col,row)，反转后到(col,n-1-row)。',['主对角线转置：只交换上三角与下三角对应位置。','逐行反转：每行两端向中间交换。','返回矩阵：所有元素完成顺时针映射。'],['转置时交换整个矩阵会交换两次而恢复原状。'],'为什么转置只处理对角线一侧？','每一对位置只应交换一次',['对角线另一侧没有数据','矩阵下半部分不能修改']),
'''n:=len(matrix)
for r:=0;r<n;r++ {for c:=r+1;c<n;c++ {matrix[r][c],matrix[c][r]=matrix[c][r],matrix[r][c]}
 trace("沿主对角线完成一行转置",map[string]any{"matrix":matrix,"variables":map[string]any{"row":r}})
}
for r:=0;r<n;r++ {for l,h:=0,n-1;l<h;l,h=l+1,h-1 {matrix[r][l],matrix[r][h]=matrix[r][h],matrix[r][l]}
 trace("左右反转这一行，完成顺时针方向",map[string]any{"matrix":matrix,"variables":map[string]any{"row":r}})
}
return matrix''',
[(([ [1,2,3],[4,5,6],[7,8,9] ],),[[7,4,1],[8,5,2],[9,6,3]],'三阶矩阵'),(([[1,2],[3,4]],),[[3,1],[4,2]],'二阶'),(([[9]],),[[9]],'单元素'),(([],),[],'空矩阵'),(([[0,-1],[-2,-3]],),[[-2,0],[-3,-1]],'负数和零')],('O(n²)','O(1)','每个格子参与常数次交换，原地操作。'),visual='matrix',constraints=['matrix是方阵，阶数0到100，元素绝对值不超过1000000。'])
add(54,'spiral-matrix','螺旋矩阵','Spiral Matrix','array',[('matrix','[][]int')],'[]int',
'按顺时针螺旋顺序读取矩形矩阵，起点是左上角，依次向右、下、左、上。空矩阵返回空数组。',
('沿院墙走一圈后，墙向内缩一层，再走里面的一圈。','用上下左右四条边界表示未读区域，走完一条边就收缩对应边界。','边界外的格子已且仅已读取一次，内部还未读取。',['读上和右：分别收缩上边界与右边界。','检查剩余：若仍有行和列，再读下边与左边。','缩小一圈：重复直到边界相交。'],['只剩一行或一列时，不能重复读取反向边。'],'为什么读下边前重新检查top<=bottom？','上边读取可能已消耗最后一行',['为了比较矩阵数值','因为每行长度都不同']),
'''out:=[]int{};if len(matrix)==0||len(matrix[0])==0 {trace("没有可读格子",map[string]any{"result":out});return out};top,bottom,left,right:=0,len(matrix)-1,0,len(matrix[0])-1
for top<=bottom&&left<=right {for c:=left;c<=right;c++ {out=append(out,matrix[top][c])};top++;for r:=top;r<=bottom;r++ {out=append(out,matrix[r][right])};right--
 if top<=bottom {for c:=right;c>=left;c-- {out=append(out,matrix[bottom][c])};bottom--};if left<=right {for r:=bottom;r>=top;r-- {out=append(out,matrix[r][left])};left++}
 trace("读完外圈，四条边界向内收缩",map[string]any{"matrix":matrix,"path":out,"variables":map[string]any{"top":top,"bottom":bottom,"left":left,"right":right}})
}
return out''',
[(([ [1,2,3],[4,5,6],[7,8,9] ],),[1,2,3,6,9,8,7,4,5],'三阶'),(([[1,2,3,4],[5,6,7,8]],),[1,2,3,4,8,7,6,5],'矩形'),(([[1,2,3]],),[1,2,3],'单行'),(([[1],[2],[3]],),[1,2,3],'单列'),(([],),[],'空矩阵')],('O(mn)','O(1)，不计输出','每格读取一次，只有四个边界变量。'),visual='matrix',constraints=['matrix为矩形，最多100行100列，可为空。'])
add(59,'spiral-matrix-ii','螺旋矩阵 II','Spiral Matrix II','array',[('n','int')],'[][]int',
'生成n×n矩阵，把1到n²按顺时针螺旋顺序写入，起点是左上角。n为0时返回空矩阵。',
('沿一圈圈收缩的跑道给每块地砖编号，外圈编完再走内圈。','四条边界限制尚未填写的区域，每填完一条边就收缩。','value是下一个待写数字，边界外已经按螺旋顺序填写。',['创建方格：准备n行n列。','沿四边填写：上、右、下、左依次推进数字。','缩小未填区域：重复直到边界用尽。'],['中心只有一格时不能写多次。'],'如何保证不会覆盖中心格？','每读写一条边后更新边界，再检查剩余区域',['从2开始编号','忽略最后一圈']),
'''a:=make([][]int,n);for i:=range a {a[i]=make([]int,n)};top,bottom,left,right,v:=0,n-1,0,n-1,1
for top<=bottom&&left<=right {for c:=left;c<=right;c++ {a[top][c]=v;v++};top++;for r:=top;r<=bottom;r++ {a[r][right]=v;v++};right--;if top<=bottom {for c:=right;c>=left;c-- {a[bottom][c]=v;v++};bottom--};if left<=right {for r:=bottom;r>=top;r-- {a[r][left]=v;v++};left++}
 trace("完成一圈编号并收缩边界",map[string]any{"matrix":a,"variables":map[string]any{"next":v,"top":top,"bottom":bottom,"left":left,"right":right}})
}
return a''',
[((3,),[[1,2,3],[8,9,4],[7,6,5]],'奇数阶'),((2,),[[1,2],[4,3]],'偶数阶'),((1,),[[1]],'单格'),((0,),[],'空阵'),((4,),[[1,2,3,4],[12,13,14,5],[11,16,15,6],[10,9,8,7]],'双层')],('O(n²)','O(n²)','生成n²个输出格；除结果之外只保存四边界。'),visual='matrix',constraints=['0 <= n <= 100。'])
add(73,'set-matrix-zeroes','矩阵置零','Set Matrix Zeroes','array',[('matrix','[][]int')],'[][]int',
'如果矩阵某格原本为0，把该格所在整行和整列置0。必须根据修改前的0决定影响范围，原地修改并返回矩阵。',
('发现某个房间报警，就给它所在整行整列挂标记，但不能让新挂的标记继续触发报警。','用第一行和第一列充当标记表，另存两者原本是否含0。','标记阶段只记录原始0的影响，执行阶段才修改内部值。',['保存边界状态：记第一行、第一列是否原本含0。','在边界做标记：内部零把对应首行首列置0。','按标记清零：先内部，最后处理首行首列。'],['发现0立即把整行列改0，会把新零误当原始零继续扩散。'],'为什么第一行第一列要最后处理？','它们还保存着其他行列的清零标记',['它们不属于矩阵','它们总是非零']),
'''if len(matrix)==0||len(matrix[0])==0 {trace("空矩阵无需修改",map[string]any{"matrix":matrix});return matrix};m,n:=len(matrix),len(matrix[0]);rowZero,colZero:=false,false
for c:=0;c<n;c++ {if matrix[0][c]==0 {rowZero=true}};for r:=0;r<m;r++ {if matrix[r][0]==0 {colZero=true}}
for r:=1;r<m;r++ {for c:=1;c<n;c++ {if matrix[r][c]==0 {matrix[r][0]=0;matrix[0][c]=0}}}
trace("用第一行与第一列记录原始零的影响",map[string]any{"matrix":matrix,"variables":map[string]any{"firstRow":rowZero,"firstColumn":colZero}})
for r:=1;r<m;r++ {for c:=1;c<n;c++ {if matrix[r][0]==0||matrix[0][c]==0 {matrix[r][c]=0}}}
if rowZero {for c:=0;c<n;c++ {matrix[0][c]=0}};if colZero {for r:=0;r<m;r++ {matrix[r][0]=0}}
trace("按标记完成清零",map[string]any{"matrix":matrix})
return matrix''',
[(([[1,1,1],[1,0,1],[1,1,1]],),[[1,0,1],[0,0,0],[1,0,1]],'内部零'),(([[0,1,2],[3,4,5]],),[[0,0,0],[0,4,5]],'左上零'),(([[1,2],[3,4]],),[[1,2],[3,4]],'无零'),(([[1,0,3]],),[[0,0,0]],'单行'),(([],),[],'空矩阵')],('O(mn)','O(1)','常数轮扫描，首行首列复用为标记。'),visual='matrix',constraints=['matrix为矩形，最多100×100，可为空。'])
add(75,'sort-colors','颜色分类','Sort Colors','two-pointers',[('nums','[]int')],'[]int',
'nums仅含0、1、2，原地将其排成所有0、所有1、所有2的顺序并返回数组。不能直接调用排序库。',
('把三种球分到左、中、右三个区，扫描到右区球时先送右边，换回来的球还得再看。','维护零区末端、扫描位置、二区起点，未知区不断缩小。','[0,low)为0，[low,mid)为1，(high,n)为2。',['遇到0：和low交换，low和mid一起右移。','遇到1：已经属于中区，只推进mid。','遇到2：和high交换并缩小右区，不立刻推进mid。'],['交换2后新换来的值还未分类，不能直接mid++。'],'把2交换到右端后为什么停在原mid？','换回来的元素尚未检查',['右端总是0','扫描必须从头重启']),
'''low,mid,high:=0,0,len(nums)-1
for mid<=high {if nums[mid]==0 {nums[low],nums[mid]=nums[mid],nums[low];low++;mid++} else if nums[mid]==1 {mid++} else {nums[mid],nums[high]=nums[high],nums[mid];high--}
 trace("缩小未知区，保持三色分区",map[string]any{"array":nums,"pointers":map[string]int{"low":low,"scan":mid,"high":high}})
}
return nums''',
[(([2,0,2,1,1,0],),[0,0,1,1,2,2],'混合'),(([2,0,1],),[0,1,2],'三色各一'),(([],),[],'空数组'),(([2,2,2],),[2,2,2],'全部2'),(([0,1,2],),[0,1,2],'已有序')],('O(n)','O(1)','每步缩小未知区，最多n轮分类。'),constraints=['nums长度0到10000，每项只能为0、1、2。'])
add(80,'remove-duplicates-ii','删除有序数组中的重复项 II','Remove Duplicates from Sorted Array II','two-pointers',[('nums','[]int')],'[]int',
'非递减数组中每个不同数字最多保留两次，原地压缩并返回有效前缀。站内直接返回前缀数组，与原题返回长度的合同等价。',
('每种票最多留两张，已经留下的倒数第二张能告诉你当前票是否超额。','写入前与已保留的倒数第二个值比较，不相等才可加入。','nums[:write]有序，并且每个值最多出现两次。',['前两项直接保留：不足两项时不会超额。','比较倒数第二项：当前值不同才写入。','返回有效前缀：后面遗留值不属于答案。'],['比较nums[i-2]会看原始位置，正确应比较nums[write-2]。'],'为什么比较已保留的倒数第二个值？','若与当前值相同，已经保留了至少两个该值',['它总是最小值','它记录原始数组长度']),
'''write:=0
for read:=0;read<len(nums);read++ {if write<2||nums[read]!=nums[write-2] {nums[write]=nums[read];write++}
 trace("只保留每个值的前两次出现",map[string]any{"array":nums,"pointers":map[string]int{"read":read,"write":write-1},"variables":map[string]any{"length":write}})
}
return nums[:write]''',
[(([1,1,1,2,2,3],),[1,1,2,2,3],'重复三次'),(([0,0,1,1,1,1,2,3,3],),[0,0,1,1,2,3,3],'多个重复段'),(([],),[],'空数组'),(([1],),[1],'单元素'),(([2,2,2,2],),[2,2],'全相同')],('O(n)','O(1)','每个元素读一次，写指针永不超过读指针。'),constraints=['nums非递减，长度0到10000。','返回保留前缀数组，不返回长度整数。'])
add(128,'longest-consecutive-sequence','最长连续序列','Longest Consecutive Sequence','array',[('nums','[]int')],'int',
'返回数组中可组成的最长连续整数序列长度，不要求在原数组中连续出现。重复元素不增加长度，要求平均线性时间。',
('把散落的门牌放进集合，只从没有前一号邻居的街头开始往后走。','只有x-1不存在时才从x展开，避免从连续段内部反复遍历。','每个连续段只有最小值能触发展开，因此每个不同值只被扫描常数次。',['建立集合：去掉重复值并支持快速查询。','识别段首：没有前驱x-1才开始扩展。','向后连续计数：找到首个缺失值，更新最长长度。'],['如果从每个数都展开，长连续段会导致平方复杂度。'],'为什么只从没有前驱的数开始？','每个连续段只遍历一次',['段首一定出现在数组第一个位置','集合只能查询最小值']),
'''set:=map[int]bool{};for _,v:=range nums {set[v]=true};best:=0;starts:=map[int]bool{}
for _,x:=range nums {if starts[x]||set[x-1] {continue};starts[x]=true;length:=0;for set[x+length] {length++};best=max(best,length)
 trace("从没有前驱的段首扩展完整连续段",map[string]any{"array":nums,"variables":map[string]any{"start":x,"length":length,"best":best}})
}
return best''',
[(([100,4,200,1,3,2],),4,'散乱连续段'),(([0,3,7,2,5,8,4,6,0,1],),9,'含重复'),(([],),0,'空数组'),(([1,1,1],),1,'全重复'),(([-2,-1,0,5],),3,'负数连续')],('平均O(n)','O(n)','集合查询平均常数，每个连续段只从唯一段首展开。'),constraints=['nums长度0到10000，元素绝对值不超过1000000。'])
add(189,'rotate-array','轮转数组','Rotate Array','two-pointers',[('nums','[]int'),('k','int')],'[]int',
'把数组向右轮转k步并返回数组，k非负。末尾元素绕回开头，允许原地修改。',
('把一排卡片的最后k张搬到最前面，三次翻转可以保持两段内部原来的顺序。','先整体反转，再分别反转前k张和剩余部分。','整体翻转让两段交换位置，局部翻转恢复每段内部顺序。',['归一化步数：k对长度取模。','整体反转：交换整排两端。','恢复两段：分别反转[0,k)与[k,n)。'],['空数组时不能对长度0取模。','k可能远大于数组长度。'],'为什么需要后两次局部反转？','整体反转也颠倒了每段内部顺序',['为了再次交换两段位置','因为所有元素都相同']),
'''if len(nums)==0 {trace("空数组无需轮转",map[string]any{"array":nums});return nums};k%=len(nums)
reverse:=func(l,r int){for l<r {nums[l],nums[r]=nums[r],nums[l];l++;r--}}
reverse(0,len(nums)-1)
trace("整体反转，让末段移到前面",map[string]any{"array":nums,"variables":map[string]any{"k":k}})
reverse(0,k-1);reverse(k,len(nums)-1)
trace("分别恢复两段内部顺序",map[string]any{"array":nums})
return nums''',
[(([1,2,3,4,5,6,7],3),[5,6,7,1,2,3,4],'正常轮转'),(([-1,-100,3,99],2),[3,99,-1,-100],'负数'),(([],4),[],'空数组'),(([1,2],5),[2,1],'步数取模'),(([1,2,3],0),[1,2,3],'零步')],('O(n)','O(1)','三次反转总共线性次交换。'),constraints=['nums长度0到10000，k在0到1000000000之间。'])
add(238,'product-except-self','除自身以外数组的乘积','Product of Array Except Self','prefix-sum',[('nums','[]int')],'[]int',
'返回每个位置以外所有元素的乘积，不使用除法。输入可能含零和负数，要求线性时间。空数组返回空，单元素返回[1]。',
('每个人的礼物总数来自左边所有人的贡献乘右边所有人的贡献，自己不参与。','先把左侧前缀乘积写入答案，再用一个右侧累积值补上后缀乘积。','第一轮out[i]不含nums[i]且只含左侧，第二轮再乘上不含自身的右侧。',['存左积：从左向右记录当前位置之前的乘积。','补右积：从右向左乘上当前位置之后的乘积。','直接输出：零无需特殊除法分支。'],['不能先乘上nums[i]再写答案，会包含自身。'],'为什么该方法能处理两个零？','前缀或后缀自然包含其他零，答案因此归零',['忽略所有零即可','零必须替换成1']),
'''out:=make([]int,len(nums));left:=1
for i:=0;i<len(nums);i++ {out[i]=left;left*=nums[i]
 trace("先保存当前位置左边的乘积",map[string]any{"array":nums,"auxiliary":out,"active":[]int{i},"variables":map[string]any{"prefix":left}})
}
right:=1;for i:=len(nums)-1;i>=0;i-- {out[i]*=right;right*=nums[i]
 trace("再乘上当前位置右边的乘积",map[string]any{"array":nums,"auxiliary":out,"active":[]int{i},"variables":map[string]any{"suffix":right}})
};return out''',
[(([1,2,3,4],),[24,12,8,6],'普通乘积'),(([-1,1,0,-3,3],),[0,0,9,0,0],'单零'),(([0,0,2],),[0,0,0],'两个零'),(([],),[],'空数组'),(([5],),[1],'单元素空积')],('O(n)','O(1)，不计输出','两轮扫描，只有左右累积值；输出数组不算额外辅助空间。'),constraints=['nums长度0到10000，所有前缀、后缀及答案乘积可用32位有符号整数表示。'])
add(289,'game-of-life','生命游戏','Game of Life','array',[('board','[][]int')],'[][]int',
'按生命游戏规则同时更新一次矩阵：活细胞周围有2或3个活邻居则存活；死细胞恰有3个活邻居则复活；其余变死。每格仅0或1。',
('所有房间同一时刻投票更新状态，不能让已经公布的新状态影响邻居的旧票。','用最低位保存旧状态，第二位暂存新状态，最后统一右移提交。','计算任何邻居时只读取最低位，因此始终读取同一代。',['统计八邻居：越界位置视为死。','暂存下一代：满足规则时把第二位置1。','同时提交：全部格子右移一位。'],['直接覆盖0和1会让后面的格子看到新旧混合状态。'],'为什么用第二位存新状态？','保留最低位旧状态，确保所有格子同时更新',['为了把细胞数翻倍','规则只允许数到2']),
'''if len(board)==0||len(board[0])==0 {trace("没有细胞需要更新",map[string]any{"matrix":board});return board};m,n:=len(board),len(board[0])
for r:=0;r<m;r++ {for c:=0;c<n;c++ {neighbors:=0;for dr:=-1;dr<=1;dr++ {for dc:=-1;dc<=1;dc++ {rr,cc:=r+dr,c+dc;if (dr!=0||dc!=0)&&rr>=0&&rr<m&&cc>=0&&cc<n {neighbors+=board[rr][cc]&1}}};if neighbors==3||(board[r][c]&1==1&&neighbors==2) {board[r][c]|=2}
 trace("最低位仍是旧状态，第二位保存下一代",map[string]any{"matrix":board,"cell":[]int{r,c},"variables":map[string]any{"liveNeighbors":neighbors}})
}}
for r:=0;r<m;r++ {for c:=0;c<n;c++ {board[r][c]>>=1}};return board''',
[(([[0,0,0],[1,1,1],[0,0,0]],),[[0,1,0],[0,1,0],[0,1,0]],'振荡器'),(([[1,1],[1,1]],),[[1,1],[1,1]],'稳定方块'),(([[1]],),[[0]],'孤立细胞'),(([[0]],),[[0]],'死细胞'),(([],),[],'空棋盘')],('O(mn)','O(1)','每格只看固定八邻居，原矩阵两位同时存放新旧状态。'),visual='matrix',constraints=['board是0/1矩形矩阵，最多100×100，可为空。','动画中临时值2表示死转活，3表示活且下一代仍活；最终仅0或1。'])
write()
