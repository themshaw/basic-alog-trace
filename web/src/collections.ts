import extensionIndex from './learning/extension-index.json'
import { topicById } from './topics'
import type { ProblemSummary, Progress } from './types'

// 编辑精选顺序：从基础模式走到组合问题，不代表公司实时面试频率。
export const interviewNumbers = [
  704, 1, 217, 242, 49, 128, 238, 53, 121, 169, 189, 41, 73, 48, 54, 125, 15, 11, 42, 283, 3, 76,
  424, 438, 239, 33, 34, 74, 240, 153, 4, 287, 875, 206, 21, 2, 19, 141, 142, 143, 23, 25, 148, 138,
  20, 155, 739, 84, 394, 104, 226, 101, 102, 98, 230, 235, 236, 105, 124, 543, 199, 114, 297, 215,
  347, 295, 78, 46, 39, 40, 17, 22, 79, 131, 51, 70, 198, 213, 322, 300, 416, 139, 62, 1143, 72, 5,
  152, 494, 91, 200, 133, 207, 210, 994, 417, 127, 684, 743, 55, 56, 45, 621, 763, 146, 208, 211,
  380, 57, 399, 337, 312, 97, 64, 122, 134, 135, 435, 452, 930, 201,
] as const
export const starterNumbers = [
  704, 1, 217, 242, 349, 283, 26, 88, 125, 344, 1480, 724, 35, 69, 206, 21, 876, 20, 104, 101, 226,
  70, 746, 121, 198, 455, 136, 191, 231, 202,
] as const
export const extendedNumbers = Object.values(extensionIndex)
  .flat()
  .sort((a, b) => a - b)
export const routes = [
  {
    id: 'starter',
    name: '零基础起步',
    description: '先用30道循序渐进的题，建立基本直觉。',
    numbers: starterNumbers,
  },
  {
    id: 'interview',
    name: '面试核心',
    description: '120道编辑精选题，覆盖常见面试模式与经典难点。',
    numbers: interviewNumbers,
  },
] as const
export const collections = [
  ...routes,
  {
    id: 'extended',
    name: '新收录',
    description: '按题号浏览新增的 670 道题，或选一个专题集中练习。',
    numbers: extendedNumbers,
  },
] as const

export type CollectionId = '' | (typeof collections)[number]['id']
const ranks = new Map(
  collections.map((c) => [c.id, new Map<number, number>(c.numbers.map((n, i) => [n, i] as const))]),
)

export function collectionId(value: string | null): CollectionId {
  return collections.find((c) => c.id === value)?.id ?? ''
}
export function inCollection(problem: ProblemSummary, id: CollectionId) {
  return !id || ranks.get(id)!.has(problem.number)
}
export function collectionRank(problem: ProblemSummary, id: CollectionId) {
  return id ? (ranks.get(id)!.get(problem.number) ?? Infinity) : 0
}

export function matchesLesson(p: ProblemSummary, query: string, topicName: string) {
  const term = query.trim().toLowerCase()
  if (!term) return true
  const number = /^(?:#|lc\s*|leetcode\s*)?(\d+)$/.exec(term)
  return number
    ? p.number === Number(number[1])
    : [p.title, p.englishTitle, p.id, topicName].some((part) => part.toLowerCase().includes(term))
}

// The lesson footer follows exactly the same selection as the library.
// A submission or bookmark toggle can remove the current lesson from a live
// filter. Keep its position long enough to locate its successor.
export function selectLessons(
  problems: ProblemSummary[],
  progress: Record<string, Progress>,
  params: URLSearchParams,
  currentId?: string,
) {
  const collection = collectionId(params.get('collection'))
  const query = params.get('q') ?? '',
    topic = params.get('topic'),
    difficulty = params.get('difficulty'),
    status = params.get('status')
  const pool = problems.filter((p) => inCollection(p, collection))
  const filtered = pool.filter(
    (p) =>
      p.id === currentId ||
      ((!topic || p.topic === topic) &&
        (!difficulty || p.difficulty === difficulty) &&
        matchesLesson(p, query, topicById[p.topic].name) &&
        (!status ||
          (status === 'solved'
            ? progress[p.id]?.solvedAt
            : status === 'bookmarked'
              ? progress[p.id]?.bookmarked
              : !progress[p.id]?.solvedAt))),
  )
  if (collection)
    filtered.sort((a, b) => collectionRank(a, collection) - collectionRank(b, collection))
  return { pool, filtered }
}
