export type TopicId =
  | 'array'
  | 'two-pointers'
  | 'prefix-sum'
  | 'sliding-window'
  | 'binary-search'
  | 'linked-list'
  | 'stack'
  | 'heap'
  | 'tree'
  | 'graph'
  | 'backtracking'
  | 'dp'
  | 'greedy'
  | 'bit'
  | 'math'
  | 'trie'
  | 'design'
export type Mastery = 'new' | 'learning' | 'understood' | 'mastered'
export interface ProblemSummary {
  id: string
  number: number
  title: string
  englishTitle: string
  topic: TopicId
  difficulty: 'easy' | 'medium' | 'hard'
  order: number
  minutes: number
  visualization:
    'array' | 'matrix' | 'linked-list' | 'tree' | 'graph' | 'stack' | 'dp' | 'backtracking'
}
export interface Problem extends ProblemSummary {
  description: string
  constraints: string[]
  story: string
  intuition: string
  invariant: string
  walkthrough: { title: string; text: string }[]
  hints: string[]
  pitfalls: string[]
  complexity: { time: string; space: string; explanation: string }
  functionName: string
  parameters: { name: string; goType: string }[]
  returnType: string
  starterCode: string
  referenceCode: string
  defaultInput: Record<string, unknown>
  tests: TestCase[]
  sampleTests?: TestCase[]
  quiz: { question: string; options: string[]; answer: number; explanation: string }
}
export interface TestCase {
  input: Record<string, unknown>
  expected: unknown
  name: string
}
export interface TraceState {
  array?: (number | string)[]
  auxiliary?: (number | string)[]
  pointers?: Record<string, number>
  active?: number[]
  done?: number[]
  discarded?: number[]
  matrix?: (number | string)[][]
  cell?: [number, number]
  visited?: [number, number][]
  nodes?: { id: string; label: string; x?: number; y?: number; status?: string }[]
  edges?: { from: string; to: string; label?: string; active?: boolean }[]
  queue?: (number | string)[]
  stack?: (number | string)[]
  variables?: Record<string, unknown>
  result?: unknown
  path?: (number | string)[]
}
export interface TraceFrame {
  index: number
  line: number
  message: string
  state: TraceState
}
export interface TraceResult {
  frames: TraceFrame[]
  result: unknown
  code: string
  truncated: boolean
}
export interface Progress {
  problemId: string
  read: boolean
  bookmarked: boolean
  note: string
  draft: string
  draftSaved?: boolean
  mastery: Mastery
  solvedAt?: string
  lastViewedAt?: string
  nextReviewAt?: string
  reviewCount: number
  updatedAt: string
}
export interface SubmissionSummary {
  id: number
  problemId: string
  status: string
  createdAt: string
  passed?: number
  total?: number
}
export interface JudgeResult {
  status: string
  passed: number
  total: number
  durationMs: number
  compileOutput?: string
  error?: string
  submissionId?: number
  cases: {
    name: string
    input: Record<string, unknown>
    expected: unknown
    actual?: unknown
    status: string
    error?: string
  }[]
}
