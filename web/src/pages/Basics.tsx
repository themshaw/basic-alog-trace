import { useState } from 'react'
import { ArrowRight, Check, ChevronRight, BookOpen } from 'lucide-react'
import { navigate } from '../state'
const chapters = [
  {
    title: '算法，其实是一套清楚的步骤',
    subtitle: '从找一本书开始',
    body: '你在一排按编号摆好的书里找第 12 本。可以从左到右一本一本看；也可以先看中间，判断目标在左边还是右边，再继续缩小范围。两种方法都能找到书，但做的比较次数不同。算法，就是把“如何完成一件事”描述成可以重复执行的步骤。',
    key: '先说清输入和输出，再讨论怎么做。',
    example:
      '输入：[2, 4, 7, 9, 12, 16, 21]，目标 12\n输出：下标 4（从 0 开始数）\n方法一：依次比较 2 → 4 → 7 → 9 → 12\n方法二：比较 9 → 16 → 12',
    question: '如果换一排书，这套步骤还能正确工作吗？这是从“会做例子”走向“理解算法”的第一步。',
  },
  {
    title: '数组：每个位置都有编号',
    subtitle: '理解下标与遍历',
    body: '数组像一排有编号的小抽屉。在 Go 中，常用切片 []int 保存一组整数。第一个元素的下标是 0，最后一个是 len(nums)-1。通过下标可以直接读取某个位置；遍历，就是按顺序逐个处理。空切片没有任何元素，不能直接读取 nums[0]。',
    key: '值是抽屉里的东西，下标是抽屉的编号。不要混为一谈。',
    example:
      'nums := []int{8, 3, 5}\nfmt.Println(nums[0]) // 8\nfor i, value := range nums {\n    fmt.Println(i, value)\n}\n// i 依次是 0、1、2；value 依次是 8、3、5',
    question: 'nums[2] 是 5，数字 2 是位置。访问 nums[3] 会越界。',
  },
  {
    title: '变量与状态：把此刻记下来',
    subtitle: '看懂动画里的小卡片',
    body: '算法运行时需要记住一些信息，比如当前位置 i、已经找到的最大值 best、窗口左边界 left。它们共同组成“当前状态”。每执行一步，状态可能改变。我们的动画展示的正是这些真实状态：先读当前值，判断条件，再更新相关变量。',
    key: '理解一步算法，就是回答：读了什么、判断了什么、改了什么。',
    example:
      'best := nums[0]\nfor i := 1; i < len(nums); i++ {\n    if nums[i] > best {\n        best = nums[i]\n    }\n}\n// 处理完下标 i 后，best 是 nums[0:i+1] 的最大值。',
    question: '如果所有数字都是负数，best 初始化为 0 会出错。初始状态也是算法的一部分。',
  },
  {
    title: '复杂度：输入变大，会多做多少工作',
    subtitle: '不用害怕 O 这个符号',
    body: '复杂度关心输入规模增长时工作量如何增长。访问一次数组是 O(1)；扫一遍 n 个元素是 O(n)；每次把范围减半是 O(log n)；枚举所有数对通常是 O(n²)。这不是实际秒数，而是增长趋势。空间复杂度则关注额外需要多少存储。',
    key: '把 n 从 100 增大到 1000：O(n) 大约增加十倍，O(n²) 大约增加一百倍。',
    example:
      'O(1)     看一个指定抽屉\nO(log n) 每次排除一半抽屉\nO(n)     看完所有抽屉\nO(n²)    对每个抽屉，再检查所有抽屉\n\n两次独立的遍历仍是 O(n)，不是 O(n²)。',
    question:
      '两个嵌套循环不一定是 O(n²)。例如双指针的右边界只向前走，总共走 n 步，要数所有指针的总移动次数。',
  },
  {
    title: '哈希表：用一个线索快速找到记录',
    subtitle: '把重复查找变成一次查询',
    body: 'Go 的 map 把键和对应值联系起来。例如 seen[value] = index，表示某个数字出现过的位置。两数之和中，当前数是 x，就查找 target-x 是否已经出现。这样我们保存过去的信息，避免每次从头再找。通常按平均 O(1) 分析一次查询。',
    key: '先想清楚：用什么作键，需要记住什么作值。',
    example:
      'seen := map[int]int{}\nfor i, x := range nums {\n    if j, exists := seen[target-x]; exists {\n        return []int{j, i}\n    }\n    seen[x] = i\n}',
    question: '为什么先查询再记录？因为同一个下标不能使用两次。顺序体现了题目的限制。',
  },
  {
    title: '指针与链表：沿着关系找到下一个',
    subtitle: '理解 *ListNode 与 nil',
    body: '数组通过下标寻找元素，链表通过每个节点里的 Next 找下一个。Go 的 *ListNode 表示指向节点的指针；nil 表示没有节点。修改指针，是在改变连接关系。反转链表时，必须先保存原来的下一个节点，再改当前节点的 Next，否则就会丢失后半段。',
    key: '先保留后路，再改变连接。每个箭头都有实际含义。',
    example:
      'var prev *ListNode\ncur := head\nfor cur != nil {\n    next := cur.Next\n    cur.Next = prev\n    prev = cur\n    cur = next\n}\nreturn prev',
    question: 'prev 指向已经反转好的部分，cur 指向尚未处理的部分。这个事实在每轮循环前后都成立。',
  },
  {
    title: '栈、队列与递归',
    subtitle: '谁先处理，决定了探索顺序',
    body: '栈是后进先出，像叠盘子；队列是先进先出，像排队。递归是函数调用自己，每次先处理更小的问题，再回到上一层。程序会用调用栈记住暂停的位置。递归必须有停止条件，而且每次调用都要更接近它。',
    key: '递归不是同时做很多事，而是把一层问题暂存，先解决更小的一层。',
    example:
      'func depth(root *TreeNode) int {\n    if root == nil { return 0 }\n    left := depth(root.Left)\n    right := depth(root.Right)\n    return max(left, right) + 1\n}',
    question: '树的深度来自两棵子树中更深的那一棵，再加上当前节点这一层。空树的深度为 0。',
  },
  {
    title: '从树到图：看清关系，再选择路线',
    subtitle: '深度优先与广度优先',
    body: '树描述层级，图描述更一般的连接。深度优先 DFS 先沿一条路走下去，适合探索路径和递归结构；广度优先 BFS 用队列一层一层扩展，在每条边代价相同的图中可以找到最少边数的路径。图可能有环，所以需要记录已经访问的节点。',
    key: 'BFS 入队时就标记访问，可以避免同一个节点被反复加入队列。',
    example:
      '队列初始：[起点]\n取出队头 → 检查相邻节点\n把未访问的相邻节点标记并加入队尾\n重复，直到队列为空\n\n第 0 层：起点\n第 1 层：一步能到的位置\n第 2 层：两步能到的新位置',
    question: '只有所有边代价相同，普通 BFS 的层数才直接对应最短距离。带权图需要另外的算法。',
  },
  {
    title: '动态规划：给重复的小问题留下答案',
    subtitle: '先定义状态，再写转移',
    body: '爬 n 阶楼梯，每次走 1 或 2 阶。最后一步只能来自 n-1 或 n-2 阶，因此到达 n 阶的方法数等于这两处的方法数之和。动态规划把小问题的答案保存下来，每个状态只计算一次。关键并不是套公式，而是定义每个格子究竟代表什么。',
    key: '先说出 dp[i] 的完整含义，再说明它依赖哪些已经知道的答案。',
    example:
      'dp[i]：到达第 i 阶的方法数\ndp[0] = 1 // 不走也是一种方式\ndp[1] = 1\ndp[i] = dp[i-1] + dp[i-2]\n\n第 0、1、2、3、4 阶：1、1、2、3、5',
    question: '循环顺序必须让依赖先算好。二维 DP 里的横轴、纵轴也必须有明确含义。',
  },
  {
    title: '怎样知道自己真的理解了',
    subtitle: '从看懂走向独立解决',
    body: '先用一句话讲清问题，再用小例子预测下一步。观察动画验证预测，解释每次决定为什么正确。合上题解，用 Go 写出来；遇到失败用例时，比较期望和实际，找到最早偏离的状态。最后回头总结什么条件允许使用这个方法。',
    key: '能说明“为什么不会漏掉正确答案”，比记住代码更有价值。',
    example:
      '一轮学习：\n① 读懂题意，画一个最小例子\n② 观察并预测，理解始终成立的事实\n③ 独立实现，检查边界\n④ 用自己的话写笔记\n⑤ 隔几天再做，检验是否真的记住',
    question: '从简单题开始完全正常。你可以随时重放、改输入、查看提示；每一步理解都算进步。',
  },
]
export default function Basics() {
  const [index, setIndex] = useState(0)
  const c = chapters[index]
  return (
    <div className="page basics-page">
      <div className="page-intro">
        <div className="eyebrow">START WITH CURIOSITY</div>
        <h1>从零开始</h1>
        <p>10 节短课，从数组下标到动态规划，配合 Go 示例理解每个概念。</p>
      </div>
      <div className="basics-layout">
        <nav aria-label="入门章节">
          {chapters.map((c, i) => (
            <button className={i === index ? 'active' : ''} key={i} onClick={() => setIndex(i)}>
              <span>{String(i + 1).padStart(2, '0')}</span>
              {c.title.split('：')[0]}
              <ChevronRight size={14} />
            </button>
          ))}
        </nav>
        <article className="basics-article">
          <div className="eyebrow">
            <BookOpen size={14} />
            第一站 · {index + 1} / {chapters.length}
          </div>
          <h2>{c.title}</h2>
          <span className="basics-subtitle">{c.subtitle}</span>
          <p>{c.body}</p>
          <div className="basics-key">
            <Check size={19} />
            {c.key}
          </div>
          <pre>{c.example}</pre>
          <div className="basics-thought">
            <strong>再想一小步</strong>
            <p>{c.question}</p>
          </div>
          <div className="basics-next">
            {index < chapters.length - 1 ? (
              <button className="button primary" onClick={() => setIndex(index + 1)}>
                我明白了，继续
                <ArrowRight size={16} />
              </button>
            ) : (
              <button className="button primary" onClick={() => navigate('/lesson/binary-search')}>
                开始第一节交互课
                <ArrowRight size={16} />
              </button>
            )}
          </div>
        </article>
      </div>
    </div>
  )
}
