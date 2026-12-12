import type { TopicId } from '../types'

const insights: Record<TopicId, string> = {
  array: '下一次查找，需要记住值、位置，还是出现次数？',
  'two-pointers': '挪动一个指针之前，先指出哪些候选可以放心跳过。',
  'prefix-sum': '画出元素之间的空隙，试着用两个边界的累计值还原中间一段。',
  'sliding-window': '右端加入一个，左端移走一个，哪些统计量需要更新？',
  'binary-search': '比较一次以后，哪一边不可能有答案？中点本身呢？',
  'linked-list': '改动一条连接后，手上还留着通往剩余节点的路吗？',
  stack: '新元素到来时，哪个还没解决的问题应该先得到答案？',
  heap: '只需要眼下最优的几个，还是需要知道所有元素的次序？',
  tree: '先替一棵小树说清楚，它会从父节点收到什么，又交回什么。',
  graph: '画出一步能走到的地方，再想想何时算作已经到过。',
  backtracking: '试完一个选择后，哪些痕迹必须擦掉才能试下一条路？',
  dp: '给每个格子写一句完整的定义，再找出它依赖的更小问题。',
  greedy: '如果把另一种选择换成眼前这一步，会损失什么？',
  bit: '只看二进制的一列，算清这一位的变化以及是否需要进位。',
  math: '手算几个最小的例子，试试零、负数和临界值会不会打破规律。',
  trie: '沿字符走一遍，分清哪里仅是前缀，哪里可以停成一个词。',
  design: '把操作写成一串，检查每次更新后哪些记录必须一起变化。',
}

export function topicInsight(topic: TopicId): string {
  return insights[topic]
}

export type Challenge = {
  lessons: number[]
  title: string
  principle: string
  question: string
  choices: [string, string]
  answer: 0 | 1
  explanation: string
  transfer: [number, string]
  diagram?: 'sublist' | 'first-match'
}

// Group by the idea being tested, not just the name of a data structure.
export function challenge(
  lessons: number[],
  title: string,
  principle: string,
  question: string,
  choices: [string, string],
  answer: 0 | 1,
  explanation: string,
  transfer: [number, string],
  diagram?: Challenge['diagram'],
): Challenge {
  return { lessons, title, principle, question, choices, answer, explanation, transfer, diagram }
}
