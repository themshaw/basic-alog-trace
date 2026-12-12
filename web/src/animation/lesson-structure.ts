import type { Problem, TraceState } from '../types'
import type { SceneContext } from './scene-decorations'

// Bounds refer to the current input in these loops. The left/right values in
// binary search on an answer, circular windows and DP have other meanings.
const sliding = new Set([
  'longest-substring-with-at-least-k-repeating-characters',
  'fruit-into-baskets',
  'longest-continuous-subarray-with-absolute-diff-less-than-or-equal-to-limit',
  'minimum-operations-to-reduce-x-to-zero',
  'maximum-erasure-value',
  'frequency-of-the-most-frequent-element',
  'minimum-difference-between-highest-and-lowest-of-k-scores',
  'maximize-the-confusion-of-an-exam',
  'count-subarrays-with-score-less-than-k',
  'longest-nice-subarray',
  'take-k-of-each-character-from-left-and-right',
  'count-the-number-of-good-subarrays',
])
const fixed = new Set([
  'minimum-recolors-to-get-k-consecutive-black-blocks',
  'maximum-sum-of-distinct-subarrays-with-length-k',
  'sliding-subarray-beauty',
  'k-radius-subarray-averages',
])
export function windowBounds(state: TraceState, context: SceneContext) {
  const { problemId: id, input } = context
  const v = state.variables,
    n = state.array?.length
  if (!v || !n || !id || state.pointers || state.result !== undefined) return
  let left: unknown, right: unknown
  if (sliding.has(id)) {
    left = v.l ?? v.left
    right = v.r ?? v.i
  } else if (fixed.has(id)) {
    const count = v.size ?? input?.k
    if (typeof count !== 'number' || count < 1 || typeof v.i !== 'number') return
    right = v.i
    left = Math.max(0, v.i - count + 1)
  } else if (id === 'repeated-dna-sequences' && typeof v.i === 'number') {
    left = v.i
    right = v.i + 9
  } else if (id === 'number-of-subarrays-with-bounded-maximum' && typeof v.bad === 'number') {
    left = v.bad + 1
    right = v.i
  }
  if (
    typeof left !== 'number' ||
    typeof right !== 'number' ||
    !Number.isInteger(left) ||
    !Number.isInteger(right) ||
    left < 0 ||
    right < 0 ||
    left > right + 1 ||
    right >= n
  )
    return
  return { left, right }
}

// Rebuild only the displayed chain. Keep raw variables intact in the step
// guide, and never infer the identity of a node just from a duplicate value.
export function listSnapshot(state: TraceState, context: SceneContext) {
  if (context.topic !== 'linked-list' || state.nodes || !state.array) return
  const v = state.variables
  const partial = v?.['encodeList(dummy.Next)'] ?? v?.['encodeList(head)']
  const values = Array.isArray(partial) ? partial : state.array
  if (!values.length) return
  const step = context.step ?? 0
  let focus: unknown[] = []
  if (v) {
    switch (context.problemId) {
      case 'maximum-twin-sum-of-a-linked-list':
        focus = [v.i, v.j]
        break
      case 'convert-binary-number-in-a-linked-list-to-integer':
      case 'linked-list-components':
      case 'next-greater-node-in-linked-list':
        focus = [step - 1]
        break
      case 'merge-nodes-in-between-zeros':
      case 'delete-the-middle-node-of-a-linked-list':
        focus = [step]
        break
      case 'add-two-numbers-ii':
        focus = [0]
        break
      case 'swapping-nodes-in-a-linked-list':
        focus = [step, Number(context.input?.k) - 1]
        break
      default: {
        const value = v['p.Val'] ?? v['head.Val']
        if (value !== undefined && values.indexOf(value) === values.lastIndexOf(value))
          focus = [values.indexOf(value)]
      }
    }
  }
  const nodes = values.map((x, i) => ({
    id: 'n' + i,
    label: String(x),
    status: focus.includes(i) ? 'active' : undefined,
  }))
  const edges = nodes
    .slice(1)
    .map((n, i) => ({ from: nodes[i].id, to: n.id, active: focus.includes(i + 1) }))
  return { ...state, nodes, edges, active: undefined }
}

export function structureAtStep(
  state: TraceState,
  kind: Problem['visualization'],
  context: SceneContext,
) {
  if (context.topic === 'linked-list' && kind === 'array') {
    const linked = listSnapshot(state, context)
    if (linked) return { kind: 'linked-list' as const, state: linked }
  }
  if (context.topic === 'sliding-window') {
    const bounds = windowBounds(state, context)
    if (bounds) return { kind, state: { ...state, pointers: bounds } }
  }
  if (kind === 'tree' && state.array && !state.active && state.variables) {
    const values = state.array
    const active = ['p.Val', 't.Val', 'node.Val', 'x.Val', 'y.Val']
      .map((k) => state.variables![k])
      .filter((x): x is number => typeof x === 'number')
      .map((x) => (values.indexOf(x) === values.lastIndexOf(x) ? values.indexOf(x) : -1))
      .filter((i) => i >= 0)
    if (active.length) return { kind, state: { ...state, active } }
  }
  return { kind, state }
}
