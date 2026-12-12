import type { TraceFrame } from '../types'

type Phase = 'ready' | 'save' | 'turn' | 'move' | 'finish'
type Destination = string | null

const nil = (id: unknown): Destination =>
  typeof id === 'string' && id !== '∅' && id !== 'nil' ? id : null

// The last node of either chain has no outgoing edge. Do not infer a link
// from a node's array position, or merge nodes that happen to have equal values.
export function reverseModel(frame: TraceFrame, previous?: TraceFrame) {
  const { variables, nodes = [], edges = [] } = frame.state
  const prev = nil(variables?.prev),
    current = nil(variables?.current),
    next = nil(variables?.next)
  const destinations = new Map(edges.map(({ from, to }) => [from, to]))
  const to = (id: string) => destinations.get(id) ?? null
  const before = previous?.state.variables
  const advanced = before && nil(before.current) !== current && nil(before.current) === prev
  let phase: Phase
  if (!frame.index) phase = 'ready'
  else if (advanced || frame.message.startsWith('第三步')) phase = 'move'
  else if (!current) phase = 'finish'
  // On a singleton, assigning nil to an already-nil Next is indistinguishable
  // from the preceding snapshot. The trace event disambiguates this one case.
  else if (to(current) === prev && (prev || next || frame.message.startsWith('第二步')))
    phase = 'turn'
  else phase = 'save'

  const entries = nodes.map(({ id, label, status }, i) => ({
    id,
    value: String(frame.state.array?.[i] ?? label.replace(/^.*?·\s*/, '')),
    to: to(id),
    reversed: status === 'done' || (phase === 'turn' && id === current),
  }))
  const reversed = entries.filter((n) => n.reversed).length
  const pointerNext = phase !== 'ready' && phase !== 'finish'
  const summary = describePhase(phase, entries.length, current, prev, next)

  return { entries, phase, reversed, prev, current, next, pointerNext, summary }
}

function describePhase(
  phase: Phase,
  length: number,
  current: Destination,
  prev: Destination,
  next: Destination,
) {
  if (!length) return '空链表没有节点，直接返回 nil。'
  switch (phase) {
    case 'ready':
      return '点一下节点，看看它的 Next 通向哪里。'
    case 'save':
      return next ? '先记住 ' + next + '，断开连接也能找到它。' : '已经到链尾，保存的 next 是 nil。'
    case 'turn':
      if (length === 1) return '只有一个节点，改向前后 Next 都是 nil。'
      return current + '.Next 已指向 ' + (prev ?? 'nil') + '，节点没有换位置。'
    case 'move':
      if (current) return '新链头是 ' + prev + '，从 ' + current + ' 继续。'
      return 'current 已经走到 nil，没有待反转的节点了。'
    case 'finish':
      return '从 ' + prev + ' 顺着箭头走，就能读出反转后的链表。'
  }
}

export function reverseGeometry(viewport: number, values: string[]) {
  const count = Math.max(values.length, 1)
  const longest = values.reduce((w, v) => Math.max(w, v.length), 1)
  // Keep pointers and labels readable at phone widths. Long rows can pan.
  const compact = viewport < 510
  const minimum = Math.max(compact ? 32 : 52, 12 + longest * (compact ? 8 : 10))
  const outer = compact ? 29 : 42
  const pitch = Math.min(
    Math.max(minimum + 62, 128),
    Math.max((viewport - 2 * outer) / (count + 1), minimum + (compact ? 16 : 32)),
  )
  const width = Math.max(viewport, Math.ceil((count + 1) * pitch + outer * 2))
  const box = Math.max(minimum, Math.min(74, Math.round(pitch * 0.59)))
  const x = (slot: number) => (width - (count - 1) * pitch) / 2 + slot * pitch
  return { width, box, x, compact }
}
