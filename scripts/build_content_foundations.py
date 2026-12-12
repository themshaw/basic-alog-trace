"""Author-owned curriculum data. Regenerate only these seven foundation topics."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
PROBLEMS = []
COUNTS = {}
BASE = {'array':20,'two-pointers':40,'prefix-sum':60,'sliding-window':70,'binary-search':2,'linked-list':90,'stack':110}

def L(story, intuition, invariant, steps, pitfalls, question, correct, wrong1, wrong2, explanation):
    return dict(story=story, intuition=intuition, invariant=invariant,
        walkthrough=[{'title':f'第{i+1}步 · {s.split("：")[0]}','text':s.split('：',1)[-1]} for i,s in enumerate(steps.split('|'))],
        hints=[steps.split('|')[0].split('：',1)[-1], intuition], pitfalls=pitfalls.split('|'),
        quiz={'question':question,'options':[correct,wrong1,wrong2],'answer':0,'explanation':explanation})

def P(number, slug, title, english, topic, params, ret, description, constraints, lesson, code, cases, complexity, difficulty='easy', visual=None, judge='exact'):
    COUNTS[topic]=COUNTS.get(topic,0)+1
    parameters=[{'name':a,'goType':b} for a,b in params]
    signature=f'func {slug_to_func(slug)}('+', '.join(a+' '+b for a,b in params)+') '+ret
    initial='map[string]any{"variables": map[string]any{'+', '.join('"'+a+'": '+a for a,b in params if b not in ('*ListNode','*TreeNode'))+'}}'
    a,b=params[0]
    if b=='[]int' or b=='[]string': initial='map[string]any{"array": '+a+'}'
    elif b=='[][]int': initial='map[string]any{"matrix": '+a+'}'
    elif b=='string': initial='map[string]any{"array": strings.Split('+a+', "")}'
    elif b=='*ListNode': initial='map[string]any{"array": listValues('+a+')}'
    # Keep loop indices meaningful after trace lines are removed.
    code=re.sub(r'for (\w+),\s*(\w+)\s*:=\s*range (\w+) \{', lambda m: m[0] if m[1]=='_' else 'for '+m[1]+':=range '+m[3]+' {\n    '+m[2]+':='+m[3]+'['+m[1]+']\n', code)
    body=[]
    for line in code.strip().splitlines():
        m=re.match(r'^(\s*)return (.+)$',line)
        if m:
            indent, expr=m.groups()
            # Return expressions in this authored set are side-effect free. Keeping
            # instrumentation on its own line leaves an idiomatic plain Go return.
            state='map[string]any{"result": '+expr+'}'
            if ret=='*ListNode': state='map[string]any{"array": listValues('+expr+'), "result": listValues('+expr+')}'
            body += [indent+'trace("完成：得到本题结果", '+state+')',indent+'return '+expr]
        else: body.append(line)
    ref=signature+' {\n    trace("初始：读取输入，建立要维护的状态", '+initial+')\n'+'\n'.join('    '+line for line in body)+'\n}'
    if any(b=='*ListNode' for a,b in params):
        # Result traces contain values rather than linked pointers, including destructive algorithms.
        ref+='\n\nfunc listValues(node *ListNode) []int {\n    out := []int{}\n    for node != nil {\n        out = append(out, node.Val)\n        node = node.Next\n    }\n    return out\n}'
    zero={'int':'0','int64':'0','bool':'false','string':'""','[]int':'[]int{}','[][]int':'[][]int{}','[]string':'[]string{}','*ListNode':'nil','float64':'0'}[ret]
    quiz=lesson['quiz']; shift=number%3; quiz['options']=quiz['options'][shift:]+quiz['options'][:shift]; quiz['answer']=(-shift)%3
    tests=[{'input':dict(zip([x[0] for x in params],values)), 'expected':expected, 'name':name} for values,expected,name in cases]
    p=dict(id=slug,number=number,title=title,englishTitle=english,topic=topic,difficulty=difficulty,order=1 if number==704 else BASE[topic]+COUNTS[topic],minutes=15 if difficulty=='easy' else 25,
      description=description,constraints=constraints,**lesson,complexity={'time':complexity[0],'space':complexity[1],'explanation':complexity[2]},
      functionName=slug_to_func(slug),parameters=parameters,returnType=ret,judgeMode=judge,starterCode=signature+' {\n    // 从题意出发，先说清每个变量代表什么。\n    return '+zero+'\n}',referenceCode=ref,
      visualization=visual or ('linked-list' if topic=='linked-list' else 'stack' if topic=='stack' else 'array'),defaultInput=tests[0]['input'],tests=tests)
    PROBLEMS.append(p)

def slug_to_func(slug):
    parts=slug.split('-'); return parts[0]+''.join(x.title() for x in parts[1:])

P(704,'binary-search','二分查找','Binary Search','binary-search',[('nums','[]int'),('target','int')],'int',
'在严格递增的整数数组中找 target，找到返回从 0 开始的下标，否则返回 -1。把目标与中间值比较，每次都要说明为什么能排除半边。',
['nums 严格递增，可为空；长度不超过 10000','整数在 -1000000 到 1000000 之间'],
L('你在按号码排好的储物柜里找一张卡，不需要把每扇门都打开。','中间号码太小，左半边只会更小；中间号码太大，右半边只会更大。被排除的位置没有一个可能是答案。','若目标存在且尚未找到，它一定还在闭区间 [left, right] 内。','圈定范围：left=0，right=len(nums)-1，空区间表示无候选。|比较中点：mid=left+(right-left)/2；先判断相等。|排除并收缩：较小时 left=mid+1，较大时 right=mid-1；候选严格减少。','把 mid 留在边界内，可能导致死循环。|left<=right 才能检查最后一个候选；不要写成 left<right。','中间值小于目标，为什么可以跳过 mid 及其左边？','有序性保证那里所有值都小于目标','因为目标落在右半边的概率更高','只能排除mid，左侧仍需逐个检查','严格递增把一次比较扩大成一整段的排除依据。'),
'''left, right := 0, len(nums)-1
for left <= right {
    mid := left + (right-left)/2
    trace(fmt.Sprintf("检查中点 %d：值为 %d", mid, nums[mid]), map[string]any{"array": nums, "pointers": map[string]int{"left":left,"mid":mid,"right":right}, "active": []int{mid}, "variables":map[string]any{"target":target}})
    if nums[mid] == target {
        return mid
    }
    if nums[mid] < target {
        left = mid+1
        trace(fmt.Sprintf("中点值%d小于目标%d：中点及左边只会更小，因此left移到%d",nums[mid],target,left),map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right,"mid":mid}})
    } else {
        right = mid-1
        trace(fmt.Sprintf("中点值%d大于目标%d：中点及右边只会更大，因此right移到%d",nums[mid],target,right),map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right,"mid":mid}})
    }
}
return -1''',
[(([2,5,8,12,17],12),3,'命中右半边'),(([],7),-1,'空数组'),(([4],4),0,'单个命中'),(([1,3,7],5),-1,'落在间隙'),(([1,3,7],1),0,'左端点')],('O(log n)','O(1)','每轮至少排除约一半候选；只存三个下标。'))

P(35,'search-insert','搜索插入位置','Search Insert Position','binary-search',[('nums','[]int'),('target','int')],'int',
'在严格递增数组中，返回 target 已有的下标；如果不存在，返回插入后仍保持递增的下标。结果可以等于数组长度。',['nums 严格递增，允许为空'],
L('给按身高排队的人找站位，要找第一位不比新人矮的人。','把问题统一为找第一个大于等于 target 的位置，存在与插入就不必分开讨论。','[0,left) 都小于 target；[right,n) 都大于等于 target。','使用半开区间：候选是 [left,right)，初始 right=n。|收缩边界：中点较小就丢弃它及左侧；否则中点仍可能是第一个，保留到右边界。|读取位置：left==right 时，两种区域的分界就是插入点。','这里 right 是不包含的边界，不能套用闭区间的 right=mid-1。|答案 n 是合法插入位置，不能据此访问 nums[n]。','所有元素都小于 target 时返回什么？','len(nums)','-1','len(nums)-1','新元素需要追加到末尾，插入下标等于原长度。'),
'''left,right := 0,len(nums)
for left<right {
    mid:=left+(right-left)/2
    if nums[mid]<target { left=mid+1 } else { right=mid }
    trace("保留第一个不小于目标的位置", map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right,"mid":mid},"variables":map[string]any{"target":target}})
}
return left''', [(([1,4,8],5),2,'插在中间'),(([],3),0,'空数组'),(([2,6],9),2,'追加'),(([2,6],1),0,'最前'),(([2,6],6),1,'已有值')],('O(log n)','O(1)','每轮缩小候选区间，边界数量固定。'))

P(69,'sqrt-integer','整数平方根','Sqrt(x)','binary-search',[('x','int')],'int','给定非负整数 x，返回平方根的整数部分，即最大的整数 a，使 a*a<=x。',['0 <= x <= 2147483647'],
L('你用 x 块方砖拼正方形，多余的砖可留下，但不能少砖。','边长越大需要的砖越多；可行边长形成连续前缀，可以二分最后一个可行值。','answer 已经可行；还可能更大的答案只会在 [left,right]。','设定候选：从 1 到 x 搜索，x=0 自然返回 0。|验证边长：用 mid<=x/mid 避免平方乘法溢出。|寻找更大：可行就记录 mid 并向右，不可行就向左。','直接计算 mid*mid 在窄整数环境可能溢出。|找到可行值不能马上返回，后面可能还有更大可行边长。','为什么用 mid<=x/mid？','比较等价且避免 mid*mid 溢出','为了把结果向上取整','因为除法比二分快','mid 为正时两种判断等价，除法不需要产生可能过大的平方。'),
'''left,right,answer := 1,x,0
for left<=right {
    mid:=left+(right-left)/2
    if mid<=x/mid { answer=mid;left=mid+1 } else { right=mid-1 }
    trace("按需要的砖数保留可行边界",map[string]any{"variables":map[string]any{"left":left,"right":right,"mid":mid,"best":answer,"x":x}})
}
return answer''', [((15,),3,'非完全平方'),((0,),0,'零'),((1,),1,'一'),((81,),9,'完全平方'),((2147483647,),46340,'大整数')],('O(log x)','O(1)','候选边长逐次减半，仅维护边界与最佳值。'))

P(367,'perfect-square','有效的完全平方数','Valid Perfect Square','binary-search',[('num','int')],'bool','判断非负整数 num 是否恰好等于某个整数的平方。',['0 <= num <= 2147483647'],
L('方砖必须一块不剩，铺成长宽相同的地面。','平方随非负边长增加，因此比较一次就知道该尝试更短还是更长的边。','如果存在整数平方根，它始终在尚未排除的闭区间里。','处理零：零块砖对应边长零。|比较平方：使用 int64 保存乘法结果。|收缩候选：平方过小向右，过大向左，恰好相等返回真。','返回近似平方根不等于判断完全平方。|乘法先转为 int64，再相乘，避免窄类型先溢出。','num=15 的结果是什么？','false','true，因为接近16','true，因为整数平方根为3','必须恰好相等，接近某个平方数不能算成功。'),
'''left,right := int64(0),int64(num)
for left<=right {
    mid:=left+(right-left)/2
    square:=mid*mid
    trace("比较候选边长的平方",map[string]any{"variables":map[string]any{"left":left,"right":right,"mid":mid,"square":square,"num":num}})
    if square==int64(num) {
        return true
    }
    if square<int64(num) {left=mid+1} else {right=mid-1}
}
return false''', [((25,),True,'完整方形'),((0,),True,'零'),((15,),False,'差一块'),((2147395600,),True,'大平方')],('O(log num)','O(1)','候选边长减半，不创建额外集合。'))

P(34,'search-range','查找元素的起止位置','Find First and Last Position of Element in Sorted Array','binary-search',[('nums','[]int'),('target','int')],'[]int','数组非递减，可有重复。返回 target 首次和最后出现的下标；不存在时返回 [-1,-1]。',['nums 非递减，允许空数组'],
L('同一个姓氏的人在通讯录中连成一段，找到一个还不够，还要圈出整段。','先找第一个 >=target 的位置，再找第一个 >target 的位置；后者减一就是右端。','每次边界搜索都把不满足条件的前缀与满足条件的后缀分开。','定位左端：按 >=target 的单调条件搜索。|检查存在：左端越界或值不等说明没有目标。|定位右端：按 >target 搜索，第一个更大位置的前一位是最后出现位置。','普通二分命中后返回只能得到某一个位置。|目标不存在时不能把插入点当成左端。','右端为何用第一个 >target 的位置减一？','它前面紧邻的元素才是最后一个 target','因为下标从1开始','因为数组一定有重复','等于目标的整段在第一个更大元素之前结束。'),
'''bound:=func(strict bool) int {
    left,right:=0,len(nums)
    for left<right {
        mid:=left+(right-left)/2
        if nums[mid]<target || (strict && nums[mid]==target) {left=mid+1} else {right=mid}
        trace("按当前边界条件分割数组",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"strictGreater":strict}})
    }
    return left
}
first:=bound(false)
if first==len(nums) || nums[first]!=target {
    return []int{-1,-1}
}
last:=bound(true)-1
return []int{first,last}''', [(([1,3,3,3,8],3),[1,3],'重复段'),(([],2),[-1,-1],'空数组'),(([2,2],2),[0,1],'全相同'),(([1,4,7],3),[-1,-1],'不存在')],('O(log n)','O(1)','执行两次边界二分，常数倍不改变复杂度。'),'medium')

P(33,'search-rotated','搜索旋转排序数组','Search in Rotated Sorted Array','binary-search',[('nums','[]int'),('target','int')],'int','互异的升序数组在某处分成两段并交换位置。返回目标下标，若不存在返回 -1。',['nums 元素互异，来自升序数组的一次旋转，允许空数组'],
L('号码牌原本有序，队伍前半段转到了队尾；虽然整体有断点，但总有半段仍有序。','先识别有序的半边，再看目标是否落在这半边的值域里；只有有序半边能可靠排除。','目标若存在，总在 [left,right]，且该区间至多包含一个断点。','检查中点：相等立即找到。|识别有序半边：nums[left]<=nums[mid] 说明左半段有序，否则右半段有序。|按值域决定：目标落在有序段里就保留该段，否则保留另一段。','不能仅凭 nums[mid]<target 就往右，跨断点时不成立。|此解法依赖元素互异，重复值会破坏半边判断。','为什么每轮至少有一半有序？','区间至多有一个旋转断点','数组所有相邻值都递增','中点一定是最小值','唯一断点不可能同时破坏中点左右两个半区。'),
'''left,right:=0,len(nums)-1
for left<=right {
    mid:=left+(right-left)/2
    trace("识别中点哪一侧仍有序",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"mid":mid,"right":right},"variables":map[string]any{"target":target}})
    if nums[mid]==target {
        return mid
    }
    if nums[left]<=nums[mid] {
        if nums[left]<=target && target<nums[mid] {right=mid-1} else {left=mid+1}
    } else {
        if nums[mid]<target && target<=nums[right] {left=mid+1} else {right=mid-1}
    }
}
return -1''',[(([6,8,10,1,3],1),3,'跨断点'),(([],1),-1,'空数组'),(([4],4),0,'单个'),(([4,5,1,2],3),-1,'目标缺失')],('O(log n)','O(1)','每轮排除一半候选；没有复制子数组。'),'medium')

P(153,'minimum-rotated','寻找旋转数组的最小值','Find Minimum in Rotated Sorted Array','binary-search',[('nums','[]int')],'int','非空、元素互异的升序数组经过旋转，求最小元素的值。',['1 <= len(nums) <= 10000；元素互异'],
L('在绕回起点的编号环上找最小号码，右端号码告诉你断点在哪一边。','中点大于右端，说明下降断点在右侧；否则中点到右端有序，最小值在中点或更左。','最小值的位置总留在闭区间 [left,right] 内。','保留一个候选：循环条件用 left<right。|比较右端：nums[mid]>nums[right] 时最小值在 mid 右边。|保留中点：否则 right=mid，因为 mid 本身可能就是最小值。','right=mid-1 可能把最小值丢掉。|返回的是 nums[left] 的值，不是下标。','nums[mid]<nums[right] 时为何保留 mid？','mid 可能就是最小元素','mid 一定不是最小元素','右端一定最小','右半段有序只能说明更右不会比 mid 小，不能排除 mid。'),
'''left,right:=0,len(nums)-1
for left<right {
    mid:=left+(right-left)/2
    if nums[mid]>nums[right] {left=mid+1} else {right=mid}
    trace("保留可能含最小值的区间",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"mid":mid,"right":right}})
}
return nums[left]''',[(([5,7,1,2,3],),1,'中间断点'),(([1,2,4],),1,'未旋转'),(([9],),9,'单元素'),(([2,1],),1,'两个元素')],('O(log n)','O(1)','候选区间减半，最后剩一个位置。'),'medium')

P(162,'find-peak','寻找峰值','Find Peak Element','binary-search',[('nums','[]int')],'int','返回任意一个严格大于相邻元素的峰值下标，边界外视作负无穷。可能存在多个峰，返回其中任意一个合法峰值下标都正确；相邻元素保证不相等。',['nums 非空，相邻元素不相等；返回任意合法峰值下标'],
L('在山脊上向更高的邻居走，总会到达某个山顶，不需要先知道最高的山在哪里。','中点右侧更高时，右侧一定藏着峰；右侧更低时，中点及左侧一定藏着峰。','当前区间中至少存在一个峰；两端外部趋势支持朝区间内寻找。','比较斜坡：检查 nums[mid] 与 nums[mid+1]。|沿上坡保留：右侧更高就 left=mid+1，否则 right=mid。|落在山顶：左右边界相遇时返回下标。','循环 left<right 才保证 mid+1 不越界。|区间中可能同时有多个峰；任一峰都可，不必寻找全局最大值。','为什么可以舍弃下坡的另一半？','保留方向必定至少有一个峰','另一半一定没有峰','数组一定只有一个峰','算法只要保留至少一个解，不必证明丢弃区间完全没有峰。'),
'''left,right:=0,len(nums)-1
for left<right {
    mid:=left+(right-left)/2
    up:=nums[mid]<nums[mid+1]
    if up {left=mid+1} else {right=mid}
    trace("沿上坡方向保留至少一个峰",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"mid":mid,"right":right},"variables":map[string]any{"rightIsHigher":up}})
}
return left''',[(([1,4,7,3,2],),2,'单峰'),(([8],),0,'单元素'),(([1,2,3],),2,'持续上升'),(([3,2,1],),0,'持续下降'),(([1,3,2,4,1],),3,'多个合法峰之一')],('O(log n)','O(1)','每轮比较两个相邻值并将区间减半。'),'medium')

P(744,'next-letter','寻找比目标大的最小字母','Find Smallest Letter Greater Than Target','binary-search',[('letters','[]string'),('target','string')],'string','letters 是按字母顺序排好的小写英文字母数组。找严格大于 target 的最小字母；若不存在，循环回到第一个。',['letters 非空，每项及 target 均为一个 ASCII 小写字母；可有重复'],
L('字母转盘从目标后面找下一格，走到 z 后重新回到开头。','找第一个严格大于目标的下标；如果分界在数组尾外，才执行回绕。','left 左侧都 <=target，right 及其右侧都 >target。','搜索严格后继：相等也要往右走。|定位分界：用半开区间收敛到第一个更大字母。|处理转盘：如果得到 n，返回第 0 项。','相等不符合“严格大于”。|字符串比较在这里安全，是因为合同限定单个 ASCII 小写字母。','letters=["c","f"], target="f" 返回什么？','c','f','空字符串','没有更大的字母时按题意绕回首项。'),
'''left,right:=0,len(letters)
for left<right {
    mid:=left+(right-left)/2
    if letters[mid]<=target {left=mid+1} else {right=mid}
    trace("跳过不严格大于目标的字母",map[string]any{"array":letters,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"target":target}})
}
return letters[left%len(letters)]''',[((['b','g','m'],'g'),'m','跳过相等'),((['c','f'],'z'),'c','回绕'),((['a','a','d'],'a'),'d','重复'),((['h'],'b'),'h','只有一个')],('O(log n)','O(1)','对有序字母做一次上界二分。'))

P(875,'eating-speed','爱吃香蕉的速度','Koko Eating Bananas','binary-search',[('piles','[]int'),('h','int')],'int','每小时只处理一堆香蕉，以速度 k 吃至多 k 根，该堆吃完后本小时不换堆。求在 h 小时内吃完的最小正整数速度。',['piles 非空，每堆正数；h>=len(piles)','每堆及 h 不超过 1000000000'],
L('给打包工人定最慢但仍能按时交工的处理速度，一小时只能处理一个箱子。','速度增大不会增加总耗时。能按时完成的速度形成后缀，所以二分第一个可行速度。','left 左侧速度都已证明过慢；right 始终是可行速度。','找上限：最大一堆的数量作为速度，一堆最多用一小时。|计算耗时：每堆用 (pile+k-1)/k 小时，向上取整。|寻找最慢可行：可行保留 k 为右端，过慢则移到 k+1。','总量除以速度忽略了每堆独立取整。|可行时不能马上返回，还可能有更慢的可行速度。','为什么每堆耗时要向上取整？','最后不足 k 根也占用一整小时','必须总是多加一小时','可以在同一小时换堆','处理未满一小时也不能去另一堆，因此余数意味着额外一小时。'),
'''left,right:=1,0
for _,p:=range piles {if p>right {right=p}}
for left<right {
    mid:=left+(right-left)/2
    hours:=int64(0)
    for _,p:=range piles {hours+=int64((p-1)/mid+1)}
    if hours<=int64(h) {right=mid} else {left=mid+1}
    trace("用总耗时判断速度是否足够",map[string]any{"array":piles,"variables":map[string]any{"speed":mid,"hours":hours,"deadline":h,"left":left,"right":right}})
}
return left''',[(([4,8,9],6),4,'需要取整'),(([3,6],2),6,'每堆一小时'),(([10],5),2,'一堆'),(([1,1,1],8),1,'最低速度')],('O(n log M)','O(1)','M 为最大堆，每次验证速度需遍历 n 堆。'),'medium')

P(1,'two-sum','两数之和','Two Sum','array',[('nums','[]int'),('target','int')],'[]int','找两个不同下标，使对应数相加等于 target。返回两个下标；本练习无解时返回空数组，保证至多一组解。',['数组长度可为 0；至多一组下标答案','同一元素不能重复使用'],
L('结账时要凑成指定金额，看到一张券，就查之前是否收过缺少的那张。','当前数为 x，只需找 target-x。把已经见过的数记到下标表里，就不用逐个回头找。','字典只包含当前位置之前的元素，因此命中时必定是两个不同下标。','计算差额：对当前位置算出 target-x。|先查后存：命中旧下标就返回；没命中再记录当前数。|处理无解：扫描结束仍没配对则返回空数组。','先把当前数放入字典，可能把自己当成搭档。|返回下标而不是两个数值。','为什么必须先查差额再存当前数？','避免同一个下标与自己配对','为了避免相同数值出现在字典中','为了保证只进行一次哈希查询','字典只放过去的元素，就自然满足两个下标不同。'),
'''seen:=map[int]int{}
for i,x:=range nums {
    need:=target-x
    j,ok:=seen[need]
    trace(fmt.Sprintf("当前值%d，还缺%d；只查询此前元素，避免同一下标重复使用",x,need),map[string]any{"array":nums,"active":[]int{i},"pointers":map[string]int{"current":i},"variables":map[string]any{"value":x,"need":need,"found":ok,"seen":seen}})
    if ok {
        return []int{j,i}
    }
    seen[x]=i
    trace(fmt.Sprintf("当前没有搭档，将值%d及其下标%d存入表，留给后续元素查找", x, i),map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"seen":seen}})
}
return []int{}''',[(([4,9,2,7],11),[1,2],'中间配对'),(([5,5],10),[0,1],'相同数不同下标'),(([],3),[],'空数组'),(([-4,6,8],2),[0,1],'负数配对'),(([3],6),[],'不能重复自己')],('O(n)','O(n)','哈希查询平均 O(1)，最多保存 n 个数。'))

P(217,'contains-duplicate','存在重复元素','Contains Duplicate','array',[('nums','[]int')],'bool','判断数组是否有某个值出现至少两次。',['允许空数组与负数'],
L('门口登记来宾编号，出现已登记的编号就说明有人重复签到。','是否出现过比出现几次更简单，集合已经足够。','集合恰好记录已扫描前缀中的不同值。','建立集合：开始还没看过任何数。|检查登记：若当前数已在集合中，重复已经被证实。|记录新数：没有见过就加入；扫完仍没有命中则无重复。','需要比较值，不是下标是否相同。|空数组没有重复，应返回 false。','集合中需要保存什么？','已经出现的数值','所有元素的下标','尚未访问的数','问题只关心某个值是否出现，值集合是足够的信息。'),
'''seen:=map[int]bool{}
for i,x:=range nums {
    duplicate:=seen[x]
    trace("核对当前编号是否已登记",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"value":x,"duplicate":duplicate}})
    if duplicate {
        return true
    }
    seen[x]=true
}
return false''',[(([3,7,3],),True,'间隔重复'),(([],),False,'空'),(([1,2,3],),False,'全不同'),(([-2,-2],),True,'负数重复')],('O(n)','O(n)','每个值做一次平均常数时间的集合操作。'))

P(242,'valid-anagram','有效的字母异位词','Valid Anagram','array',[('s','string'),('t','string')],'bool','判断 s 与 t 能否只通过重排字母变成同一个字符串。此练习输入只含小写英文字母。',['s、t 只含 ASCII a 到 z，可为空','按字节处理；不接受中文或组合字符'],
L('两盒字母积木的排列可能不同，但各字母的块数必须完全相同。','先给 s 的字母计数，再用 t 逐个扣除；最终所有余额为零就匹配。','count[c] 等于已计入 s 的 c 数量减去已扣除 t 的 c 数量。','核对长度：不同长度不可能重排相等。|计算余额：同一位置分别给 s 加一、给 t 减一。|检查清零：26 个余额必须全为零。','只比较字母集合会漏掉重复次数。|s[i] 是字节，这里依赖 ASCII 合同。','ab 与 aa 的字母集合有交集，能算异位词吗？','不能，字母计数不同','能，只要长度相等','能，只要共享一个字母','每一种字母的出现次数都要完全相等。'),
'''if len(s)!=len(t) {
    return false
}
count:=make([]int,26)
for i:=0;i<len(s);i++ {
    count[s[i]-'a']++;count[t[i]-'a']--
    trace("一边入账一边扣账",map[string]any{"array":count,"variables":map[string]any{"position":i,"add":string(s[i]),"subtract":string(t[i])}})
}
for _,n:=range count {if n!=0 {
    return false
}}
return true''',[(('listen','silent'),True,'重排'),(('',''),True,'空串'),(('aab','abb'),False,'计数不同'),(('ab','a'),False,'长度不同')],('O(n)','O(1)','只使用固定 26 个计数。'))

P(349,'array-intersection','两个数组的交集','Intersection of Two Arrays','array',[('nums1','[]int'),('nums2','[]int')],'[]int','返回两个数组共有的不同整数，每个值只保留一次；输出顺序不限。',['允许重复、负数和空数组'],
L('两份报名表找共同参加的人，一个人报多次也只列一行。','用集合记录第一份名单，再让第二份名单查表；命中后删除，保证只输出一次。','集合中保留的是 nums1 中尚未输出的不同值。','登记第一表：把 nums1 放入集合。|核对第二表：命中时输出并删除该值。|统一展示：将交集升序排列。','不删除或额外去重会输出重复值。|答案顺序不限；参考实现排序仅用于稳定展示。','命中之后为什么删除集合里的值？','防止同一个交集值再次输出','防止数组长度改变','为了保留所有重复次数','交集只需要每个值一份，删除相当于标记已经交付。'),
'''seen:=map[int]bool{}
for _,x:=range nums1 {seen[x]=true}
result:=[]int{}
for i,x:=range nums2 {
    if seen[x] {result=append(result,x);delete(seen,x)}
    trace("共同值只领取一次",map[string]any{"array":nums2,"active":[]int{i},"auxiliary":result,"variables":map[string]any{"remaining":seen}})
}
sort.Ints(result)
return result''',[(([4,1,4,9],[9,4,4]),[4,9],'去重交集'),(([],[1]),[],'一边空'),(([1],[2]),[],'无交集'),(([-2,0],[-2,-2]),[-2],'负数')],('O(n+m+k log k)','O(n+k)','k 为交集大小，排序使输出稳定。'))

P(350,'array-intersection-counts','两个数组的交集 II','Intersection of Two Arrays II','array',[('nums1','[]int'),('nums2','[]int')],'[]int','返回两个数组共有的元素，某个值保留的次数等于它在两边出现次数的较小值；输出顺序不限。',['允许空数组、负数、重复'],
L('两个仓库对库存，只有两边都能拿出一件时才能配成一套。','第一边每个值的库存是多少，第二边就最多兑换多少次。','count[x] 是 nums1 中还没有与 nums2 配对的 x 数量。','建立库存：统计 nums1 的每个数。|逐个兑换：nums2 当前值库存大于零才输出，并扣一。|排序结果：保留次数但统一顺序。','集合会丢失数量，无法处理多次配对。|库存为零后不能继续输出。','某值两边分别出现 3 次和 2 次，结果保留几次？','2次','3次','1次','每次配对消耗两边各一个，只能配较少的一边那么多次。'),
'''counts:=map[int]int{}
for _,x:=range nums1 {counts[x]++}
result:=[]int{}
for i,x:=range nums2 {
    if counts[x]>0 {result=append(result,x);counts[x]--}
    trace("按剩余库存配对",map[string]any{"array":nums2,"active":[]int{i},"auxiliary":result,"variables":map[string]any{"stock":counts}})
}
sort.Ints(result)
return result''',[(([2,2,4],[2,2,2]),[2,2],'较小次数'),(([],[1]),[],'空'),(([1,3],[2]),[],'无共同'),(([-1,-1,0],[-1,0,0]),[-1,0],'混合次数')],('O(n+m+k log k)','O(n+k)','计数表用于配对，最后排序 k 个结果。'))

P(169,'majority-element','多数元素','Majority Element','array',[('nums','[]int')],'int','返回出现次数严格超过数组长度一半的元素，输入保证存在这样的元素。',['nums 非空且保证有严格多数元素'],
L('两派选票每次拿一张不同阵营的票抵消，多数派最后仍会剩下。','候选与其他值成对抵消。多数元素比所有其他元素加起来还多，不可能被完全抵消。','balance 是当前候选在未抵消部分的净票数；净票数为零时可以重新选候选。','候选空缺：balance=0 时用当前值接任。|相同加票：当前值等于候选则加一，否则减一。|读取候选：在多数存在的前提下最后候选就是答案。','此实现依赖多数存在；一般输入需要再数一次验证。|多数是大于一半，不是出现次数最多就够了。','为什么候选可以在 balance=0 时更换？','此前这组票已经完全抵消','此前候选必定从未出现','新值一定占全数组一半','完全抵消的一组不会改变剩余部分的多数归属。'),
'''candidate,balance:=0,0
for i,x:=range nums {
    if balance==0 {candidate=x}
    if x==candidate {balance++} else {balance--}
    trace("用不同选票抵消",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"candidate":candidate,"balance":balance}})
}
return candidate''',[(([2,1,2,3,2],),2,'穿插多数'),(([7],),7,'单个'),(([4,4,4],),4,'全部相同'),(([-1,2,-1],),-1,'负数多数')],('O(n)','O(1)','Boyer–Moore 投票只保留候选和净票数。'))

P(268,'missing-number','丢失的数字','Missing Number','array',[('nums','[]int')],'int','长度 n 的数组包含 0 到 n 中互不相同的 n 个数，返回缺少的那个数。',['每个值在 [0,n]，无重复，恰好缺一个；n 可为0'],
L('编号 0 到 n 的卡片少了一张，把完整清单和现有卡片逐对抵消。','异或满足 x^x=0、0^x=x。把应有编号与已有数都异或，成对出现的数消失。','answer 等于已处理的应有编号与已有值的异或，最后只剩缺失值。','补上终点：answer 先放 n，因为循环下标只到 n-1。|逐对抵消：每次异或下标 i 与 nums[i]。|读取剩余：完整编号里只有缺失值无法配对。','不要漏掉编号 n。|这个方法依赖没有重复且恰好缺一项。','answer 初始为什么是 n？','循环下标不包含 n，需单独纳入完整编号','因为缺失值总是 n','因为异或必须从正数开始','完整集合是 0..n，下标集合只覆盖 0..n-1。'),
'''answer:=len(nums)
for i,x:=range nums {
    answer^=i^x
    trace("应有编号与已有编号成对抵消",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"index":i,"value":x,"xor":answer}})
}
return answer''',[(([3,0,1],),2,'中间缺失'),(([],),0,'空数组'),(([0,1],),2,'缺末尾'),(([1],),0,'缺零')],('O(n)','O(1)','一次异或扫描，没有辅助集合。'))

P(136,'single-number','只出现一次的数字','Single Number','array',[('nums','[]int')],'int','一个非空数组中恰有一个数出现一次，其余每个数都出现两次，找出单独的数。',['恰有一个单独值，其他每个值恰好出现两次'],
L('仓库里每种手套都成对，只有一只落单；相同标签可以相互抵消。','异或与顺序无关，相同数出现两次会消成零，唯一值保留下来。','当前异或结果包含前缀中尚未成对抵消的贡献。','从零开始：零不会改变任何数的异或结果。|依次异或：把每个值纳入累计结果。|读取落单：所有成对项归零后留下唯一值。','把异或 ^ 写成幂运算的理解会误解 Go 代码。|出现三次或多个单独值时合同不同，不能直接套用。','相同数字为什么可以隔很远仍被抵消？','异或满足交换律和结合律','数组已经有序','异或会自动排序','可以重新组合异或项，所以相同值不需要相邻。'),
'''answer:=0
for i,x:=range nums {
    answer^=x
    trace("累计异或，成对值会消失",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"xor":answer}})
}
return answer''',[(([4,1,4,2,2],),1,'交错成对'),(([9],),9,'单个'),(([-3,0,0],),-3,'负数'),(([0,5,5],),0,'零落单')],('O(n)','O(1)','遍历一次，只维护一个异或值。'))

P(448,'disappeared-numbers','找到数组中消失的数字','Find All Numbers Disappeared in an Array','array',[('nums','[]int')],'[]int','长度 n 的数组，每项在 1 到 n 之间，可重复。返回这个范围内没出现的数，输出顺序不限。',['1 <= nums[i] <= n；允许 n=0','参考实现会修改 nums 的正负号'],
L('n 个编号箱子各有一盏灯，看到编号 x 就把第 x 个箱子的灯标成已到。','值域恰好对应数组下标，可用对应位置的负号记一次“出现过”，不另建集合。','已处理值的绝对值对应位置都已被置负；负号只表示访问，不改变原编号绝对值。','读取原编号：遇到负数先取绝对值。|标记出现：把 x-1 位置改为负数，重复访问保持负。|收集未到：仍为正的位置 i 对应缺失编号 i+1。','重复时不能简单翻转符号，否则会恢复成未出现。|扫描时必须取绝对值，因为数组已被用作标记。','看到同一编号两次，标记应怎样变化？','一直保持负号','翻转两次变回正号','删除该位置','出现标记是幂等的，重复出现不应取消登记。'),
'''for i:=0;i<len(nums);i++ {
    x:=nums[i];if x<0 {x=-x}
    if nums[x-1]>0 {nums[x-1]=-nums[x-1]}
    trace("用目标位置的负号登记出现",map[string]any{"array":nums,"active":[]int{i,x-1},"variables":map[string]any{"number":x}})
}
result:=[]int{}
for i,x:=range nums {if x>0 {result=append(result,i+1)}}
return result''',[(([4,3,2,7,8,2,3,1],),[5,6],'多项缺失'),(([1,1],),[2],'重复'),(([],),[],'空范围'),(([1,2,3],),[],'全出现')],('O(n)','O(1) 额外空间','两遍扫描；结果数组不计入辅助空间，输入被原地标记。'))

P(485,'max-consecutive-ones','最大连续 1 的个数','Max Consecutive Ones','array',[('nums','[]int')],'int','数组只含 0 和 1，返回最长连续 1 段的长度。',['nums 只包含 0、1，可为空'],
L('记录跑步连续达标的天数，遇到未达标就重新计数。','当前连续长度与历史最长长度是两个不同概念，需要分别保留。','run 是以当前位置结尾的连续 1 长度，best 是已扫描部分的最大长度。','接续一段：遇到 1 给 run 加一。|遇零重置：run 归零，但 best 保留历史。|更新纪录：每次都用 run 尝试刷新 best。','遇到 0 时不能把历史最佳也清零。|最后一段可能最长，不能只在遇到 0 时结算。','run 与 best 的区别是什么？','run 看当前位置结尾，best 看所有已扫描段','两者永远相同','best 只记录零的数量','当前段可能比曾经的最长段短，因此需要保存历史最大值。'),
'''run,best:=0,0
for i,x:=range nums {
    if x==1 {run++} else {run=0}
    if run>best {best=run}
    trace("更新当前连续段与历史纪录",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"run":run,"best":best}})
}
return best''',[(([1,1,0,1,1,1],),3,'末段最长'),(([],),0,'空'),(([0,0],),0,'全零'),(([1,1,1],),3,'全一')],('O(n)','O(1)','单次扫描，保留两个长度。'))

P(66,'plus-one','加一','Plus One','array',[('digits','[]int')],'[]int','数组从高位到低位存放一个非负整数的十进制数字，返回该整数加一后的数字数组。',['digits 非空，各项在0..9；除单个0外无前导零'],
L('里程表转动最后一位，9 变成 0 并推动左边一位。','加一从最低位开始；一旦某位不是 9，进位就结束，左边不需要改变。','已处理的低位已经正确；若继续向左说明仍携带一个进位。','从右往左：检查最低尚未处理位。|结束或进位：小于9则加一返回，等于9则清零继续。|增加位数：所有位都进位时，在前面加一个1。','从左往右处理会把高位变化方向弄反。|全9输入会增加一位，需要额外处理。','999 加一为什么需要新位置？','原三位全变0，最高位还有进位1','因为每次加一都增加长度','因为0不能出现在结果里','逐位进位越过原最高位，结果成为1000。'),
'''for i:=len(digits)-1;i>=0;i-- {
    if digits[i]<9 {
        digits[i]++
        trace("当前位接住进位，左侧无需再改",map[string]any{"array":digits,"active":[]int{i}})
        return digits
    }
    digits[i]=0
    trace("9变0，进位继续向左",map[string]any{"array":digits,"active":[]int{i},"variables":map[string]any{"carry":1}})
}
return append([]int{1},digits...)''',[(([1,2,9],),[1,3,0],'局部进位'),(([9,9],),[1,0,0],'全进位'),(([0],),[1],'零'),(([4,2],),[4,3],'无需进位')],('O(n)','O(1) 或 O(n)','通常原地修改；全9时为新增最高位分配结果。'))

P(118,'pascal-triangle','杨辉三角','Pascal Triangle','array',[('numRows','int')],'[][]int','生成 numRows 行杨辉三角。每行两端为 1，内部数字等于上一行相邻两数之和。',['0 <= numRows <= 30'],
L('积木层层搭起，每块内部积木的重量是上面两块的重量之和。','下一行完全由上一行决定，不必反复追溯更早的层。','已经放入 result 的各行满足两端为1、内部来自上一行相邻和。','创建新行：第 r 行需要 r+1 个位置。|填两端与内部：边界填1，其余从上一行取两数。|逐层追加：新行完成后加入三角供下一轮使用。','二维切片每行必须独立分配，不能重复复用同一行底层数组。|行号从0开始，第r行长度是r+1。','内部位置 row[c] 应取哪些数相加？','上一行的 c-1 和 c','本行的 c-1 和 c+1','上一行的首尾','该位置正下方对应上一行左右两块，索引分别是 c-1 与 c。'),
'''result:=[][]int{}
for r:=0;r<numRows;r++ {
    row:=make([]int,r+1)
    row[0],row[r]=1,1
    for c:=1;c<r;c++ {row[c]=result[r-1][c-1]+result[r-1][c]}
    result=append(result,row)
    trace("新的一行由上一行相邻和生成",map[string]any{"matrix":result,"variables":map[string]any{"row":r}})
}
return result''',[((4,),[[1],[1,1],[1,2,1],[1,3,3,1]],'四行'),((0,),[],'零行'),((1,),[[1]],'首行'),((3,),[[1],[1,1],[1,2,1]],'内部相加')],('O(r²)','O(r²)','结果含约 r²/2 个数字，每个只算一次。'),visual='matrix')

P(119,'pascal-row','杨辉三角的一行','Pascal Triangle II','array',[('rowIndex','int')],'[]int','返回杨辉三角第 rowIndex 行，行号从 0 开始。只保留一维工作数组。',['0 <= rowIndex <= 30'],
L('在一条可擦写纸带上计算下一层，不能提前擦掉后面还要读的旧数字。','从右往左更新时，左邻居仍是上一行的旧值；因此一个数组就够。','更新第 c 项前，c 及其左边仍保留上一行值，右边已是新行。','准备纸带：长度为 rowIndex+1，首项为1。|从右往左：每轮令 row[c]+=row[c-1]。|推进层数：重复到目标行，边缘自然生成1。','从左往右会读到本轮刚更新的值，结果变成错误累加。|第0行也有一个1，不是空数组。','原地更新为何必须从右往左？','保留尚需读取的上一行左邻居','方便跳过首位','因为答案必须降序','状态依赖旧 row[c-1]，逆序可避免覆盖依赖。'),
'''row:=make([]int,rowIndex+1);row[0]=1
for r:=1;r<=rowIndex;r++ {
    for c:=r;c>=1;c-- {
        row[c]+=row[c-1]
        trace("从右向左更新，保住旧的左邻居",map[string]any{"array":row,"active":[]int{c},"variables":map[string]any{"row":r,"column":c}})
    }
}
return row''',[((4,),[1,4,6,4,1],'第四行'),((0,),[1],'零行'),((1,),[1,1],'第一行'),((3,),[1,3,3,1],'对称')],('O(r²)','O(r)','逐行计算但只保留长度 r+1 的一行。'))

P(566,'reshape-matrix','重塑矩阵','Reshape the Matrix','array',[('mat','[][]int'),('r','int'),('c','int')],'[][]int','保持逐行读取的元素顺序，把矩形矩阵改成 r 行 c 列。元素总数不相同则返回原矩阵。',['mat 为非空矩形，每行非空；r、c 为正整数'],
L('把同一串珠子装入不同宽度的盒子，顺序不变，只改变换行位置。','先把每个元素看成一维序号 k，再用除法和余数分别定位旧矩阵与新矩阵。','已写入的新矩阵前缀与原矩阵逐行展开的相同长度前缀一致。','核对容量：旧行数乘列数必须等于 r*c。|分配新盒：每行独立创建 c 个格子。|按序搬运：旧坐标 k/oldCols,k%oldCols；新坐标 k/c,k%c。','容量不匹配时不能截断或补零。|除法负责行，取余负责列，分母必须是对应矩阵列数。','一维序号 k 在列数 c 的矩阵中如何定位？','行 k/c，列 k%c','行 k%c，列 k/c','行 k*r，列 k*c','每满 c 个元素换到下一行，剩余数量就是列下标。'),
'''rows,cols:=len(mat),len(mat[0])
if rows*cols!=r*c {
    return mat
}
out:=make([][]int,r)
for i:=range out {out[i]=make([]int,c)}
for k:=0;k<rows*cols;k++ {
    out[k/c][k%c]=mat[k/cols][k%cols]
    trace("保持线性序号，把元素放入新行列",map[string]any{"matrix":out,"cell":[]int{k/c,k%c},"variables":map[string]any{"linearIndex":k,"sourceRow":k/cols,"sourceColumn":k%cols}})
}
return out''',[(([[1,2],[3,4]],1,4),[[1,2,3,4]],'变一行'),(([[1,2]],3,1),[[1,2]],'容量不匹配'),(([[8]],1,1),[[8]],'单格'),(([[1,2,3,4]],2,2),[[1,2],[3,4]],'换行')],('O(mn)','O(mn)','每个元素搬一次，新矩阵存放全部元素。'),visual='matrix')

P(867,'transpose-matrix','转置矩阵','Transpose Matrix','array',[('matrix','[][]int')],'[][]int','将矩阵的行与列互换：原位置 [r][c] 的值放到新位置 [c][r]。',['matrix 非空且为矩形，每行非空'],
L('把课程表的“每天一行”改成“每节课一行”，格子的两个坐标交换。','转置不是把每行倒序，而是行列角色互换。输出行数等于原列数。','已经扫描的原坐标都被准确写到交换后的坐标。','确定尺寸：m行n列变为n行m列。|独立分配：为每个新行创建 m 个位置。|交换坐标：逐格执行 out[c][r]=matrix[r][c]。','非方阵转置后尺寸会变化，不能沿用原尺寸。|转置不是顺时针旋转。','2行3列矩阵转置后尺寸是什么？','3行2列','2行3列','6行1列','原列变成新行，原行变成新列。'),
'''m,n:=len(matrix),len(matrix[0])
out:=make([][]int,n)
for i:=range out {out[i]=make([]int,m)}
for r:=0;r<m;r++ {
    for c:=0;c<n;c++ {
        out[c][r]=matrix[r][c]
        trace("交换行列坐标",map[string]any{"matrix":out,"cell":[]int{c,r},"variables":map[string]any{"sourceRow":r,"sourceColumn":c}})
    }
}
return out''',[(([[1,2,3],[4,5,6]],),[[1,4],[2,5],[3,6]],'非方阵'),(([[7]],),[[7]],'单格'),(([[1,2,3]],),[[1],[2],[3]],'单行'),(([[1],[2]],),[[1,2]],'单列')],('O(mn)','O(mn)','每格访问一次，为转置结果分配空间。'),visual='matrix')

P(414,'third-maximum','第三大的数','Third Maximum Number','array',[('nums','[]int')],'int','求第三大的不同值；若不同值不足三个，则返回最大值。',['nums 非空，重复值只计一次'],
L('领奖台按不同成绩排三名，同分多人仍只占一个成绩档位。','先去重再排序，第三大是从末尾数第三个；不足三个档位则取最高。','values 中每个成绩仅出现一次，排序后下标与大小次序一致。','去重成绩：集合阻止相同数重复进入。|排序档位：将不同值升序排列。|选择名次：至少三档取倒数第三，否则取最后。','第三大不同值与排序后第三个元素不同。|此入门解法使用排序，空间不是 O(1)。','[2,2,3,1] 的第三大不同值是？','1','2','3','不同值排序为1,2,3，所以第三大是1。'),
'''seen:=map[int]bool{};values:=[]int{}
for i,x:=range nums {
    if !seen[x] {seen[x]=true;values=append(values,x)}
    trace("每个成绩档位只登记一次",map[string]any{"array":nums,"active":[]int{i},"auxiliary":values})
}
sort.Ints(values)
if len(values)<3 {
    return values[len(values)-1]
}
return values[len(values)-3]''',[(([2,2,3,1],),1,'重复不占名次'),(([1,2],),2,'不足三档'),(([-5,-2,-9],),-9,'全负数'),(([7,7],),7,'只有一档')],('O(n log n)','O(n)','先去重再排序，以清晰性优先；可进阶为三个候选变量。'))

P(283,'move-zeroes','移动零','Move Zeroes','two-pointers',[('nums','[]int')],'[]int','把所有 0 移到数组末尾，非零元素保持原来的先后顺序。本练习返回修改后的数组。',['允许空数组和负数；必须保留非零元素相对顺序'],
L('把队伍中的空位挪到队尾，实际到场的人仍按原先次序往前站。','read 负责找到非零值，write 指向下一个可放位置。先压紧非零，再把余下位置填零。','[0,write) 正好是已经扫描部分所有非零值，顺序不变，且 write<=read。','扫描原队伍：read 从左到右看每个值。|压紧非零：遇到非零就写入 nums[write] 并推进 write。|补齐空位：扫描完成后把 write 及后面全部置零。','交换到末尾的做法容易打乱非零相对顺序。|前移后尾部还残留旧值，需要补零。','write 指向什么？','下一个非零值应该写入的位置','最后一个已经保留的非零值位置','正在扫描的非零值在原数组中的下标','[0,write) 已经是稳定压紧的非零前缀，write 是空出的下一格。'),
'''write:=0
for read,x:=range nums {
    if x!=0 {
        nums[write]=x;write++
        trace(fmt.Sprintf("读到非零%d，写入位置%d；write前缀仍按原顺序保留非零值",x,write-1),map[string]any{"array":nums,"pointers":map[string]int{"read":read,"write":write},"variables":map[string]any{"value":x}})
    } else {
        trace("读到0：仅让read继续，write留在原位等待下一个非零值",map[string]any{"array":nums,"pointers":map[string]int{"read":read,"write":write},"variables":map[string]any{"value":x}})
    }
}
for i:=write;i<len(nums);i++ {
    nums[i]=0
    trace("剩余位置填零",map[string]any{"array":nums,"active":[]int{i},"pointers":map[string]int{"write":write}})
}
return nums''',[(([0,4,0,2,7],),[4,2,7,0,0],'稳定压紧'),(([],),[],'空数组'),(([0,0],),[0,0],'全零'),(([3,-1,2],),[3,-1,2],'没有零')],('O(n)','O(1)','读取和补零总计线性次数，原地改写。'))

P(26,'remove-duplicates','删除有序数组中的重复项','Remove Duplicates from Sorted Array','two-pointers',[('nums','[]int')],'[]int','非递减数组中每个值只保留一次。本练习返回有效前缀数组，仍在原数组上完成压紧。',['nums 非递减，允许为空；练习返回切片而非原题长度'],
L('同姓的人已经连续排好队，每一组只留下一个代表。','有序让重复值紧挨着，只要当前值不同于最后保留值，就开启了新一组。','[0,write) 是扫描前缀去重后的升序结果。','处理空队列：空数组直接返回空结果。|比较代表：当前值与 nums[write-1] 不同才保留。|返回有效段：write 后面的残留不属于结果。','比较上一个保留值，而不是未受控制的尾部旧值。|本练习返回 nums[:write]，不要返回含残留的整个数组。','为什么仅比较最后保留值就足够？','有序数组中的同值总是连续','数组不会出现重复','所有不同值只出现一次','一旦离开某个值的连续段，后面就不再出现它。'),
'''write:=0
for read,x:=range nums {
    if write==0 || x!=nums[write-1] {nums[write]=x;write++}
    trace("同一段只保留首个代表",map[string]any{"array":nums,"pointers":map[string]int{"read":read,"write":write},"auxiliary":nums[:write]})
}
return nums[:write]''',[(([1,1,2,4,4],),[1,2,4],'多个重复段'),(([],),[],'空'),(([3,3,3],),[3],'全同'),(([-2,0,4],),[-2,0,4],'无重复')],('O(n)','O(1)','同向读写指针完成稳定去重。'))

P(27,'remove-element','移除元素','Remove Element','two-pointers',[('nums','[]int'),('val','int')],'[]int','删除 nums 中等于 val 的所有项。本练习返回有效前缀数组；其余元素的次数必须保留，输出顺序不限。',['允许空数组；返回保留元素数组，而非原题长度'],
L('从名单划掉取消报名的人，其余人按原次序补齐空位。','读指针看所有人，写指针只为保留者前进。','[0,write) 恰好包含已扫描部分中所有不等于 val 的元素。','判断保留：逐个读取值。|写入前缀：不等于 val 才写入并推进 write。|截取有效段：返回 nums[:write]，忽略尾部旧数据。','遇到被删除值时 write 不能前进。|把删除理解为每次移动整个尾部会造成二次时间。','连续两个 val 是否需要特殊处理？','不需要，read 会逐个读取而 write 不动','需要跳过后一个 read','需要把整个数组反转','读写职责分开后连续删除自然成立。'),
'''write:=0
for read,x:=range nums {
    if x!=val {nums[write]=x;write++}
    trace("只为保留值移动写指针",map[string]any{"array":nums,"pointers":map[string]int{"read":read,"write":write},"auxiliary":nums[:write],"variables":map[string]any{"remove":val}})
}
return nums[:write]''',[(([2,1,2,3],2),[1,3],'删除穿插值'),(([],1),[],'空'),(([5,5],5),[],'全部删除'),(([1,2],9),[1,2],'无匹配')],('O(n)','O(1)','每项至多读写一次。'))

P(88,'merge-sorted-arrays','合并两个有序数组','Merge Sorted Array','two-pointers',[('nums1','[]int'),('m','int'),('nums2','[]int'),('n','int')],'[]int','nums1 的前 m 个数和 nums2 的前 n 个数分别非递减。nums1 总长度为 m+n，尾部是预留位置。原地合并后返回 nums1。',['0<=m，0<=n；len(nums1)=m+n，len(nums2)=n','只把 nums1 前m项视为数据，尾部值不参与比较'],
L('两个排好的队伍合并到有空位的大队列，先把最高的人安放到最后。','从前写会覆盖还没读的 nums1；从后选较大值写入，预留尾部不会破坏未读数据。','write 右边已是最终最大的有序后缀；left、right 指向各数组尚未合并的末项。','定位三个尾部：left=m-1，right=n-1，write=m+n-1。|放较大值：比较两边末项，把较大者放到 write。|补完第二边：nums2 用完即可，nums1 剩余项已经在原位。','不能把 nums1 预留的0当成有效数据。|先从头部写会覆盖待处理元素。','为什么循环只要求 right>=0？','nums2 用完后 nums1 剩余项已在正确位置','nums1 必定先用完','nums2 必定比 nums1 大','逆向合并过程中若只剩 nums1，它们与空出的前缀位置正好对应。'),
'''left,right,write:=m-1,n-1,m+n-1
for right>=0 {
    if left>=0 && nums1[left]>nums2[right] {nums1[write]=nums1[left];left--} else {nums1[write]=nums2[right];right--}
    write--
    trace("从后向前写入当前最大值",map[string]any{"array":nums1,"auxiliary":nums2,"pointers":map[string]int{"left":left,"right":right,"write":write}})
}
return nums1''',[(([1,4,7,0,0],3,[2,6],2),[1,2,4,6,7],'交错合并'),(([0,0],0,[2,3],2),[2,3],'第一边空'),(([1],1,[],0),[1],'第二边空'),(([2,0],1,[2],1),[2,2],'相等')],('O(m+n)','O(1)','每次固定一个末尾位置，原地合并。'))

P(344,'reverse-string','反转字符串','Reverse String','two-pointers',[('s','string')],'string','返回字符串按字符反转后的结果。本练习将 Go rune（Unicode码点）作为字符，不按字节反转，也不合并组合字符。',['最多1000个Unicode码点，可为空；组合字形不作特殊分组','练习使用string输入输出，区别于原题字符数组原地签名'],
L('把一排卡片左右镜像，最左与最右互换后再处理里面。','交换两端就能同时固定两个位置，指针在中间相遇时完成。','left 左侧与 right 右侧已经处于最终位置，中间部分仍待反转。','转为码点：[]rune 避免拆坏 UTF-8 多字节编码。|交换两端：left<right 时互换，并向内移动。|组合结果：把 rune 数组转回字符串。','直接交换 UTF-8 字节会破坏中文编码。|rune 是码点，带组合符的视觉字形可能包含多个码点。','为什么先转 []rune？','避免把中文的多字节编码拆开','为了让字符串按拼音排序','为了删除空格','按码点交换可以保持每个Unicode码点的编码完整。'),
'''runes:=[]rune(s)
for left,right:=0,len(runes)-1;left<right;left,right=left+1,right-1 {
    runes[left],runes[right]=runes[right],runes[left]
    trace("交换两端字符并固定位置",map[string]any{"array":strings.Split(string(runes),""),"pointers":map[string]int{"left":left,"right":right}})
}
return string(runes)''',[(('算法Go',),'oG法算','中文码点'),(('',),'','空串'),(('a',),'a','单字'),(('abcd',),'dcba','偶数长度')],('O(n)','O(n)','n 为码点数；rune 转换需额外空间，双指针交换本身 O(1)。'))

P(125,'valid-palindrome','验证回文串','Valid Palindrome','two-pointers',[('s','string')],'bool','只保留 ASCII 英文字母和数字，忽略字母大小写，判断是否左右读相同。其他 ASCII 标点和空格跳过。',['s 仅含 ASCII 字符，可为空；不接受非ASCII字母'],
L('检查一块招牌左右是否对称，标点和空格像装饰物可以略过。','两端各找到下一个有效字符，再比较；一旦不相同，不必继续看中间。','两端之外已确认镜像匹配；未处理内容位于 [left,right]。','识别有效字符：只接纳 a-z、A-Z、0-9。|跳过装饰：无效字节只移动对应一端。|忽略大小写比较：不同立即返回假，相同则两端内缩。','数字也属于有效字符。|纯标点过滤后为空，应视为回文。','"0P" 是回文吗？','不是，0与p不同','是，数字被忽略','是，大小写可忽略一切差异','只忽略大小写和非字母数字字符，0仍参与比较。'),
'''valid:=func(c byte) bool {return c>='a' && c<='z' || c>='A' && c<='Z' || c>='0' && c<='9'}
lower:=func(c byte) byte {if c>='A' && c<='Z' {return c+('a'-'A')};return c}
left,right:=0,len(s)-1
for left<right {
    if !valid(s[left]) {left++;continue}
    if !valid(s[right]) {right--;continue}
    same:=lower(s[left])==lower(s[right])
    trace("比较两端有效字母或数字",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"equal":same}})
    if !same {
        return false
    }
    left++;right--
}
return true''',[(('A man, a plan, a canal: Panama',),True,'忽略标点大小写'),(('',),True,'空'),(('0P',),False,'数字有效'),(('., ',),True,'全装饰')],('O(n)','O(1)','每个字节最多被指针经过一次。'))

P(167,'two-sum-sorted','两数之和：有序数组','Two Sum II - Input Array Is Sorted','two-pointers',[('numbers','[]int'),('target','int')],'[]int','在非递减数组中找两个不同位置的数，使和为 target，返回从 1 开始的两个下标，并按下标升序排列。保证至多一组解，本练习无解返回空数组。',['numbers 非递减，可为空；至多一组解；返回1基下标'],
L('两人从号码队伍两头靠近，和太小就让小的一端换大一点，和太大就让大的一端换小一点。','和太小时固定左值配任何更小右值都不够，所以可排除左端；和太大同理排除右端。','若答案存在，其两个位置都在 [left,right] 内。','两端起步：left=0，right=n-1。|比较两数和：相等则返回1基下标。|排除端点：和小移动left，和大移动right。','下标要求从1开始。|left<right 保证不用同一个元素两次。','和太小时为什么可排除左端？','它与当前最大右端相加都不够，换更小右端更不够','它一定是负数','右端一定是答案','有序性证明固定左端不可能凑够目标，因此整个左端候选可排除。'),
'''left,right:=0,len(numbers)-1
for left<right {
    sum:=numbers[left]+numbers[right]
    trace("比较两端之和，决定排除哪一端",map[string]any{"array":numbers,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"sum":sum,"target":target}})
    if sum==target {
        return []int{left+1,right+1}
    }
    if sum<target {left++} else {right--}
}
return []int{}''',[(([1,3,6,9],9),[2,3],'中间答案'),(([2,2],4),[1,2],'相同值不同位置'),(([-3,0,5],2),[1,3],'负数'),(([],1),[],'空')],('O(n)','O(1)','每轮至少移动一个端点，移动总量不超过 n。'),'medium')

P(977,'sorted-squares','有序数组的平方','Squares of a Sorted Array','two-pointers',[('nums','[]int')],'[]int','对非递减数组每个数平方，返回仍按非递减排列的结果。',['nums 非递减，允许空；各值绝对值不超过10000'],
L('负数的绝对值也可能很大，最大的平方像重箱子，总在两头之一。','比较两端平方，把较大者放到结果最末空位；每次固定当前最大平方。','结果 write 右边已是排好序的最大平方；未处理原值仍在 [left,right]。','分配结果：长度与输入相同，从末尾写。|比较两端：选择平方较大的一侧。|向内收缩：被选侧移一步，写位置左移。','直接依次平方会破坏含负数数组的顺序。|从结果前端写较大平方会得到降序。','[-5,-1,3] 的最大平方来自哪里？','最左端 -5','中间 -1','最右端 3','非递减原数组的最大绝对值在两端之一，这里|-5|最大。'),
'''out:=make([]int,len(nums));left,right:=0,len(nums)-1
for write:=len(nums)-1;write>=0;write-- {
    a,b:=nums[left]*nums[left],nums[right]*nums[right]
    if a>b {out[write]=a;left++} else {out[write]=b;right--}
    trace("把较大的端点平方放入结果末端",map[string]any{"array":nums,"auxiliary":out,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"write":write}})
}
return out''',[(([-5,-1,0,3],),[0,1,9,25],'含负数'),(([],),[],'空'),(([-4,-2],),[4,16],'全负数'),(([-2,2],),[4,4],'平方相同')],('O(n)','O(n)','每项平方写入一次，结果单独分配。'))

P(11,'max-water','盛最多水的容器','Container With Most Water','two-pointers',[('height','[]int')],'int','选择两根竖线与底边围成容器，容量等于两线间距乘较短线的高度。求最大容量。',['height 非负；长度至少2；不考虑中间竖线对容量的影响'],
L('用两块木板装水，水位由短板决定，板间距离决定底宽。','内移会让宽度变窄。若移动长板而短板不变，高度上限不会增加，因此只能尝试移动短板。','best 是已检查容量的最大值；被丢弃的短板与更近任何板组合都不可能改进当前容量。','检查当前容器：短板高度乘两端距离。|记录历史最大：当前值更大就更新。|移动短板：只有换更高短板才可能弥补宽度损失。','不是相加两边高度，也不是寻找最高的两根。|容器面积与接雨水问题的总积水不同。','为什么不优先移动长板？','短板限制水位，变窄且水位不提高不可能更好','长板永远是最终答案','长板不能移动','排除的是以当前短板为一端且宽度更小的所有组合。'),
'''left,right,best:=0,len(height)-1,0
for left<right {
    h:=height[left];if height[right]<h {h=height[right]}
    area:=h*(right-left);if area>best {best=area}
    trace("计算短板限制的容量",map[string]any{"array":height,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"area":area,"best":best}})
    if height[left]<height[right] {left++} else {right--}
}
return best''',[(([1,8,6,2,5,4,8,3,7],),49,'宽高平衡'),(([1,1],),1,'两根'),(([0,0,0],),0,'零高度'),(([4,3,2,1,4],),16,'两端最佳')],('O(n)','O(1)','两个端点合计移动不超过 n 次。'),'medium')

P(15,'three-sum','三数之和','3Sum','two-pointers',[('nums','[]int')],'[][]int','返回所有和为0的不同三元组。组内和组间顺序都不限；不能输出重复的数值组合，同一数组位置不能重复使用。',['数组可为空，元素可重复；值绝对值不超过100000'],
L('先固定一个人的账单，再让另外两人在有序队伍中寻找与他相抵的金额。','排序后固定第一个数，剩余两数和的问题可用两端指针；跳过同值避免重复组合。','固定 i 后只在 i 右侧找两项；每次移动保留可能达到目标的组合。','排序并固定：同一个首值只处理一次。|两端配对：和小移left，和大移right，等于0收集。|跳过重复：收集后越过相同左右值，避免重复三元组。','去重是按值，不是禁止输入出现相同值。|找到一组后不能立刻结束，该首值可能还有别的组合。','[0,0,0,0] 应输出几组？','1组 [0,0,0]','4组','0组，因为值相同','位置要不同，但结果按数值组合去重，所以三个位取零构成唯一一组。'),
'''sort.Ints(nums);out:=[][]int{}
for i:=0;i+2<len(nums);i++ {
    if i>0 && nums[i]==nums[i-1] {continue}
    left,right:=i+1,len(nums)-1
    for left<right {
        sum:=nums[i]+nums[left]+nums[right]
        trace("固定首项，双指针寻找其余两项",map[string]any{"array":nums,"pointers":map[string]int{"fixed":i,"left":left,"right":right},"variables":map[string]any{"sum":sum,"groups":out}})
        if sum<0 {left++} else if sum>0 {right--} else {
            out=append(out,[]int{nums[i],nums[left],nums[right]});a,b:=nums[left],nums[right]
            for left<right && nums[left]==a {left++}
            for left<right && nums[right]==b {right--}
        }
    }
}
return out''',[(([-1,0,1,2,-1,-4],),[[-1,-1,2],[-1,0,1]],'多个答案'),(([0,0,0,0],),[[0,0,0]],'重复去重'),(([],),[],'空'),(([1,2,3],),[],'无解')],('O(n²)','O(log n) 辅助空间','排序后固定首项，每轮双指针 O(n)；排序栈 O(log n)，不计结果。'),'medium')

P(1480,'running-sum','一维数组的动态和','Running Sum of 1d Array','prefix-sum',[('nums','[]int')],'[]int','返回数组，其中第 i 项等于原数组从0到i的所有数之和。',['允许空数组与负数；结果使用新数组'],
L('记每天累计售出的票数，今天总数只需在昨天累计上加今天的新票。','相邻前缀只差一个元素，不需要每次从头重算。','sum 等于已经扫描的全部元素之和，out[i] 记录截至 i 的累计值。','累计从零开始：尚未读数时总和为0。|加入当前项：sum += nums[i]。|记录快照：将当前累计写进结果位置 i。','用原数组值累加，不要把已经累计的结果再重复相加。|有负数时累计和可能下降，不保证递增。','[-2,5,-1] 的最后一个动态和是多少？','2','6','-1','最后一项包含整个数组，-2+5-1=2。'),
'''out:=make([]int,len(nums));sum:=0
for i,x:=range nums {
    sum+=x;out[i]=sum
    trace("当前项加入前缀累计",map[string]any{"array":nums,"auxiliary":out,"active":[]int{i},"variables":map[string]any{"sum":sum}})
}
return out''',[(([2,4,1],),[2,6,7],'正常累计'),(([],),[],'空'),(([-2,5,-1],),[-2,3,2],'含负数'),(([0,0],),[0,0],'全零')],('O(n)','O(n)','每项处理一次，新结果保存 n 个累计值。'))

P(724,'pivot-index','寻找数组的中心下标','Find Pivot Index','prefix-sum',[('nums','[]int')],'int','找最左边的下标，使其左侧元素和等于右侧元素和，当前元素不计入任一侧。不存在则返回 -1。',['允许空数组、负数；空的一侧元素和视为0'],
L('选一根支点，让它两边的货物重量平衡，支点自身不放在任何一边。','知道总和 total 和左侧和 left 后，右侧和直接是 total-left-current。','检查 i 前，left 精确等于下标小于 i 的元素和。','先求总量：扫描一次得到 total。|比较两边：right=total-left-nums[i]，相等立即返回最左答案。|移过当前项：未命中才把 nums[i] 加到 left。','先加当前元素再比较会把支点算进左侧。|边界也能是中心，空侧和为0。','为什么右侧和要减当前值？','中心元素不属于任一侧','当前值一定是0','总和没包含当前值','total 包含左右和中心，扣除左侧与中心才得到右侧。'),
'''total:=0;for _,x:=range nums {total+=x}
left:=0
for i,x:=range nums {
    right:=total-left-x
    trace("支点自身不参与左右比较",map[string]any{"array":nums,"active":[]int{i},"pointers":map[string]int{"pivot":i},"variables":map[string]any{"leftSum":left,"rightSum":right}})
    if left==right {
        return i
    }
    left+=x
}
return -1''',[(([1,7,3,6,5,6],),3,'中间平衡'),(([2,1,-1],),0,'左边界'),(([],),-1,'空'),(([1,2,3],),-1,'无解'),(([0,0],),0,'返回最左')],('O(n)','O(1)','一次总和与一次中心扫描。'))

P(303,'range-sum-query','区域和检索：不可变数组','Range Sum Query - Immutable','prefix-sum',[('nums','[]int'),('queries','[][]int')],'[]int','对固定数组执行多次闭区间求和。每个查询为 [left,right]，返回对应区间和数组。本练习以批量函数表达原题对象接口。',['每个查询恰含两个下标，0<=left<=right<len(nums)','nums 可为空，此时 queries 必须为空'],
L('累计电表读数相减就能得到某段时间的用电量，不必把每天重新相加。','prefix[k] 表示前 k 项之和，闭区间 [l,r] 的和是 prefix[r+1]-prefix[l]。','前缀数组多一格，prefix[0]=0，统一处理从下标0开始的区间。','构造前缀：prefix[i+1]=prefix[i]+nums[i]。|转换边界：闭区间右端要加1。|回答查询：两个累计值相减得到区间和。','prefix[r]-prefix[l] 会漏掉右端元素。|空前缀那一格让 l=0 无需额外分支。','[l,r] 的正确公式是什么？','prefix[r+1]-prefix[l]','prefix[r]-prefix[l]','prefix[r+1]-prefix[l+1]','prefix[k] 包含前k项，右端r必须包含在前r+1项中。'),
'''prefix:=make([]int,len(nums)+1)
for i,x:=range nums {
    prefix[i+1]=prefix[i]+x
    trace("前缀下标表示已包含的元素个数",map[string]any{"array":nums,"auxiliary":prefix,"active":[]int{i}})
}
out:=[]int{}
for _,q:=range queries {
    value:=prefix[q[1]+1]-prefix[q[0]];out=append(out,value)
    trace("右累计减左累计得到区间和",map[string]any{"array":nums,"auxiliary":prefix,"pointers":map[string]int{"left":q[0],"right":q[1]},"variables":map[string]any{"sum":value}})
}
return out''',[(([2,-1,4,3],[[0,2],[1,3],[2,2]]),[5,6,4],'多种区间'),(([],[]),[],'空批次'),(([7],[[0,0]]),[7],'单点'),(([-2,-3],[[0,1]]),[-5],'负和')],('O(n+q)','O(n+q)','预处理 O(n)，每次查询 O(1)，结果含 q 项。'))

P(560,'subarray-sum','和为 K 的子数组','Subarray Sum Equals K','prefix-sum',[('nums','[]int'),('k','int')],'int','统计连续且非空的子数组中，元素和恰好等于 k 的个数。',['允许负数、零和空数组；长度不超过10000'],
L('累计账本来到当前页，想找过去哪一页的累计余额恰好少 k，那两页之间就是一段目标流水。','当前前缀为 sum，需要历史前缀 sum-k。历史前缀可能重复，每次出现都对应不同起点。','freq 只统计当前元素之前的前缀和；freq[0]=1 代表空前缀。','登记空前缀：让从第0项开始的答案也能被计数。|查询差额：加入当前值后，答案增加 freq[sum-k]。|再登记当前：查询后才增加 freq[sum]，避免统计空子数组。','用集合会丢失同一前缀和的出现次数。|有负数时窗口和不单调，普通收缩窗口不适用。','为什么查询必须在登记当前前缀之前？','避免 k=0 时把空区间算进去','为了让前缀和有序','因为当前前缀永不复用','当前前缀减自身对应长度为0，题目只要非空子数组。'),
'''freq:=map[int]int{0:1};sum,answer:=0,0
for i,x:=range nums {
    sum+=x;matches:=freq[sum-k];answer+=matches;freq[sum]++
    trace("统计与当前前缀相差k的历史前缀",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"prefix":sum,"need":sum-k,"newMatches":matches,"count":answer,"frequency":freq}})
}
return answer''',[(([1,2,1,2],3),3,'重叠区间'),(([0,0],0),3,'重复前缀'),(([-1,1,0],0),3,'负数抵消'),(([],2),0,'空')],('O(n)','O(n)','每个前缀和做常数次平均 O(1) 哈希操作。'),'medium')

P(523,'continuous-subarray-multiple','连续的子数组和','Continuous Subarray Sum','prefix-sum',[('nums','[]int'),('k','int')],'bool','判断是否存在长度至少为2的连续子数组，其和是 k 的整数倍，0 也算 k 的倍数。',['nums 为非负整数；k 为正整数；允许空数组'],
L('两次累计里程除以同一圈长度后落在同一刻度，说明中间恰好走了若干整圈。','两个前缀和对 k 同余时，差能被 k 整除。保留每个余数最早出现的位置，才能得到最长间隔。','first[r] 记录余数 r 最早出现的前缀末下标；空前缀记为 -1。','登记起点：余数0最早在-1。|比较同余：当前余数若出现过，检查下标差是否至少2。|保留最早：只在首次出现时登记，不能覆盖更早起点。','长度至少2，单个可整除元素不够。|覆盖最早下标会错过后来足够长的区间。','余数相同后还必须检查什么？','两个前缀对应的下标差至少2','原数组是否有序','k 是否大于所有元素','同余保证和为倍数，长度条件仍需独立检查。'),
'''first:=map[int]int{0:-1};rem:=0
for i,x:=range nums {
    rem=(rem+x%k)%k
    previous,exists:=first[rem]
    trace("同余前缀之间的和是k的倍数",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"remainder":rem,"firstIndex":previous,"seen":exists,"distance":i-previous}})
    if exists && i-previous>=2 {
        return true
    }
    if !exists {first[rem]=i}
}
return false''',[(([23,2,4,6,7],6),True,'中间整倍数'),(([6],6),False,'不足两项'),(([0,0],7),True,'零是倍数'),(([1,2,3],7),False,'没有倍数')],('O(n)','O(min(n,k))','每个余数只保存最早位置，最多 k 种余数。'),'medium')

P(525,'contiguous-equal-bits','连续数组：零和一等量','Contiguous Array','prefix-sum',[('nums','[]int')],'int','在只含0和1的数组中，找0与1个数相等的最长连续子数组，返回长度。',['nums 只含0与1，可为空'],
L('把0看成欠一票、1看成得一票，两段累计净票相同，之间就刚好平衡。','把0映射成-1后，目标变成最长和为0的区间；相同前缀和之间的差就是零。','first 保存每个平衡值第一次出现的位置，用最早起点拉长后续区间。','设置空前缀：平衡值0在下标-1出现。|更新平衡：1加一，0减一。|寻找最长：再次出现同一平衡值就计算距离，否则保存首次位置。','只统计整个数组的0、1数量会漏掉内部最长区间。|重复平衡值不能覆盖最早位置。','为什么记录第一次出现的平衡值位置？','同一终点配最早起点才能得到最长区间','第一次一定是答案终点','后来位置对应的和不同','两次平衡值相同都合法，最远的一对长度最大。'),
'''first:=map[int]int{0:-1};balance,best:=0,0
for i,x:=range nums {
    if x==1 {balance++} else {balance--}
    if j,ok:=first[balance];ok {if i-j>best {best=i-j}} else {first[balance]=i}
    trace("相同净票值之间零和一等量",map[string]any{"array":nums,"active":[]int{i},"variables":map[string]any{"balance":balance,"earliest":first[balance],"best":best}})
}
return best''',[(([0,1,0,1,1],),4,'最长前段'),(([0,0],),0,'无平衡段'),(([],),0,'空'),(([1,0,0,1],),4,'整段平衡')],('O(n)','O(n)','平衡值逐项变化，哈希表存最早下标。'),'medium')

P(3,'longest-unique-substring','无重复字符的最长子串','Longest Substring Without Repeating Characters','sliding-window',[('s','string')],'int','返回不含重复字符的最长连续子串长度。本练习将 Unicode 码点（Go rune）作为字符，长度也按码点计算。',['最多1000个Unicode码点，可为空；组合字符不合并为视觉字形'],
L('一排座位只能让每种编号的人出现一次，新来的人与旧人撞号，就从左边请人离开直到不撞号。','窗口始终无重复。知道重复字符上次的位置，可以一次把左端跳到旧位置的下一格。','处理 right 后，[left,right] 中所有码点互不重复，left 从不向后退。','转成码点：让下标与显示的字符一致。|移走重复：上次位置还在窗口内时，left=previous+1。|登记和更新：记下当前位置，用 right-left+1 更新最长长度。','子串必须连续，不是任意挑选的子序列。|旧位置在窗口外时不能回退 left；中文不能用字节长度。','扫描 abba 的最后一个 a，left 应如何变化？','保持在第二个 b 的位置，不回退','回到第一个 b 的位置','回到0','旧 a 已在窗口外；回退会重新把两个 b 包进窗口。'),
'''chars:=[]rune(s);last:=map[rune]int{};left,best:=0,0
for right,c:=range chars {
    previous,exists:=last[c]
    if exists && previous>=left {
        left=previous+1
        trace(fmt.Sprintf("字符%s上次在%d，仍在窗口内：left越过它到%d，排除重复",string(c),previous,left),map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"previous":previous}})
    } else {
        trace("当前字符未在窗口中重复：left不动，旧记录在窗口外也不能令left回退",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"previous":previous,"seenBefore":exists}})
    }
    last[c]=right
    if right-left+1>best {best=right-left+1}
    trace(fmt.Sprintf("登记字符%s的最新位置%d；当前无重复窗口长度%d，历史最长%d",string(c),right,right-left+1,best),map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"character":string(c),"previous":previous,"seen":exists,"length":right-left+1,"best":best}})
}
return best''',[(('abcabcbb',),3,'窗口多次收缩'),(('',),0,'空'),(('abba',),2,'左端不能回退'),(('你好吗你',),3,'Unicode码点'),(('aaaa',),1,'全相同')],('O(n)','O(min(n,U))','n 为码点数，U 为不同码点数；rune 转换另需 O(n) 空间。'),'medium')

P(209,'minimum-subarray-length','长度最小的子数组','Minimum Size Subarray Sum','sliding-window',[('target','int'),('nums','[]int')],'int','找和至少为 target 的最短非空连续子数组长度；不存在则返回0。',['target>0；nums 每项为正整数，可为空'],
L('用连续几天的销售额达成目标，达标后尝试删掉最早一天，让计划尽可能短。','正数保证扩窗只会增加和，缩窗只会减少和；达标时不断缩左端直到刚好失效。','每次外循环完成后窗口和低于 target，所有刚刚达标的左端选择已被结算。','右端进货：把新数加入 sum。|达标就缩：记录长度后移除最左项，反复尝试更短。|处理无解：最佳值未更新则返回0。','必须是正数；带负数时缩窗的单调性失效。|达标后用 for 收缩，不是只缩一次。','为什么达到目标后要持续缩左端？','同一右端可能还有更短的达标窗口','为了让窗口一定为空','因为只能记录最后一个窗口','所有当前达标窗口都要比较，直到和跌破目标才停止。'),
'''left,sum,best:=0,0,len(nums)+1
for right,x:=range nums {
    sum+=x
    trace("扩展右端，累计窗口和",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"sum":sum,"target":target}})
    for sum>=target {
        if right-left+1<best {best=right-left+1}
        sum-=nums[left];left++
        trace("已经达标，移除左端寻找更短窗口",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"sum":sum,"best":best}})
    }
}
if best==len(nums)+1 {
    return 0
}
return best''',[((7,[2,3,1,2,4,3]),2,'需反复收缩'),((8,[1,2,3]),0,'无解'),((4,[4]),1,'单个达标'),((5,[]),0,'空')],('O(n)','O(1)','每项进窗和出窗各最多一次。'),'medium')

P(643,'maximum-average','子数组最大平均数 I','Maximum Average Subarray I','sliding-window',[('nums','[]int'),('k','int')],'float64','找长度恰好为 k 的连续子数组中的最大平均数，返回浮点数。',['1<=k<=len(nums)；nums 非空，可含负数'],
L('比较每连续 k 天的平均表现，所有小组人数一样，只需比较总分。','固定长度时最大平均数与最大总和等价。窗口右移只增一个新数、减一个旧数。','sum 始终是当前长度 k 窗口的总和，best 保存已见最大总和。','首窗求和：先加前k项。|一进一出：后续每步加 nums[right]，减 nums[right-k]。|最后除法：把最大总和转浮点后除以k。','best 初始化为0会把全负数数据算错。|先做整数除法再转浮点会丢失小数。','为什么可以只比较窗口总和？','所有窗口长度同为 k','平均数与长度无关','输入没有负数','分母固定且为正，比较分子与比较平均数等价。'),
'''sum:=0;for i:=0;i<k;i++ {sum+=nums[i]}
best:=sum
trace("建立第一个完整窗口",map[string]any{"array":nums,"pointers":map[string]int{"left":0,"right":k-1},"variables":map[string]any{"sum":sum,"best":best}})
for right:=k;right<len(nums);right++ {
    sum+=nums[right]-nums[right-k];if sum>best {best=sum}
    trace("固定窗口一进一出",map[string]any{"array":nums,"pointers":map[string]int{"left":right-k+1,"right":right},"variables":map[string]any{"sum":sum,"best":best}})
}
return float64(best)/float64(k)''',[(([1,12,-5,-6,50,3],4),12.75,'带小数'),(([-5,-2,-3],2),-2.5,'全负数'),(([7],1),7.0,'单元素'),(([2,4],2),3.0,'全长度')],('O(n)','O(1)','固定长度窗口每次常数更新。'),judge='float')

P(1456,'max-vowels','定长子串中元音的最大数目','Maximum Number of Vowels in a Substring of Given Length','sliding-window',[('s','string'),('k','int')],'int','在长度恰好为 k 的连续子串中，返回最多元音字母数量。元音为 a、e、i、o、u。',['s 只含ASCII小写英文字母；1<=k<=len(s)'],
L('拿一个固定宽度的取景框沿字母排移动，数框里有几颗元音星星。','只需追踪进窗和出窗字符是否是元音，不必重数整个窗口。','count 是当前窗口元音数；窗口形成后 best 保存已见最大值。','右端进入：是元音则 count 加一。|左端离开：窗口超过k时，扣掉离开的元音。|记录满窗：已有k个字符时才更新 best。','辅音不改变计数，不能无条件加减。|这里只处理小写ASCII字节，不能直接套到所有语言元音。','出窗字符是 b 时 count 应怎样变？','不变','减1','清零','计数只描述元音，辅音进出都不影响它。'),
'''vowel:=func(c byte) bool {return c=='a'||c=='e'||c=='i'||c=='o'||c=='u'}
count,best:=0,0
for right:=0;right<len(s);right++ {
    if vowel(s[right]) {count++}
    if right>=k && vowel(s[right-k]) {count--}
    if right>=k-1 && count>best {best=count}
    left:=right-k+1;if left<0 {left=0}
    trace("仅更新进出窗口的元音贡献",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"vowels":count,"best":best}})
}
return best''',[(('abciiidef',3),3,'连续元音'),(('rhythm',2),0,'无元音'),(('aeiou',2),2,'全元音'),(('a',1),1,'单字母')],('O(n)','O(1)','每个字节最多检查两次。'),'medium')

P(438,'find-anagrams','找到字符串中所有字母异位词','Find All Anagrams in a String','sliding-window',[('s','string'),('p','string')],'[]int','返回 s 中所有长度与 p 相同、且字母计数相同的子串起始下标，输出顺序不限。',['s、p 仅含ASCII小写字母；p 非空，s 可为空；下标按字节也即字符'],
L('用模板字母袋沿文本滑动，每个位置只比较袋中各字母数量，不要求排列相同。','异位词必须等长，所以固定窗口长度为 len(p)，比较26个字母计数即可。','窗口计数精确描述当前最多 len(p) 个字母；目标计数保持不变。','建立模板计数：统计 p 的26种字母。|滑动字母袋：右侧加一，超过长度时左侧减一。|比较完整袋：窗口长度达到模板时检查两个计数数组是否相等。','仅比较字符集合会漏掉重复次数。|s 比 p 短时没有完整窗口，应返回空数组。','p="aab" 时窗口 "abb" 为什么不匹配？','a和b的次数不同','字母顺序不同','窗口长度不同','异位词允许重排但不允许改变任一字母的数量。'),
'''var need,window [26]int
for i:=0;i<len(p);i++ {need[p[i]-'a']++}
out:=[]int{}
for right:=0;right<len(s);right++ {
    window[s[right]-'a']++
    if right>=len(p) {window[s[right-len(p)]-'a']--}
    left:=right-len(p)+1
    if left>=0 && window==need {out=append(out,left)}
    if left<0 {left=0}
    trace("比较固定窗口与模板的字母数量",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"auxiliary":out,"variables":map[string]any{"counts":window,"targetCounts":need}})
}
return out''',[(('cbaebabacd','abc'),[0,6],'多处匹配'),(('abab','ab'),[0,1,2],'重叠窗口'),(('a','aa'),[],'不足长度'),(('baa','aa'),[1],'重复字母')],('O(26n)','O(1) 辅助空间','每个完整窗口比较固定26个计数，输出空间另计。'),'medium')

P(567,'permutation-in-string','字符串的排列','Permutation in String','sliding-window',[('s1','string'),('s2','string')],'bool','判断 s2 是否包含一个连续子串，它恰好是 s1 的一种字母重排。',['s1 非空，s2 可为空；均为ASCII小写字母'],
L('钥匙的齿序可以重排，但每种齿的数量必须和锁孔模板一致。','只检查与 s1 等长的窗口。任意窗口的26种计数全相同，就证明存在某个排列。','窗口只保留最近 len(s1) 个字母，need 始终表示模板。','统计模板：记录每种字母数量。|移动固定窗口：加入新字母并移出过期字母。|及时返回：第一个完整计数匹配就返回 true。','不是寻找子序列，字符必须连续。|排序整个 s2 会丢失连续性条件。','s1="ab", s2="acb" 是否成功？','否，a和b没有连续组成长度2窗口','是，a在b前面','是，只要两种字母都出现','排列可以换顺序，但必须落在同一个连续窗口。'),
'''var need,window [26]int
for i:=0;i<len(s1);i++ {need[s1[i]-'a']++}
for right:=0;right<len(s2);right++ {
    window[s2[right]-'a']++
    if right>=len(s1) {window[s2[right-len(s1)]-'a']--}
    left:=right-len(s1)+1;full:=left>=0
    if left<0 {left=0}
    trace("固定长度窗口检查排列计数",map[string]any{"array":strings.Split(s2,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"counts":window,"complete":full,"equal":window==need}})
    if full && window==need {
        return true
    }
}
return false''',[(('ab','eidbaooo'),True,'重排出现'),(('ab','acb'),False,'不连续'),(('a',''),False,'空文本'),(('aab','xxaba'),True,'重复次数')],('O(26m+n)','O(1)','n 为模板长度、m为文本长度，固定26计数。'),'medium')

P(424,'character-replacement','替换后的最长重复字符','Longest Repeating Character Replacement','sliding-window',[('s','string'),('k','int')],'int','最多替换 k 个字符后，求能变成同一种字母的最长连续子串长度。',['s 仅含ASCII大写A-Z，可为空；0<=k<=len(s)'],
L('给一段旗帜统一颜色，保留数量最多的颜色，其他旗帜才需要重染。','窗口长度减最高频字母数量，就是最少替换次数。超过预算就收缩左端。','每次记录 best 前，窗口长度减当前真实最高频数不超过 k。','统计窗口：右端字符计数加一。|核算预算：每次重新取26项中的最大计数。|缩到可行：替换数超 k 就扣掉左端，随后记录窗口长度。','这里每次重算真实最大值，不能误把历史最大当作当前状态展示。|目标不是整个字符串统一，而是选最长连续段。','窗口 AABA、k=1 时为何可行？','保留3个A，只替换1个B','需要替换全部4个字符','只要有A就永远可行','最少替换数等于窗口长度4减最多字母数3。'),
'''var count [26]int
maxCount:=func() int {m:=0;for _,v:=range count {if v>m {m=v}};return m}
left,best:=0,0
for right:=0;right<len(s);right++ {
    count[s[right]-'A']++
    for right-left+1-maxCount()>k {
        count[s[left]-'A']--;left++
        trace("替换预算不足，收缩左端",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"maxFrequency":maxCount(),"budget":k}})
    }
    if right-left+1>best {best=right-left+1}
    trace("当前窗口可在预算内统一颜色",map[string]any{"array":strings.Split(s,""),"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"replacements":right-left+1-maxCount(),"best":best}})
}
return best''',[(('AABABBA',1),4,'预算收缩'),(('ABAB',2),4,'全段可行'),(('',0),0,'空'),(('BAAA',0),3,'不能替换')],('O(26n)','O(1)','每次重算26字母最大频数，左右指针各最多走n步。'),'medium')

P(1004,'max-consecutive-ones-flips','最大连续 1：允许翻转','Max Consecutive Ones III','sliding-window',[('nums','[]int'),('k','int')],'int','最多把 k 个0翻转为1，返回能得到的最长连续1段长度。',['nums 只含0、1，可为空；0<=k<=len(nums)'],
L('道路上的0是需要修补的坑，预算能修 k 个坑，找最长可通行路段。','窗口中0的数量就是修补成本；成本超额就从左端缩短。','完成收缩后，[left,right] 中0的数量不超过k。','记录坑数：右端读到0就加一。|预算超限：不断移走左端，若移走0则成本减一。|刷新长度：所有可行窗口中取最大长度。','窗口长度不是1的数量，翻转的0也占位置。|k=0时仍可以寻找原本连续的1段。','一个可行窗口的长度应该如何计算？','right-left+1，包含将被翻转的0','窗口内原始1的数量','k加数组中所有1的数量','翻转后整个连续窗口都会成为1，长度包括原来的0。'),
'''left,zeros,best:=0,0,0
for right,x:=range nums {
    if x==0 {zeros++}
    for zeros>k {
        if nums[left]==0 {zeros--};left++
        trace("零的数量超预算，收缩左端",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"zeros":zeros,"budget":k}})
    }
    if right-left+1>best {best=right-left+1}
    trace("预算允许整个窗口都变为1",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"zeros":zeros,"best":best}})
}
return best''',[(([1,1,0,0,1,1,1,0],2),7,'窗口含两零'),(([0,0,0],1),1,'全零'),(([],0),0,'空'),(([1,0,1,1],0),2,'不翻转')],('O(n)','O(1)','每个元素最多进入和离开窗口各一次。'),'medium')

P(219,'nearby-duplicate','存在重复元素 II','Contains Duplicate II','sliding-window',[('nums','[]int'),('k','int')],'bool','判断是否有两个不同下标 i、j 满足 nums[i]=nums[j] 且 |i-j|<=k。',['允许空数组、负数；k>=0'],
L('同一个编号在最近 k 次签到里再次出现就报警，更久以前的记录无需留在门口。','窗口集合只保留当前位置之前最多 k 个数，查到相同值就保证距离合格。','检查 i 前，集合包含下标 [max(0,i-k),i) 的值；此前未找到重复。','淘汰过期：移除距离超过k的旧位置。|检查重复：当前值若已在集合里则满足条件。|加入当前：为后续位置提供最近记录。','k=0 时不允许两个不同位置匹配。|只查是否重复而不限制距离会误报。','nums=[1,2,1], k=1 为什么返回假？','相同值相隔2，超过允许距离','数组里没有重复','k必须大于数组长度','重复存在但距离不合格，题目两个条件都要满足。'),
'''window:=map[int]bool{}
for i,x:=range nums {
    if i>k {delete(window,nums[i-k-1])}
    exists:=window[x]
    left:=i-k;if left<0 {left=0}
    trace("只检查最近k个位置的值",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":i},"variables":map[string]any{"duplicate":exists,"distanceLimit":k}})
    if exists {
        return true
    }
    window[x]=true
}
return false''',[(([1,2,1],2),True,'恰好距离'),(([1,2,1],1),False,'距离超限'),(([1,1],0),False,'零距离'),(([],3),False,'空')],('O(n)','O(min(n,k+1))','集合随窗口淘汰过期值，平均常数时间操作。'))

P(713,'product-less-than-k','乘积小于 K 的子数组','Subarray Product Less Than K','sliding-window',[('nums','[]int'),('k','int')],'int','统计乘积严格小于 k 的非空连续子数组数量。',['nums 每项是1到1000的正整数，可为空；0<=k<=1000000'],
L('连乘的包裹体积不能越过限额，固定右端后，能留下的每个起点都是一份合格订单。','正整数保证移掉左端不会让乘积变大。窗口可行时，其内部所有以当前右端结尾的后缀也可行。','收缩后 product 是 [left,right] 的乘积且小于k，该右端贡献 right-left+1 个答案。','排除低限额：k<=1时正整数乘积无解。|乘入新项：超限就反复除掉左端。|按后缀计数：窗口内每个起点都贡献一个有效子数组。','严格小于意味着等于k也必须收缩。|不是每个窗口只加1，而是加窗口长度。','可行窗口长度为3时，当前右端新增几个答案？','3个','1个','6个','以当前右端结尾的合法子数组分别从窗口内三个位置开始。'),
'''if k<=1 {
    return 0
}
left,product,answer:=0,1,0
for right,x:=range nums {
    product*=x
    for product>=k && left<=right {
        product/=nums[left];left++
        trace("乘积达到上限，除去左端",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"product":product}})
    }
    answer+=right-left+1
    trace("当前窗口每个后缀都形成一个新答案",map[string]any{"array":nums,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"product":product,"newCount":right-left+1,"total":answer}})
}
return answer''',[(([10,5,2,6],100),8,'多个后缀'),(([1,1],1),0,'严格小于1'),(([1,1,1],2),6,'全体子数组'),(([],10),0,'空')],('O(n)','O(1)','左右端点各至多移动n次。'),'medium')

P(206,'reverse-linked-list','反转链表','Reverse Linked List','linked-list',[('head','*ListNode')],'*ListNode','反转单链表的连接方向，返回新头节点。输入用数值数组表示从头到尾的链表，输出同样按链顺序展示。',['无环单链表，允许空；节点值可重复'],
L('一列车厢的挂钩都朝后，要逐节转向；转之前先记住下一节在哪里，免得断线找不到。','用 prev 保存已经反转好的前半段，current 指向待处理头。每次保存 next，改向，再前移。','prev 是已反转前缀的头，current 是尚未处理后缀的头；两部分合起来覆盖全部原节点。','暂存后继：next=current.Next，在改指针前保住未处理链。|反转一条边：current.Next=prev，让当前节点接到已反转链头。|推进两头：prev=current，current=next；最后 prev 就是新头。','没保存 next 就改 Next，会丢失剩余链。|返回旧 head 会只得到原来的首节点；应返回 prev。','为什么要先保存 current.Next？','改向后原来的后继连接会被覆盖','因为节点值会被清零','为了创建一份新链表','单链表没有向前索引，必须先保留通往未处理后缀的指针。'),
'''var prev *ListNode
current:=head
for current!=nil {
    next:=current.Next
    current.Next=prev
    prev=current;current=next
    trace("保存后继后反转当前边，再移动两个头",map[string]any{"array":listValues(prev),"auxiliary":listValues(current),"pointers":map[string]int{"reversedHead":0},"variables":map[string]any{"reversed":listValues(prev),"remaining":listValues(current)}})
}
return prev''',[(([1,3,5,7],),[7,5,3,1],'逐节点反转'),(([],),[],'空链表'),(([9],),[9],'单节点'),(([2,2,4],),[4,2,2],'重复值')],('O(n)','O(1)','每条链接改一次，只维护三个指针；追踪快照不计入算法辅助空间。'))

P(21,'merge-two-lists','合并两个有序链表','Merge Two Sorted Lists','linked-list',[('list1','*ListNode'),('list2','*ListNode')],'*ListNode','把两条非递减单链表合并为一条非递减链表，复用已有节点并返回新头。',['两链均无环且节点互不共享，可为空；各自非递减'],
L('从两条已经排好号码的传送带取货，每次接走较小的带头货物。','两个头分别是各自剩余最小值，选更小的就能保证输出顺序。哨兵让第一节点与后续节点一样处理。','tail 之前的已接入前缀有序；两个输入头指向尚未选取的剩余链。','设置哨兵：dummy.Next 将最终指向真正头节点。|选择较小头：链接到 tail，并推进被选输入和 tail。|接上剩余：一边用尽后，另一边已整体有序，可以直接接上。','返回 dummy.Next 而不是值为0的哨兵。|移动被选链的头，不要两边一起移动。','为什么一边空后可整段接上另一边？','另一边内部已排序且不小于最后选出的值','另一边一定只有一个节点','合并允许剩余部分无序','已选取的是两个头中较小者，剩余链的顺序和下界都已得到保证。'),
'''dummy:=&ListNode{};tail:=dummy
for list1!=nil && list2!=nil {
    if list1.Val<=list2.Val {tail.Next=list1;list1=list1.Next} else {tail.Next=list2;list2=list2.Next}
    tail=tail.Next
    trace("接入较小的头节点，推进对应输入",map[string]any{"array":listValues(dummy.Next),"auxiliary":listValues(list2),"variables":map[string]any{"chosen":tail.Val,"remainingLeft":listValues(list1),"remainingRight":listValues(list2)}})
}
if list1!=nil {tail.Next=list1} else {tail.Next=list2}
trace("把未用尽的有序后缀直接接上",map[string]any{"array":listValues(dummy.Next)})
return dummy.Next''',[(([1,4,7],[2,3,8]),[1,2,3,4,7,8],'交错合并'),(([],[]),[],'双空'),(([],[2,3]),[2,3],'单边空'),(([1,1],[1]),[1,1,1],'重复值')],('O(m+n)','O(1)','复用节点，只额外创建一个哨兵。'))

P(83,'delete-list-duplicates','删除排序链表中的重复元素','Remove Duplicates from Sorted List','linked-list',[('head','*ListNode')],'*ListNode','非递减链表中每个值只保留一个节点，返回去重后的头。',['无环链表，非递减，允许空；重复节点相邻'],
L('排好队的同姓人员只留一个代表，队首代表跳过后面所有同姓者。','当前节点与后继同值，就让当前直接连接后继的后继；当前不动，继续检查下一重复。','current 之前已经去重；current 是当前同值段保留的代表。','比较相邻：只有 current 与 current.Next 都存在时比较。|跳过重复：同值时绕过后继，current 不前进。|进入新段：不同值才推进 current。','删除一次后立即前进会漏掉三连重复。|非有序链表不能只靠比较相邻值去重。','连续三个2时删除一个后 current 应怎么办？','留在原代表处继续比较后继','直接跳到链表末尾','移动到刚删除节点','留在代表处才能继续清掉同一段中剩余的重复节点。'),
'''current:=head;position:=0
for current!=nil && current.Next!=nil {
    if current.Val==current.Next.Val {current.Next=current.Next.Next} else {current=current.Next;position++}
    trace("相同就绕过后继，不同才进入下一段",map[string]any{"array":listValues(head),"pointers":map[string]int{"current":position}})
}
return head''',[(([1,1,2,3,3],),[1,2,3],'多个重复段'),(([],),[],'空'),(([2,2,2],),[2],'三连重复'),(([1,2],),[1,2],'无重复')],('O(n)','O(1)','每步删除一个节点或前进一个节点。'))

P(203,'remove-list-elements','移除链表元素','Remove Linked List Elements','linked-list',[('head','*ListNode'),('val','int')],'*ListNode','删除链表中所有值等于 val 的节点，保留其余节点顺序，返回新头。',['无环链表，允许空，允许连续多个待删节点'],
L('从车厢串中拆掉指定颜色的车厢，站在前一节上改挂钩最方便。','哨兵作为头节点的前驱，使删除首节点与删除中间节点用同一条规则。','prev 前方所有节点已处理；prev.Next 是下一个待检查节点。','添加哨兵：dummy.Next=head，prev从dummy开始。|检查后继：命中则 prev.Next=prev.Next.Next。|只在保留时前进：删除后继续检查新的后继。','删除后也前进 prev 会跳过连续待删节点。|头可能被删除，最后要返回 dummy.Next。','哨兵解决了什么特殊情况？','删除头节点时缺少前驱的问题','链表值不能重复的问题','循环链表检测的问题','统一让每个待删节点都有一个可修改Next的前驱。'),
'''dummy:=&ListNode{Next:head};prev:=dummy;position:=-1
for prev.Next!=nil {
    removed:=prev.Next.Val==val
    if removed {prev.Next=prev.Next.Next} else {prev=prev.Next;position++}
    trace("检查前驱的后继，删除后前驱保持不动",map[string]any{"array":listValues(dummy.Next),"pointers":map[string]int{"previous":position},"variables":map[string]any{"removed":removed,"target":val}})
}
return dummy.Next''',[(([6,1,6,2,6],6),[1,2],'头中尾删除'),(([3,3],3),[],'全部删除'),(([],1),[],'空'),(([1,2],8),[1,2],'未命中')],('O(n)','O(1)','一次遍历，使用一个哨兵和前驱指针。'))

P(876,'middle-node','链表的中间结点','Middle of the Linked List','linked-list',[('head','*ListNode')],'*ListNode','返回链表的中间节点，并以从该节点开始的后缀数组展示。长度为偶数时选择靠后的那个中间节点；空链表返回空。',['无环链表，允许空；偶数长度返回第二个中点'],
L('两人同时沿路出发，一人每次走一步，一人每次走两步；快者到终点时慢者走了一半。','用快慢速度关系找中点，不需要预先知道链表长度。','每轮后 slow 前进 t 步，fast 前进2t步，快指针决定何时停止。','同头起步：slow与fast都从head开始。|双速推进：fast及其Next存在时，慢走一步快走两步。|读取慢者：快者不能再走两步时，slow就是约定中点。','只检查 fast 不检查 fast.Next 会访问空指针。|偶数长度不同初始化会影响选前中点还是后中点。','长度4时慢指针最终在第几个节点？','第3个','第2个','第4个','两轮后慢者从第1个到第3个，正是后一个中点。'),
'''slow,fast:=head,head;step:=0
for fast!=nil && fast.Next!=nil {
    slow=slow.Next;fast=fast.Next.Next;step++
    trace("慢走一步，快走两步",map[string]any{"array":listValues(head),"pointers":map[string]int{"slow":step,"fast":2*step},"variables":map[string]any{"slowSteps":step}})
}
return slow''',[(([1,2,3,4,5],),[3,4,5],'奇数中点'),(([1,2,3,4],),[3,4],'偶数后中点'),(([9],),[9],'单节点'),(([],),[],'空')],('O(n)','O(1)','快指针遍历全链，慢指针走约一半。'))

P(19,'remove-nth-from-end','删除链表的倒数第 N 个结点','Remove Nth Node From End of List','linked-list',[('head','*ListNode'),('n','int')],'*ListNode','删除链表倒数第 n 个节点并返回头。n=1表示删除尾节点。',['链表非空无环；1<=n<=链表长度'],
L('让前面的人先走 n 步，之后两人保持间距；前人到尾时，后人就在待删节点前面。','需要找到的是待删节点的前驱。哨兵加快慢指针固定间隔，让删除头也能统一。','fast 与 slow 之间始终相距 n 个节点；fast 到尾时 slow 在待删节点之前。','哨兵起步：两指针都指向dummy。|拉开间距：fast先走n步；随后在fast.Next存在时一起走。|绕过目标：slow.Next=slow.Next.Next，返回dummy.Next。','要停在前驱，不能把slow停在目标本身。|n等于长度会删除头，需要哨兵。','为什么 fast 停在尾节点而不是尾后时删除 slow.Next？','此时 slow 正好是目标前驱','此时 slow 一定是头','尾节点值用于匹配目标','初始n步间距加上哨兵，使末尾位置对应倒数第n项的前驱。'),
'''dummy:=&ListNode{Next:head};slow,fast:=dummy,dummy;fastIndex:=-1;slowIndex:=-1
for i:=0;i<n;i++ {
    fast=fast.Next;fastIndex++
    trace("快指针先拉开n步间隔",map[string]any{"array":listValues(dummy.Next),"pointers":map[string]int{"slow":slowIndex,"fast":fastIndex},"variables":map[string]any{"gap":i+1}})
}
for fast.Next!=nil {
    slow=slow.Next;fast=fast.Next;slowIndex++;fastIndex++
    trace("保持间隔同步推进",map[string]any{"array":listValues(dummy.Next),"pointers":map[string]int{"slow":slowIndex,"fast":fastIndex},"variables":map[string]any{"gap":n}})
}
slow.Next=slow.Next.Next
trace("慢指针绕过待删除的后继",map[string]any{"array":listValues(dummy.Next)})
return dummy.Next''',[(([1,2,3,4,5],2),[1,2,3,5],'倒数第二'),(([1],1),[],'删除唯一节点'),(([1,2,3],3),[2,3],'删除头'),(([1,2],1),[1],'删除尾')],('O(n)','O(1)','指针总移动次数线性，使用常数辅助节点。'),'medium')

P(234,'palindrome-list','回文链表','Palindrome Linked List','linked-list',[('head','*ListNode')],'bool','判断链表从前往后的值序列是否与反向序列相同。本课采用复制数值后双指针比较的入门方法，不修改链表。',['无环单链表，允许空；比较值而非节点地址'],
L('链表只能顺着读，把号码抄到纸上后，就可以从纸带两头对照。','数组支持按下标访问两端，因此用 O(n) 空间换取清晰的镜像比较。','复制数组保存原链全部值；两指针外侧已确认成对相等。','顺序抄写：沿Next收集所有节点值。|两端比较：任一对不同就返回false。|逐步内缩：全部配对成功则为回文。','相同值的两个节点不是同一地址，不能比较地址。|这是O(n)空间方案，不应宣称原地O(1)。','此解法为何需要额外空间？','单链表不能直接从尾向前遍历，先复制成数组','因为回文必须排序','因为链表没有长度','数组让反向访问变得直接，代价是保存全部值。'),
'''values:=listValues(head)
trace("顺序复制链表值，获得可双向索引的纸带",map[string]any{"array":values})
for left,right:=0,len(values)-1;left<right;left,right=left+1,right-1 {
    same:=values[left]==values[right]
    trace("对照两端值是否镜像相等",map[string]any{"array":values,"pointers":map[string]int{"left":left,"right":right},"variables":map[string]any{"equal":same}})
    if !same {
        return false
    }
}
return true''',[(([1,2,2,1],),True,'偶数回文'),(([1,2,1],),True,'奇数回文'),(([1,2],),False,'不同'),(([],),True,'空链')],('O(n)','O(n)','一次复制和一次两端比较；不修改节点链接。'))

P(2,'add-two-numbers','两数相加','Add Two Numbers','linked-list',[('l1','*ListNode'),('l2','*ListNode')],'*ListNode','两条非空链表分别按低位到高位存放两个非负整数的十进制数字，返回同样倒序存放的和。',['每个节点值在0..9；除数字0外，最高位非0','输入非空且无环，节点数可不同'],
L('像竖式加法一样从个位向高位处理，链表的头刚好就是个位。','每位相加再加进位，个位用sum%10，送往高位的进位用sum/10。','结果已构造的低位完全正确；carry 是传入下一位的进位。','读取当前位：某条链已经结束就按0处理。|拆开和：创建值为sum%10的新节点，carry=sum/10。|直到进位消失：两链都空但carry仍在时还要生成一位。','不能把整条链先转int，长数字会溢出。|循环必须考虑最后剩余的进位。','9+9 的本位与进位分别是什么？','本位8，进位1','本位18，进位0','本位1，进位8','18=1×10+8，链表本位只能存0到9。'),
'''dummy:=&ListNode{};tail:=dummy;carry:=0
for l1!=nil || l2!=nil || carry!=0 {
    sum:=carry
    if l1!=nil {sum+=l1.Val;l1=l1.Next}
    if l2!=nil {sum+=l2.Val;l2=l2.Next}
    tail.Next=&ListNode{Val:sum%10};tail=tail.Next;carry=sum/10
    trace("写入当前低位，把进位传到下一位",map[string]any{"array":listValues(dummy.Next),"variables":map[string]any{"sum":sum,"digit":sum%10,"carry":carry,"remainingLeft":listValues(l1),"remainingRight":listValues(l2)}})
}
return dummy.Next''',[(([2,4,3],[5,6,4]),[7,0,8],'342加465'),(([0],[0]),[0],'双零'),(([9,9],[1]),[0,0,1],'连续进位'),(([1],[9,9]),[0,0,1],'长度不同')],('O(max(m,n))','O(max(m,n))','按位处理一次，为结果创建新节点；辅助进位为常数。'),'medium')

P(24,'swap-pairs','两两交换链表中的节点','Swap Nodes in Pairs','linked-list',[('head','*ListNode')],'*ListNode','每相邻两个节点交换位置，奇数长度的最后节点保持原位。要求改链接而不是仅交换值。',['无环链表，可为空；必须保留节点并改连接'],
L('队伍两两换位，前方的领队负责把交换后的这对重新接回大队伍。','用前驱prev、第一节点a和第二节点b，按保存关系重接三条边。','prev 之前所有完整节点对已交换；prev.Next 是下一对的第一项。','识别完整一对：prev.Next和其Next都存在才处理。|重接三条边：a.Next=b.Next，b.Next=a，prev.Next=b。|移到本对尾：交换后a在后面，让prev=a。','直接改a.Next后再去找b会丢失第二节点，应先保存a、b。|奇数剩余一个节点不交换。','交换后哪个节点成为当前这对的尾？','原来的第一节点a','原来的第二节点b','原来的前驱prev','a与b互换后顺序变为b→a，因此下一轮前驱应设为a。'),
'''dummy:=&ListNode{Next:head};prev:=dummy;position:=0
for prev.Next!=nil && prev.Next.Next!=nil {
    a,b:=prev.Next,prev.Next.Next
    a.Next=b.Next;b.Next=a;prev.Next=b
    prev=a
    trace("把一对a→b重接为b→a",map[string]any{"array":listValues(dummy.Next),"active":[]int{position,position+1},"variables":map[string]any{"firstAfterSwap":b.Val,"secondAfterSwap":a.Val}})
    position+=2
}
return dummy.Next''',[(([1,2,3,4],),[2,1,4,3],'两对'),(([1,2,3],),[2,1,3],'奇数末尾'),(([1],),[1],'单节点'),(([],),[],'空')],('O(n)','O(1)','每两个节点只重连固定三条边。'),'medium')

P(328,'odd-even-list','奇偶链表','Odd Even Linked List','linked-list',[('head','*ListNode')],'*ListNode','按原来从1开始的位置，把奇数位置节点集中到前面、偶数位置节点放后面，两组内部保持原序。这里的奇偶指位置，不是节点值。',['无环链表，允许空；节点编号从1开始'],
L('按原站位分成奇数队和偶数队，两队各自保持顺序，最后让偶数队接在奇数队后。','odd和even分别维护两条链的尾部，交替跳过另一组节点；保存evenHead用于最后拼接。','已处理的奇数节点串与偶数节点串各自有序；odd、even是当前尾。','处理空链：无头直接返回。|分离两队：odd接even.Next，再让even接新的odd.Next。|拼接队伍：odd.Next=evenHead，把偶数队整体放后面。','奇偶是原位置，不是Val%2。|必须预先保存偶数头，否则遍历完找不到拼接入口。','[2,1,4,3] 按奇偶位置分组后是什么？','[2,4,1,3]','[1,3,2,4]','[2,1,4,3]','原第1、3位为2、4，原第2、4位为1、3。'),
'''if head==nil {
    return head
}
odd,even:=head,head.Next;evenHead:=even
for even!=nil && even.Next!=nil {
    odd.Next=even.Next;odd=odd.Next
    even.Next=odd.Next;even=even.Next
    trace("奇偶两条链各自接入下一个同组节点",map[string]any{"array":listValues(head),"auxiliary":listValues(evenHead),"variables":map[string]any{"oddTail":odd.Val}})
}
odd.Next=evenHead
trace("奇数链尾接回偶数链头",map[string]any{"array":listValues(head)})
return head''',[(([1,2,3,4,5],),[1,3,5,2,4],'奇数长度'),(([2,1,4,3],),[2,4,1,3],'按位置不按值'),(([],),[],'空'),(([7],),[7],'单节点')],('O(n)','O(1)','每个节点只改常数次链接，无额外节点数组参与算法。'),'medium')

P(20,'valid-parentheses','有效的括号','Valid Parentheses','stack',[('s','string')],'bool','字符串只含 ()[]{}，判断括号是否按类型正确配对且嵌套顺序合法。空字符串有效。',['仅包含六种ASCII括号字符，可为空'],
L('打开的盒子一层套一层，关盒时必须先关最后打开的那一个。','左括号是未完成的任务；右括号只能匹配栈顶，也就是最近未关闭的左括号。','栈从底到顶保存已扫描前缀中尚未匹配的左括号，栈顶必须最先关闭。','遇左括号入栈：记录一个新的未完成任务。|遇右括号核对：空栈或栈顶类型不对立即失败，匹配则弹出。|检查剩余：文本结束时栈必须为空。','只比较左右括号总数会漏掉([)]这种交叉。|访问栈顶前先检查非空。','([)] 为什么无效？','右圆括号遇到的栈顶是左方括号','左右括号总数不同','不能混用多种括号','嵌套要求后打开先关闭；计数正确仍可能次序错误。'),
'''stack:=[]byte{};matching:=map[byte]byte{')':'(',']':'[','}':'{'}
for i:=0;i<len(s);i++ {
    c:=s[i]
    if c=='(' || c=='[' || c=='{' {
        stack=append(stack,c)
        trace(fmt.Sprintf("遇到左括号%s：打开新层并压栈，之后必须优先关闭它",string(c)),map[string]any{"array":strings.Split(s,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"current":i}})
    } else {
        ok:=len(stack)>0 && stack[len(stack)-1]==matching[c]
        trace(fmt.Sprintf("遇到右括号%s：要求栈顶为%s，实际匹配=%t",string(c),string(matching[c]),ok),map[string]any{"array":strings.Split(s,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"current":i},"variables":map[string]any{"matchesTop":ok}})
        if !ok {
            return false
        }
        stack=stack[:len(stack)-1]
        trace("匹配成功，弹出已经关闭的一层",map[string]any{"array":strings.Split(s,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"current":i}})
    }
}
return len(stack)==0''',[(('{[()]}',),True,'完整嵌套'),(('([)]',),False,'交叉错误'),(('',),True,'空'),((']',),False,'先关闭'),(('((',),False,'未关闭')],('O(n)','O(n)','每个括号入栈、出栈至多各一次。'))

P(496,'next-greater-element','下一个更大元素 I','Next Greater Element I','stack',[('nums1','[]int'),('nums2','[]int')],'[]int','nums1 是 nums2 的值子集，两边各自无重复。对 nums1 每个值，返回它在 nums2 中右侧遇到的第一个更大值，没有则返回-1。',['nums2 元素互异；nums1 元素互异且均在nums2中；均可为空'],
L('一队待回复的人等右边第一个更高的人出现，新来高个子可以一次回复栈顶多个矮个子。','单调递减栈保存尚未找到更大值的元素。新值比栈顶大就成为它的第一个更大值。','栈内值从底到顶递减，且每个值在已扫描右侧都未遇到更大值。','扫描大数组：用栈保存待回答元素。|解决较小栈顶：当前值大于栈顶时弹出，并登记答案。|按小数组读取：字典不存在的值返回-1。','需要右侧第一个更大，不是右侧最大。|通过值做字典键依赖nums2无重复。','当前值为何是被弹元素的第一个更大值？','它一直留在栈中，说明之前没有更大值出现','当前值是数组最大值','弹栈元素与当前值必须相邻','若此前已有更大值，该元素当时就会被弹出并回答。'),
'''stack:=[]int{};next:=map[int]int{}
for i,x:=range nums2 {
    for len(stack)>0 && stack[len(stack)-1]<x {
        value:=stack[len(stack)-1];stack=stack[:len(stack)-1];next[value]=x
        trace("当前值回答一个等待中的较小值",map[string]any{"array":nums2,"stack":stack,"active":[]int{i},"variables":map[string]any{"waitingValue":value,"nextGreater":x}})
    }
    stack=append(stack,x)
    trace("当前值进入递减等待栈",map[string]any{"array":nums2,"stack":stack,"active":[]int{i}})
}
out:=make([]int,len(nums1))
for i,x:=range nums1 {if v,ok:=next[x];ok {out[i]=v} else {out[i]=-1}}
return out''',[(([4,1,2],[1,3,4,2]),[-1,3,-1],'按查询顺序'),(([],[]),[],'空'),(([2],[2]),[-1],'无右侧'),(([1,3],[1,3,5]),[3,5],'首个更大')],('O(n+m)','O(n)','每个nums2元素入栈出栈各至多一次，再回答m项。'))

P(503,'next-greater-circular','下一个更大元素 II','Next Greater Element II','stack',[('nums','[]int')],'[]int','把数组视为环，越过末尾可回到开头。对每个位置返回向右绕行时遇到的第一个严格更大值，最多绕一圈；没有则-1。',['允许空数组和重复值；更大必须严格大于'],
L('在圆形看台寻找顺时针第一个比自己高的人，走到出口后还可从入口继续。','把数组逻辑上扫描两遍，第二遍只回答第一遍留下的问题，不再重复入栈。','栈存未找到答案的原下标，对应值从底到顶非递增。','初始化缺省：每个答案先设-1。|逻辑绕一圈：访问 nums[step%n]，总共2n步。|只入栈一次：第一遍压下标，第二遍仅弹出能回答的旧下标。','栈保存下标才能区别重复值。|相等不是更大，不能用<=条件弹栈。','为什么第二遍不再入栈？','原来的n个位置已经登记，重复入栈没有新问题','第二遍值都更小','环只允许访问n+1次','第二遍用于让原位置看到回绕后面的候选，不需要制造重复任务。'),
'''n:=len(nums);out:=make([]int,n);for i:=range out {out[i]=-1};stack:=[]int{}
for step:=0;step<2*n;step++ {
    i:=step%n
    for len(stack)>0 && nums[stack[len(stack)-1]]<nums[i] {
        j:=stack[len(stack)-1];stack=stack[:len(stack)-1];out[j]=nums[i]
        trace("当前值解答回绕路径上的等待位置",map[string]any{"array":nums,"stack":stack,"auxiliary":out,"pointers":map[string]int{"current":i,"answered":j},"variables":map[string]any{"pass":step/n+1}})
    }
    if step<n {stack=append(stack,i)}
    trace("维护尚未遇到严格更大值的下标",map[string]any{"array":nums,"stack":stack,"auxiliary":out,"pointers":map[string]int{"current":i}})
}
return out''',[(([1,2,1],),[2,-1,2],'回绕回答'),(([],),[],'空'),(([3,3],),[-1,-1],'相等不算'),(([3,2,1],),[-1,3,3],'下降环')],('O(n)','O(n)','扫描两遍，每个原下标只入栈一次。'),'medium')

P(739,'daily-temperatures','每日温度','Daily Temperatures','stack',[('temperatures','[]int')],'[]int','对每一天返回还要等几天才会出现更高温度；未来没有更高温度则记0。',['允许空数组；温度为整数，重复温度不算升温'],
L('每一天都领一张等待升温的号码牌，暖和的新一天可以替很多旧日子结束等待。','递减栈存日期下标，当前温度高于栈顶那天时，用日期差回答等待天数。','栈里日期尚未等到升温，对应温度从底到顶非递增。','按日扫描：新温度到来。|回答较冷日：反复弹出温度更低的日期，答案为今天减那天。|登记今天：今天还没未来信息，压入等待栈。','答案是天数差，不是温度差。|相同温度不能结束等待。','第2天温度30、第5天首次升到31，等待几天？','3天','1天','4天','等待长度按下标相减5-2，不按温差计算。'),
'''out:=make([]int,len(temperatures));stack:=[]int{}
for day,temp:=range temperatures {
    for len(stack)>0 && temperatures[stack[len(stack)-1]]<temp {
        old:=stack[len(stack)-1];stack=stack[:len(stack)-1];out[old]=day-old
        trace("更暖的一天到来，结算等待天数",map[string]any{"array":temperatures,"stack":stack,"auxiliary":out,"pointers":map[string]int{"today":day,"answered":old},"variables":map[string]any{"wait":day-old}})
    }
    stack=append(stack,day)
    trace("今天进入等待栈",map[string]any{"array":temperatures,"stack":stack,"auxiliary":out,"pointers":map[string]int{"today":day}})
}
return out''',[(([73,74,75,71,69,72,76,73],),[1,1,4,2,1,1,0,0],'多次弹栈'),(([],),[],'空'),(([30,30,31],),[2,1,0],'相同需继续等'),(([5,4,3],),[0,0,0],'持续下降')],('O(n)','O(n)','每个日期最多入栈一次、出栈一次。'),'medium')

P(150,'evaluate-rpn','逆波兰表达式求值','Evaluate Reverse Polish Notation','stack',[('tokens','[]string')],'int','计算后缀表达式：数字入栈，操作符取最近的两个值运算。支持+、-、*、/；整数除法向0截断。',['表达式有效且非空，运算及结果处于32位整数范围','除数不为0；负数作为完整字符串如"-3"'],
L('收银台把金额暂放托盘，遇到运算指令就取最上面两项算完，再放回一个结果。','后缀式把操作符放在两个操作数之后，因此栈顶恰好保存最近待合并的子表达式结果。','栈内每个数都是已读前缀中一个尚未被上层操作消费的子表达式值。','数字入栈：解析有符号整数。|取出两项：先弹出的是右操作数b，后弹出的是左操作数a。|结果归栈：计算a运算b，最后栈中只剩一个值。','减法和除法不能交换弹出顺序。|Go整数除法向0截断，负数不能按向下取整理解。','栈顶依次弹出3和8，遇到减号应算什么？','8-3','3-8','8+3','先弹出右操作数，再弹出左操作数，顺序对非交换运算至关重要。'),
'''stack:=[]int{}
for i,token:=range tokens {
    if token=="+" || token=="-" || token=="*" || token=="/" {
        b,a:=stack[len(stack)-1],stack[len(stack)-2];stack=stack[:len(stack)-2];value:=0
        switch token {case "+":value=a+b;case "-":value=a-b;case "*":value=a*b;case "/":value=a/b}
        stack=append(stack,value)
    } else {value,_:=strconv.Atoi(token);stack=append(stack,value)}
    trace("数字暂存，操作符合并最近两个子结果",map[string]any{"array":tokens,"stack":stack,"pointers":map[string]int{"token":i},"variables":map[string]any{"current":token}})
}
return stack[0]''',[((['2','3','+','4','*'],),20,'嵌套结果'),((['8','3','-'],),5,'减法顺序'),((['-7','3','/'],),-2,'负数向零'),((['42'],),42,'单个数字')],('O(n)','O(n)','每个记号处理一次，数值栈最多线性大小。'),'medium')

P(394,'decode-string','字符串解码','Decode String','stack',[('s','string')],'string','把 k[内容] 展开为内容重复 k 次，内容可以嵌套编码。例如2[a3[b]]表示两份abbb。',['编码有效；普通字符仅ASCII小写字母，次数为正整数','展开结果长度不超过10000；数字只表示重复次数'],
L('遇到一个套盒先暂停外层包装，记住外层已完成内容和重复次数，内层做完再取回来继续。','栈保存被暂停的外层上下文；右括号意味着内层完成，可以重复后接回外层。','current 是当前最内层已经解码的内容，栈保存每层尚未恢复的外层前缀与次数。','读完整数字：number=number*10+digit，支持多位次数。|左括号入栈：保存current和number，然后清空处理内层。|右括号恢复：弹出外层前缀，拼接重复后的current。','多位次数不能只保留最后一位。|每次进入新层要重置number和current。','进入3[之前为什么保存已有current？','内层结束后要把结果接回外层前缀','因为已有内容应该丢弃','因为所有层重复次数相同','嵌套会暂停外层处理，栈承担保存与恢复上下文的职责。'),
'''counts:=[]int{};prefixes:=[]string{};current:="";number:=0
for i:=0;i<len(s);i++ {
    c:=s[i]
    if c>='0' && c<='9' {number=number*10+int(c-'0')} else if c=='[' {
        counts=append(counts,number);prefixes=append(prefixes,current);number=0;current=""
    } else if c==']' {
        last:=len(counts)-1;current=prefixes[last]+strings.Repeat(current,counts[last]);counts=counts[:last];prefixes=prefixes[:last]
    } else {current+=string(c)}
    trace("按括号层次保存或恢复解码上下文",map[string]any{"array":strings.Split(s,""),"stack":counts,"pointers":map[string]int{"current":i},"variables":map[string]any{"decoded":current,"pendingNumber":number,"outerPrefixes":prefixes}})
}
return current''',[(('2[a3[b]]',),'abbbabbb','嵌套'),(('10[x]',),'xxxxxxxxxx','多位次数'),(('abc',),'abc','普通文本'),(('2[ab]c',),'ababc','尾部文字')],('O(nL)','O(n+L)','L为输出长度；此入门实现用不可变字符串拼接，最坏反复复制，保守上界O(nL)。'),'medium')

P(1047,'remove-adjacent-duplicates','删除字符串中相邻重复项','Remove All Adjacent Duplicates In String','stack',[('s','string')],'string','反复删除相邻且相同的两个字母，直到无法继续，返回最终字符串。',['s 只含ASCII小写字母，可为空'],
L('相同颜色的两张相邻卡片会抵消，抵消后原本隔开的两边可能再次碰到一起。','栈保存已经完全消除相邻重复的前缀，新字符只可能与栈顶产生新的抵消。','栈代表当前已读前缀的最终简化结果，内部没有相邻相同字符。','检查栈顶：与新字符相同就弹出。|保留不同：空栈或不同就入栈。|读出结果：一次扫描就完成所有连锁消除。','只做一轮原字符串相邻删除会漏掉连锁反应。|每次删除两个，不是把整段重复只保留一个。','abbaca 中删除 bb 后为什么还要删除 aa？','删除让两侧a变成相邻','所有a都必须删除','因为结果必须只含不同字母','新产生的相邻关系需要继续处理，栈顶比较自然实现连锁反应。'),
'''stack:=[]byte{}
for i:=0;i<len(s);i++ {
    removed:=len(stack)>0 && stack[len(stack)-1]==s[i]
    if removed {stack=stack[:len(stack)-1]} else {stack=append(stack,s[i])}
    trace("新字符只与已简化前缀的栈顶相遇",map[string]any{"array":strings.Split(s,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"current":i},"variables":map[string]any{"cancelledPair":removed}})
}
return string(stack)''',[(('abbaca',),'ca','连锁抵消'),(('',),'','空'),(('aaaa',),'','全部成对'),(('abc',),'abc','无抵消')],('O(n)','O(n)','每个字节入栈或抵消一次。'))

P(844,'backspace-compare','比较含退格的字符串','Backspace String Compare','stack',[('s','string'),('t','string')],'bool','把 # 当作退格键，删除已经输入的最后一个字母；空文本上退格不产生变化。判断两段按键输入后的文本是否相同。',['s、t 只含ASCII小写字母和#，可为空'],
L('模拟编辑器打字，普通键追加字符，退格只撤销最末一个还留下的字符。','栈就是当前屏幕内容，退格对应弹栈；两边分别模拟后比较。','处理任一输入前缀后，栈恰好等于此时编辑器显示的文本。','普通键入栈：保留字母。|退格弹出：仅在非空时删除栈顶。|比较屏幕：两段输入的最终字符串相等即返回真。','连续退格可能把文本清空，不能对空栈切片到负数。|比较原始输入长度没有意义。','输入 ##a# 最终是什么？','空字符串','a','##','前两个退格在空文本上无效，a随后又被退格删除。'),
'''build:=func(text string) string {
    stack:=[]byte{}
    for i:=0;i<len(text);i++ {
        if text[i]=='#' {if len(stack)>0 {stack=stack[:len(stack)-1]}} else {stack=append(stack,text[i])}
        trace("退格撤销最后仍保留的字符",map[string]any{"array":strings.Split(text,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"current":i},"variables":map[string]any{"screen":string(stack)}})
    }
    return string(stack)
}
a,b:=build(s),build(t)
return a==b''',[(('ab#c','ad#c'),True,'不同操作同结果'),(('a#c','b'),False,'结果不同'),(('##a#',''),True,'空文本退格'),(('a##b','b'),True,'过量退格')],('O(n+m)','O(n+m)','分别模拟两段输入，栈保存各自最终编辑文本。'))

P(71,'simplify-path','简化路径','Simplify Path','stack',[('path','string')],'string','简化 Unix 绝对路径。连续/视为一个分隔，.表示当前目录，..表示返回父目录，根目录不能再向上。其他名称原样保留。',['输入为以/开头的ASCII绝对路径；目录名不含/；...是普通名称'],
L('按路标走目录，普通名字进入下一层，..退回刚进入的那一层。','目录栈表示从根到当前位置的路径；只有完整的.和..有特殊意义。','栈中保存已经规范化后的有效目录层级，没有空片段或特殊跳转标记。','按斜杠切段：忽略空段和单点。|处理父目录：双点且栈非空时弹出，否则留在根。|拼成绝对路径：根斜杠加各层用/连接。','...不是返回父目录，而是普通目录名。|输出根目录要是/，不能是空串。','路径 /a/.../b/.. 简化为何？','/a/...','/a','/.../b','...是目录名，最后的..只撤销b这一层。'),
'''stack:=[]string{}
parts:=strings.Split(path,"/")
for i,part:=range parts {
    if part==".." {if len(stack)>0 {stack=stack[:len(stack)-1]}} else if part!="" && part!="." {stack=append(stack,part)}
    trace("维护从根到当前目录的有效层级",map[string]any{"array":parts,"stack":stack,"pointers":map[string]int{"segment":i},"variables":map[string]any{"segment":part}})
}
return "/"+strings.Join(stack,"/")''',[(('/a//b/./../c/',),'/a/c','混合跳转'),(('/../../',),'/','不能越过根'),(('/a/.../b/..',),'/a/...','三点普通目录'),(('/',),'/','根目录')],('O(n)','O(n)','每个路径字符参与拆分与拼接，目录层级入栈出栈一次。'),'medium')

P(682,'baseball-score','棒球比赛计分','Baseball Game','stack',[('operations','[]string')],'int','维护有效得分记录。整数追加该分数；C撤销最后一项；D追加最后一项的两倍；+追加最后两项之和。返回最终有效记录的总分。',['操作序列有效；C/D前至少一项，+前至少两项；可为空','整数可为负，最终结果及中间值在32位范围'],
L('裁判的记分板可以撤销最近一次记录，也可以参考最近两次记录生成新分数。','栈顶正好是最近仍有效的得分，撤销与依赖最近项都不必扫描历史。','栈只包含当前有效得分，已经撤销的分数不会参与后续D或+。','识别指令：整数压栈，C弹栈。|生成新分：D读栈顶，+读末两项，再追加结果。|汇总有效项：所有操作完成后求栈内总和。','D与+是追加新记录，不是修改原记录。|C撤销的项不应被后续操作引用。','操作5、2、C、D后有效记录是什么？','[5,10]','[10]','[5,2,10]','C删除2，D基于剩下的5追加10，原5仍保留。'),
'''stack:=[]int{}
for i,op:=range operations {
    switch op {
    case "C":stack=stack[:len(stack)-1]
    case "D":stack=append(stack,2*stack[len(stack)-1])
    case "+":stack=append(stack,stack[len(stack)-1]+stack[len(stack)-2])
    default:v,_:=strconv.Atoi(op);stack=append(stack,v)
    }
    trace("更新仍有效的得分记录",map[string]any{"array":operations,"stack":stack,"pointers":map[string]int{"operation":i},"variables":map[string]any{"command":op}})
}
sum:=0;for _,x:=range stack {sum+=x}
return sum''',[((['5','2','C','D','+'],),30,'撤销与加倍'),(([],),0,'空记录'),((['-3','D'],),-9,'负分'),((['7','C'],),0,'全部撤销')],('O(n)','O(n)','每次指令常数更新记录栈，最后线性求和。'))

P(1021,'remove-outer-parentheses','删除最外层的括号','Remove Outermost Parentheses','stack',[('s','string')],'string','有效括号串可以拆成若干最小的非空有效段。删除每段最外面一对括号，连接剩余内容。',['s 只含(和)，整体有效；允许空串'],
L('把每个独立套盒的外包装拆掉，内部小盒都保留。','不必保存每个括号，嵌套深度就是栈大小。进入第一层和离开第一层的括号属于外包装。','depth 表示当前位置未关闭的左括号数量；只保留深度大于外层的括号。','进入一层：左括号在旧depth>0时保留，然后depth加一。|离开一层：右括号先depth减一，新depth>0才保留。|连接内容：深度回0表示一段外包装已经拆完。','左右括号的判断时机不同，否则会多留或误删一侧。|不是删除整个字符串首尾一对，多段都要各删一层。','()() 删除每段最外层后得到什么？','空字符串','()','(())','它由两段独立的()组成，每段删除外层后都为空。'),
'''depth:=0;out:=[]byte{}
for i:=0;i<len(s);i++ {
    if s[i]=='(' {if depth>0 {out=append(out,s[i])};depth++} else {depth--;if depth>0 {out=append(out,s[i])}}
    trace("用深度区分外包装与内部括号",map[string]any{"array":strings.Split(s,""),"auxiliary":strings.Split(string(out),""),"pointers":map[string]int{"current":i},"variables":map[string]any{"depth":depth}})
}
return string(out)''',[(('(()())(())',),'()()()','多个原始段'),(('()()',),'','全是外层'),(('((()))',),'(())','深度三'),(('',),'','空')],('O(n)','O(n) 输出空间','用一个深度计数代替显式栈，结果最多n个字符。'))

P(1544,'make-string-great','整理字符串','Make The String Great','stack',[('s','string')],'string','若两个相邻字符是同一个英文字母但大小写相反，就删除这两个字符。反复执行直到无法再删，返回结果。',['s 只含ASCII英文字母A-Z或a-z，可为空'],
L('同一字母的大写卡和小写卡碰在一起就成对消失，消失后可能让新的相反卡相邻。','已处理前缀只需看栈顶。ASCII里同字母大小写编码相差32，但必须同时满足字母范围合同。','栈中的前缀已经没有可消除对，新输入只可能与栈顶产生一对。','判断相反大小写：栈顶与当前字节差的绝对值为32。|消除或保留：相反则弹栈，否则压栈。|继续连锁：弹出后下一字符与新的栈顶继续比较。','相同大小写的aa不能删除。|差32判定依赖输入仅有ASCII英文字母。','abBA 为什么最后为空？','先消bB，再让aA相邻并消除','所有重复字母无论位置都删除','大写字母一律删除','每次只删除相邻的相反大小写对，栈处理消除后的新相邻关系。'),
'''stack:=[]byte{}
for i:=0;i<len(s);i++ {
    opposite:=false
    if len(stack)>0 {difference:=int(stack[len(stack)-1])-int(s[i]);opposite=difference==32 || difference==-32}
    if opposite {stack=stack[:len(stack)-1]} else {stack=append(stack,s[i])}
    trace("同字母相反大小写在栈顶相互消除",map[string]any{"array":strings.Split(s,""),"stack":strings.Split(string(stack),""),"pointers":map[string]int{"current":i},"variables":map[string]any{"cancelled":opposite}})
}
return string(stack)''',[(('leEeetcode',),'leetcode','局部消除'),(('abBA',),'','连锁消除'),(('aa',),'aa','同大小写保留'),(('',),'','空')],('O(n)','O(n)','每个字符最多入栈、出栈各一次。'))


def enrich_mainline(p):
    if p['number']!=206:
        return
    p['referenceCode'] = '''func reverseLinkedList(head *ListNode) *ListNode {
    trace("初始：每个节点使用固定编号，Next 边表示当前真实连接", reverseListSnapshot(head, nil, head, nil, true))
    var prev *ListNode
    current := head
    for current != nil {
        next := current.Next
        trace("第一步：保存 current.Next 为 next，改边后仍能找到剩余链", reverseListSnapshot(head, prev, current, next, false))
        current.Next = prev
        trace("第二步：将 current.Next 指向 prev，当前节点的边已经反转", reverseListSnapshot(head, prev, current, next, false))
        prev = current
        current = next
        trace("第三步：prev 接管新链头，current 沿保存的 next 前进", reverseListSnapshot(head, prev, current, next, false))
    }
    trace("完成：current 为空，prev 是反转链的新头；所有 Next 边已反向", reverseListSnapshot(head, prev, current, nil, false))
    return prev
}

// 以下辅助函数仅为教学追踪构造快照，不参与链表反转。
var reverseTraceNodes []*ListNode
var reverseTraceIDs map[*ListNode]string

func reverseListSnapshot(head, prev, current, next *ListNode, reset bool) map[string]any {
    if reset {
        reverseTraceNodes = []*ListNode{}
        reverseTraceIDs = map[*ListNode]string{}
        for node := head; node != nil; node = node.Next {
            reverseTraceIDs[node] = fmt.Sprintf("n%d", len(reverseTraceNodes))
            reverseTraceNodes = append(reverseTraceNodes, node)
        }
    }
    nodeID := func(node *ListNode) string {
        if node == nil { return "∅" }
        return reverseTraceIDs[node]
    }
    done := map[*ListNode]bool{}
    for node := prev; node != nil; node = node.Next { done[node] = true }
    nodes := []map[string]any{}
    edges := []map[string]any{}
    original := []int{}
    for _, node := range reverseTraceNodes {
        status := "pending"
        if done[node] { status = "done" }
        if node == current { status = "active" }
        nodes = append(nodes, map[string]any{"id": nodeID(node), "label": fmt.Sprintf("%s · %d", nodeID(node), node.Val), "status": status})
        original = append(original, node.Val)
        if node.Next != nil {
            edges = append(edges, map[string]any{"from": nodeID(node), "to": nodeID(node.Next), "label": "Next", "active": node == current})
        }
    }
    result := []int{}
    for node := prev; node != nil; node = node.Next { result = append(result, node.Val) }
    return map[string]any{"array": original, "nodes": nodes, "edges": edges, "variables": map[string]any{"prev": nodeID(prev), "current": nodeID(current), "next": nodeID(next)}, "result": result}
}'''

def write_problems():
    import subprocess
    expected={'array':16,'two-pointers':10,'prefix-sum':6,'sliding-window':10,'binary-search':10,'linked-list':10,'stack':12}
    assert COUNTS==expected,(COUNTS,expected)
    assert len(PROBLEMS)==74
    assert len({p['number'] for p in PROBLEMS})==74
    for p in PROBLEMS:
        enrich_mainline(p)
        if p['number'] in {1,27,349,350,448,438}: p['judgeMode']='unordered'
        if p['number']==15: p['judgeMode']='unorderedNested'
        bounds=[]
        for param in p['parameters']:
            name,kind=param['name'],param['goType']
            if kind in ('[]int','[]string','*ListNode'):
                bounds.append(f'{name} 的元素/节点数不超过 1000')
            elif kind=='[][]int':
                bounds.append(f'{name} 的总元素数不超过 1000，且最多 100 行')
            elif kind=='string':
                bounds.append(f'{name} 不超过 1000 个 Unicode 码点；字符种类按上面的专属约定')
        if bounds: p['constraints'].append('；'.join(bounds))
        for key in ('referenceCode','starterCode'):
            formatted=subprocess.run(['gofmt'],input='package lesson\n\n'+p[key]+'\n',text=True,capture_output=True,check=True).stdout
            p[key]=formatted.split('\n\n',1)[1].rstrip()
        if p['number']==3: p['complexity']['space']='O(n)'
        path=ROOT/'content'/'problems'/(p['id']+'.json')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'count':len(PROBLEMS),'topics':COUNTS},ensure_ascii=False))


def validate_problems(clean=False):
    """Compile only these author-owned reference functions; never execute learner code."""
    import json,pathlib,subprocess,tempfile,sys
    root=ROOT
    topics={'array','two-pointers','prefix-sum','sliding-window','binary-search','linked-list','stack'}
    ps=[json.loads(f.read_text()) for f in (root/'content/problems').glob('*.json')]
    ps=sorted((p for p in ps if p['topic'] in topics),key=lambda p:p['number'])
    assert len(ps)==74
    source='''package main
    import("encoding/json";"fmt";"sort";"strings";"strconv";"reflect";"os")
    type ListNode struct {Val int;Next *ListNode}
    func listValues(n *ListNode) []int {out:=[]int{};for n!=nil {out=append(out,n.Val);n=n.Next};return out}
    func makeList(v []int) *ListNode {d:=&ListNode{};p:=d;for _,x:=range v {p.Next=&ListNode{Val:x};p=p.Next};return d.Next}
    var frames []json.RawMessage
    func trace(message string,state map[string]any) {b,e:=json.Marshal(map[string]any{"message":message,"state":state});if e!=nil {panic(e)};frames=append(frames,b)}
    func decode(s string) any {var x any;if e:=json.Unmarshal([]byte(s),&x);e!=nil {panic(e)};return x}
    func encoded(v any) string {b,e:=json.Marshal(v);if e!=nil {panic(e)};return string(b)}
    '''
    for p in ps:
        code=p['referenceCode'].split('\nfunc listValues(')[0]
        if clean: code='\n'.join(line for line in code.splitlines() if not line.lstrip().startswith('trace('))
        source+=code+'\n'
    source+='func main(){ failures,total,minimumFrames:=0,0,100000\n'
    for p in ps:
        for i,t in enumerate(p['tests']):
            inp=json.dumps(t['input'],ensure_ascii=False); expected=json.dumps(t['expected'],ensure_ascii=False)
            fields=';'.join('P'+str(k)+' '+('[]int' if q['goType']=='*ListNode' else q['goType'])+' `json:"'+q['name']+'"`' for k,q in enumerate(p['parameters']))
            args=','.join(('makeList(v.P'+str(k)+')' if q['goType']=='*ListNode' else 'v.P'+str(k)) for k,q in enumerate(p['parameters']))
            call=p['functionName']+'('+args+')'
            if p['returnType']=='*ListNode': call='listValues('+call+')'
            label=json.dumps(str(p['number'])+' '+p['id']+' '+t['name'],ensure_ascii=False)
            source+='''{total++;frames=nil;var v struct {'''+fields+'''}
    if e:=json.Unmarshal([]byte('''+json.dumps(inp,ensure_ascii=False)+'''),&v);e!=nil {panic(e)}
    actual:='''+call+'''
    if !reflect.DeepEqual(decode(encoded(actual)),decode('''+json.dumps(expected,ensure_ascii=False)+''')) {failures++;fmt.Println("FAIL",'''+label+''',"actual",encoded(actual),"expected",'''+json.dumps(expected,ensure_ascii=False)+''')}
    '''
            if i==0 and not clean:
                source+='''if len(frames)<minimumFrames {minimumFrames=len(frames)}
    if len(frames)<3 {failures++;fmt.Println("TRACE TOO SHORT",'''+label+''',len(frames))}
    '''
            source+='}\n'
    source+='fmt.Printf("problems=74 tests=%d failures=%d minimum_default_frames=%d\\n",total,failures,minimumFrames);if failures>0 {os.Exit(1)}}\n'
    tmp=pathlib.Path(tempfile.mkdtemp(prefix='algo-foundations-check-'))
    (tmp/'main.go').write_text(source)
    print(('CLEAN' if clean else 'TRACE')+' HARNESS',tmp/'main.go',flush=True)
    p=subprocess.run(['go','run',str(tmp/'main.go')],cwd=root,capture_output=True,text=True,timeout=120)
    print(p.stdout,p.stderr,sep='')
    if p.returncode: raise RuntimeError('参考解法验证未通过')

if __name__=='__main__':
    import sys
    write_problems()
    if '--check' in sys.argv:
        validate_problems(clean=False)
        validate_problems(clean=True)
