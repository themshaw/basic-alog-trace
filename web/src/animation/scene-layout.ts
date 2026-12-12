import { structureAtStep } from './lesson-structure'
import type { Problem, TraceState } from '../types'
import type { SceneContext } from './scene-decorations'
import { treeLayout } from './tree-layout'
import { trieLayout } from './trie-scene'
import { smallUndirectedGraph } from './undirected-scene'
export function arrayLayout(state: TraceState, width: number) {
  const usable = Math.max(200, width - 60),
    gap = width < 480 ? 8 : 12
  const perRow = Math.max(1, Math.min(state.array?.length || 1, Math.floor((usable + gap) / 50)))
  const rows = Math.ceil((state.array?.length || 0) / perRow)
  const size = Math.min(78, (usable - (perRow - 1) * gap) / perRow)
  const counts = new Map<number, number>()
  Object.values(state.pointers || {}).forEach((i) => counts.set(i, (counts.get(i) || 0) + 1))
  const pointers = Math.max(1, ...counts.values())
  const rowHeight = size + 99 + (pointers - 1) * 19
  return { usable, gap, perRow, rows, size, rowHeight }
}
export function listLayout(count: number, width: number) {
  const usable = Math.max(200, width - 80)
  const perRow = Math.max(1, Math.min(count, Math.floor(usable / 105)))
  return {
    perRow,
    rows: Math.ceil(count / perRow),
    nodeWidth: Math.min(88, usable / perRow - 24),
    step: usable / perRow,
    usable,
  }
}
export function minimumCanvasHeight(
  state: TraceState,
  kind: Problem['visualization'],
  width: number,
  context: SceneContext = {},
) {
  if (smallUndirectedGraph(context)) return 320
  const adapted = structureAtStep(state, kind, context)
  kind = adapted.kind
  state = adapted.state
  if (context.topic === 'trie' && state.nodes?.length) return trieLayout(state, width).height
  const trackHeight =
    [state.stack, state.queue, state.path].filter((t) => t !== undefined).length * 72
  if (kind === 'tree' && state.array?.length && !state.nodes?.length)
    return treeLayout(state.array, width, 0).height + trackHeight
  if (state.matrix?.length) return Math.max(285, state.matrix.length * 31 + 104) + trackHeight
  if (kind === 'linked-list' && state.nodes?.length)
    return Math.max(330, listLayout(state.nodes.length, width).rows * 130 + 120)
  if (state.array?.length && !state.matrix?.length && !state.nodes?.length && kind !== 'tree') {
    const layout = arrayLayout(state, width)
    return Math.max(
      310,
      layout.rows * layout.rowHeight + 111 + (state.auxiliary?.length ? 76 : 0) + trackHeight,
    )
  }
  return 0
}

export function minimumCanvasWidth(
  state: TraceState,
  width: number,
  context: SceneContext = {},
  kind?: Problem['visualization'],
) {
  if (smallUndirectedGraph(context)) return Math.max(260, width)
  if (kind === 'tree' && state.array?.length && !state.nodes?.length)
    return treeLayout(state.array, width, 0).width
  if (state.matrix?.length)
    return Math.max(width, 66 + Math.max(...state.matrix.map((r) => r.length)) * 31)
  if (context.problemId === 'max-water' && state.array?.length)
    return Math.max(width, 96 + state.array.length * 23)
  if (context.problemId === 'lru-cache' && state.queue !== undefined) {
    // Every entry retains a readable 49px card plus 8px spacing, even for large capacities.
    return Math.max(width, 60 + state.queue.length * 57)
  }
  if (context.topic === 'trie' && state.nodes?.length) return trieLayout(state, width).width
  const sequence = Math.max(
    state.auxiliary?.length || 0,
    state.queue?.length || 0,
    state.path?.length || 0,
    state.stack?.length || 0,
  )
  // Avoid negative cell widths in long queues while keeping the ordinary chart compact.
  return sequence > 0 && kind ? Math.max(width, 70 + sequence * 29) : width
}
