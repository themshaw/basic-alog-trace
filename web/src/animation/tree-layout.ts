import type { TraceState } from '../types'
import { palette } from './scene-colors'
import type { SceneModel } from './scene-model'

type TreeNode = {
  id: string
  label: string
  depth: number
  left?: TreeNode
  right?: TreeNode
  rank: number
}

// Decode the same compact level order representation as the Go driver. A missing
// child consumes one input slot, never a pair of slots at the following level.
export function treeLayout(
  values: NonNullable<TraceState['array']>,
  width: number,
  height: number,
) {
  const nodes: TreeNode[] = []
  const take = (index: number, depth: number) => {
    const value = values[index]
    if (value == null || value === '∅') return
    const node: TreeNode = { id: String(index), label: String(value), rank: 0, depth }
    nodes.push(node)
    return node
  }
  const root = take(0, 0)
  let cursor = 1
  for (const parent of nodes) {
    parent.left = take(cursor++, parent.depth + 1)
    parent.right = take(cursor++, parent.depth + 1)
  }
  let rank = 0
  const postorder: TreeNode[] = []
  const visit = (node?: TreeNode) => {
    if (!node) return
    visit(node.left)
    node.rank = rank++
    visit(node.right)
    postorder.push(node)
  }
  visit(root)
  const depth = Math.max(0, ...nodes.map((n) => n.depth))
  const step = Math.min(105, (width - 88) / Math.max(1, nodes.length - 1))
  const row = Math.min(84, (height - 116) / Math.max(1, depth))
  return {
    width: Math.max(width, 88 + (nodes.length - 1) * 32),
    height: Math.max(285, depth * 68 + 116),
    nodes: nodes.map((n) => ({
      id: n.id,
      label: n.label,
      status: '',
      x: width / 2 + (n.rank - (nodes.length - 1) / 2) * step,
      y: height / 2 - 12 + (n.depth - depth / 2) * row,
    })),
    edges: nodes.flatMap((n) =>
      [n.left, n.right].flatMap((child) =>
        child ? [{ from: n.id, to: child.id, label: '', active: false }] : [],
      ),
    ),
    postorder,
  }
}

// Lesson 104 records a frame after each pair of recursive calls. Postorder
// identifies the exact node even when several nodes share the same value.
export function showDepth(
  model: SceneModel,
  state: TraceState,
  step: number,
  width: number,
  height: number,
) {
  const { postorder } = treeLayout(state.array ?? [], width, height)
  const result = state.result
  const current = postorder[step - 1]
  const { leftDepth, rightDepth, depth } = state.variables || {}
  const hasDepth =
    current &&
    typeof leftDepth === 'number' &&
    typeof rightDepth === 'number' &&
    typeof depth === 'number'
  const completed = new Set(
    postorder
      .slice(0, result !== undefined ? postorder.length : hasDepth ? step - 1 : 0)
      .map((n) => n.id),
  )
  for (const cell of model.cells) {
    if (hasDepth && cell.id === 'node:' + current.id)
      Object.assign(cell, { fill: palette.amber, stroke: palette.amberLine, ink: palette.ink })
    else if (completed.has(cell.id.slice(5)) && cell.id.startsWith('node:'))
      Object.assign(cell, { fill: palette.done, stroke: palette.doneLine, ink: '#ffffff' })
  }
  if (!postorder.length) model.labels = model.labels.filter((l) => l.id !== 'empty-center')
  model.labels.push({
    id: 'depth-rule',
    x: width / 2,
    y: postorder.length ? height - 26 : height / 2,
    text:
      result !== undefined
        ? '整棵树的深度 = ' + result
        : hasDepth
          ? `max(左 ${leftDepth}, 右 ${rightDepth}) + 1 = ${depth}`
          : postorder.length
            ? '先到叶子，再把高度一层层传回根节点'
            : '空树的深度是 0',
    color: palette.accent,
    size: width < 480 ? 14 : 17,
  })
}

// Construction lessons trace a traversal (or sorted input) until the Go code
// returns the actual level-order tree. Drawing those arrays as a tree early
// would teach links that have never existed.
export function treeSource(state: TraceState, id?: string, step = 0) {
  if (
    ![
      'construct-tree-preorder-inorder',
      'construct-tree-inorder-postorder',
      'convert-sorted-array-bst',
      'convert-sorted-list-bst',
      'maximum-binary-tree',
    ].includes(id ?? '')
  )
    return
  if (Array.isArray(state.result))
    return { kind: 'tree' as const, state: { ...state, array: state.result } }
  if (id === 'maximum-binary-tree' && state.variables?.incoming !== undefined) return
  if (id === 'convert-sorted-list-bst' && step > 0 && state.variables?.root !== undefined)
    return {
      kind: 'array' as const,
      state: { ...state, active: [step - 1], pointers: { cursor: step - 1 } },
    }
  return { kind: 'array' as const, state }
}

export function showTraversal(
  model: SceneModel,
  state: TraceState,
  id: string | undefined,
  width: number,
  height: number,
) {
  if (
    ![
      'binary-tree-preorder-traversal',
      'binary-tree-inorder-traversal',
      'binary-tree-postorder-traversal',
    ].includes(id ?? '') ||
    !Array.isArray(state.result)
  )
    return
  const { postorder } = treeLayout(state.array ?? [], width, height)
  if (!postorder.length) return
  const order: TreeNode[] = []
  function walk(node?: TreeNode) {
    if (!node) return
    if (id === 'binary-tree-preorder-traversal') order.push(node)
    walk(node.left)
    if (id === 'binary-tree-inorder-traversal') order.push(node)
    walk(node.right)
    if (id === 'binary-tree-postorder-traversal') order.push(node)
  }
  walk(postorder.at(-1))
  const cells = new Map(model.cells.map((c) => [c.id, c]))
  const output = state.result
  order.slice(0, output.length).forEach((node, i) => {
    const c = cells.get('node:' + node.id)
    if (!c) return
    if (i === output.length - 1 && state.variables?.order)
      Object.assign(c, { fill: palette.amber, stroke: palette.amberLine, ink: palette.ink })
    else Object.assign(c, { fill: palette.done, stroke: palette.doneLine, ink: '#ffffff' })
  })
  const count = width < 480 ? 5 : 10
  model.labels.push({
    id: 'tree-output',
    x: width / 2,
    y: height - 26,
    text: `访问顺序    ${output.length > count ? '…  ' : ''}${output.slice(-count).join(' → ')}`,
    color: palette.accent,
    size: width < 480 ? 14 : 17,
  })
}
