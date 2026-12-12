import type { ProblemSummary, TopicId } from '../types'
import { extensionCase, extraAlternatives } from './extension-cases'
import extensionIndex from './extension-index.json'
import type { Challenge } from './principles'
import { sequenceCases } from './sequence-cases'
import { strategyCases } from './strategy-cases'
import { structureCases } from './structure-cases'

export const casebook: Record<TopicId, Challenge[]> = {
  ...sequenceCases,
  ...structureCases,
  ...strategyCases,
}

for (const topic of Object.keys(extensionIndex) as TopicId[]) {
  casebook[topic].push(extensionCase(topic, extensionIndex[topic]))
}

type Lesson = Pick<ProblemSummary, 'topic' | 'number'>

// Use a second destination when learners are already on the suggested lesson.
const alternatives: Partial<Record<number, [number, string]>> = {
  ...extraAlternatives,
  19: [203, '允许连续删除多个节点，观察临时头节点如何处理开头的一整段。'],
  34: [35, '把目标换成一个不存在的值，试试第一次不小于它的位置会在哪里。'],
  35: [875, '把候选下标换成每小时能吃的数量，寻找第一个可行速度。'],
  62: [72, '把坐标换成两个前缀的长度，推导编辑距离表的两条边。'],
  76: [3, '从最短覆盖改成最长无重复，看看哪种情况下要移动左端。'],
  92: [25, '让局部反转重复发生，再检查最后不足一组的尾巴应该接在哪里。'],
  94: [98, '把中序遍历读到的值依次比较，练习判断整棵树是否有序。'],
  102: [297, '试着把树写成可以再次还原的序列，记下空孩子的位置。'],
  111: [104, '改求最长路线，再想想为什么这时可以给空分支返回 0。'],
  146: [380, '删除一个值时，检查数组中移动过的元素和位置表是否一起更新。'],
  155: [460, '换成先淘汰使用次数最少的键，再观察一次读取会改变哪些记录。'],
  198: [53, '把可跳过的房屋改成必须连续的片段，观察转移条件怎样改变。'],
  200: [743, '把图上的每条边标上时间，找出从起点出发到各处的最短用时。'],
  206: [160, '试着用节点的身份区分相交的链表和碰巧值相同的链表。'],
  208: [212, '从单词表换到网格，把字符分支与下一步可走的位置结合起来。'],
  211: [648, '沿着字符逐个向下走，在遇到第一个完整词根时就停下。'],
  303: [930, '试着统计含零数组里有多少个不同片段可以得到同一个和。'],
  322: [746, '把每一步改成需要付费，看看状态如何从走法总数换成最少花费。'],
  435: [56, '改成合并相交的闭区间，比较相同端点在两道题里各算什么。'],
  560: [724, '固定中间一个位置，试着用累计值同时算出它左右两侧的和。'],
  703: [215, '只在全部数据给齐时查询一次，试着用容量有限的小顶堆保留入选者。'],
  704: [33, '去掉整体有序的条件，练习辨认哪半边仍然有序。'],
  841: [210, '为每门课记录还缺几门前置课，试着把具体学习顺序也排出来。'],
  1046: [347, '换成按出现次数入选，试着把最容易被淘汰的候选放在堆顶。'],
  1091: [695, '回到只能沿上下左右走的网格，把每片陆地的面积也数出来。'],
}

export function casesFor(lesson: Lesson) {
  const cases = casebook[lesson.topic]
  const index = cases.findIndex((item) => item.lessons.includes(lesson.number))
  return index > 0 ? [...cases.slice(index), ...cases.slice(0, index)] : cases
}

export function nextLesson(item: Challenge, current: Lesson, problems: ProblemSummary[]) {
  const destination =
    item.transfer[0] === current.number ? alternatives[current.number] : item.transfer
  if (!destination) return
  const [number, reason] = destination
  const problem = problems.find((candidate) => candidate.number === number)
  if (problem && problem.number !== current.number) return { problem, reason }
}
