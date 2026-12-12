import type { TopicId } from './types'
export const topics: {
  id: TopicId
  name: string
  en: string
  description: string
  color: string
}[] = [
  {
    id: 'array',
    name: '数组与哈希',
    en: 'ARRAYS & HASHING',
    description: '给数据一个位置，也给查找一条捷径。',
    color: '#4382b4',
  },
  {
    id: 'two-pointers',
    name: '双指针',
    en: 'TWO POINTERS',
    description: '两个位置，一起缩小问题。',
    color: '#389280',
  },
  {
    id: 'prefix-sum',
    name: '前缀和',
    en: 'PREFIX SUM',
    description: '把重复的计算，提前存起来。',
    color: '#b08448',
  },
  {
    id: 'sliding-window',
    name: '滑动窗口',
    en: 'SLIDING WINDOW',
    description: '维护一小段，就能理解整个序列。',
    color: '#528ab0',
  },
  {
    id: 'binary-search',
    name: '二分查找',
    en: 'BINARY SEARCH',
    description: '每一次判断，都让答案更近一半。',
    color: '#248775',
  },
  {
    id: 'linked-list',
    name: '链表',
    en: 'LINKED LIST',
    description: '沿着连接，理解数据如何流动。',
    color: '#9475a9',
  },
  {
    id: 'stack',
    name: '栈与单调栈',
    en: 'STACKS',
    description: '记住尚未解决的问题，按顺序回答。',
    color: '#b48155',
  },
  {
    id: 'heap',
    name: '排序与堆',
    en: 'SORTING & HEAPS',
    description: '建立秩序，让最重要的先出现。',
    color: '#507fa4',
  },
  {
    id: 'tree',
    name: '二叉树',
    en: 'BINARY TREES',
    description: '从一个节点，走进层层分支。',
    color: '#438c60',
  },
  {
    id: 'graph',
    name: '图与搜索',
    en: 'GRAPHS',
    description: '在连接的世界里，探索一条路径。',
    color: '#418f9b',
  },
  {
    id: 'backtracking',
    name: '回溯',
    en: 'BACKTRACKING',
    description: '试一条路，退一步，再做一个选择。',
    color: '#a97995',
  },
  {
    id: 'dp',
    name: '动态规划',
    en: 'DYNAMIC PROGRAMMING',
    description: '让已经解决的小问题，帮助下一步。',
    color: '#ae8146',
  },
  {
    id: 'greedy',
    name: '贪心与区间',
    en: 'GREEDY & INTERVALS',
    description: '理解什么情况下，眼前的选择值得信任。',
    color: '#7a8d54',
  },
  {
    id: 'bit',
    name: '位运算',
    en: 'BIT MANIPULATION',
    description: '把数字拆成二进制，观察每一位如何改变。',
    color: '#627bb7',
  },
  {
    id: 'math',
    name: '数学与数论',
    en: 'MATH & NUMBER THEORY',
    description: '从数的规律，推导计算的方法。',
    color: '#b88648',
  },
  {
    id: 'trie',
    name: '字典树',
    en: 'TRIES',
    description: '让共同前缀共用路径，沿字符查找单词。',
    color: '#438c60',
  },
  {
    id: 'design',
    name: '数据结构设计',
    en: 'DATA STRUCTURE DESIGN',
    description: '把操作、约束和复杂度组合成可用的结构。',
    color: '#9169a9',
  },
]
export const topicById = Object.fromEntries(topics.map((t) => [t.id, t])) as Record<
  TopicId,
  (typeof topics)[number]
>
export const difficultyNames = { easy: '入门', medium: '进阶', hard: '挑战' }
export const masteryNames = {
  new: '还没开始',
  learning: '正在理解',
  understood: '已经理解',
  mastered: '能够独立解决',
}
export function friendlyDate(value?: string) {
  if (!value) return '尚未安排'
  const d = new Date(value)
  return Number.isNaN(+d)
    ? '尚未安排'
    : d.toLocaleDateString('zh-CN', { month: 'long', day: 'numeric' })
}
