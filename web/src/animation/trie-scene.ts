import { palette } from './scene-colors'
import type { TraceState } from '../types'
import type { SceneModel } from './scene-model'

/** Positions follow actual parent/child edges; node IDs do not encode assumed depths. */
export function trieLayout(state: TraceState, viewportWidth: number) {
  const nodes = state.nodes || []
  const byId = new Map(nodes.map((n) => [n.id, n]))
  const children = new Map<string, string[]>()
  const incoming = new Set<string>()
  for (const edge of state.edges || []) {
    if (!byId.has(edge.from) || !byId.has(edge.to) || edge.from === edge.to) continue
    const siblings = children.get(edge.from) || []
    if (!siblings.includes(edge.to)) siblings.push(edge.to)
    children.set(edge.from, siblings)
    incoming.add(edge.to)
  }
  children.forEach((list) => list.sort())
  const roots = nodes.filter((n) => !incoming.has(n.id)).map((n) => n.id)
  if (!roots.length && nodes.length) roots.push(nodes[0].id)
  const ordered: { id: string; depth: number; leaf: number }[] = []
  const visited = new Set<string>()
  let leaves = 0
  const visit = (id: string, depth: number): number => {
    visited.add(id)
    const item = { id, depth, leaf: 0 }
    ordered.push(item)
    const centers: number[] = []
    for (const child of children.get(id) || [])
      if (!visited.has(child)) centers.push(visit(child, depth + 1))
    item.leaf = centers.length ? (centers[0] + centers[centers.length - 1]) / 2 : leaves++
    return item.leaf
  }
  roots.forEach((id) => {
    if (!visited.has(id)) visit(id, 0)
  })
  // Defensive: disconnected malformed input stays visible rather than disappearing.
  nodes.forEach((n) => {
    if (!visited.has(n.id)) visit(n.id, 0)
  })
  const width = Math.max(viewportWidth, 100 + Math.max(1, leaves) * 64)
  const step = (width - 100) / Math.max(1, leaves)
  const positions = new Map(
    ordered.map((n) => [
      n.id,
      { x: 70 + (n.leaf + 0.5) * step, y: 78 + n.depth * 88, depth: n.depth },
    ]),
  )
  const depth = Math.max(0, ...ordered.map((n) => n.depth))
  return { width, height: Math.max(330, depth * 88 + 150), positions, depth, leaves }
}

export function trieScene(state: TraceState, width: number): SceneModel {
  const layout = trieLayout(state, width)
  const model: SceneModel = { cells: [], links: [], labels: [] }
  const word = state.variables?.word
  model.labels.push({
    id: 'trie-title',
    x: layout.width / 2,
    y: 25,
    text: word === undefined ? '每向下一层，多匹配一个字符' : `当前单词 / 前缀：${String(word)}`,
    color: palette.ink,
    size: 16,
  })
  for (let level = 0; level <= layout.depth; level++)
    model.labels.push({
      id: `trie-depth:${level}`,
      x: 28,
      y: 78 + level * 88,
      text: level === 0 ? '根' : `第${level}层`,
      color: palette.muted,
      size: 11,
    })
  for (const node of state.nodes || []) {
    const point = layout.positions.get(node.id)!
    const active = node.status === 'active',
      complete = node.label.includes('✓') || node.status === 'done'
    model.cells.push({
      id: `node:${node.id}`,
      x: point.x,
      y: point.y,
      width: 44,
      height: 44,
      label: node.label,
      round: true,
      fill: active ? palette.amber : complete ? palette.done : palette.base,
      stroke: active ? palette.amberLine : complete ? palette.doneLine : palette.line,
      ink: !active && complete ? '#ffffff' : palette.ink,
    })
  }
  for (const edge of state.edges || []) {
    const a = layout.positions.get(edge.from),
      b = layout.positions.get(edge.to)
    if (!a || !b) continue
    const distance = Math.hypot(b.x - a.x, b.y - a.y)
    if (!distance) continue
    const dx = (b.x - a.x) / distance,
      dy = (b.y - a.y) / distance
    model.links.push({
      x1: a.x + dx * 26,
      y1: a.y + dy * 26,
      x2: b.x - dx * 26,
      y2: b.y - dy * 26,
      color: edge.active ? palette.flow : palette.edge,
      arrow: true,
      flow: !!edge.active,
      label: edge.label,
    })
  }
  model.labels.push({
    id: 'trie-key',
    x: layout.width / 2,
    y: layout.height - 24,
    text:
      width < 480
        ? '✓ 标记完整单词结束 · 共享前缀共用路径'
        : '✓ 表示完整单词在这里结束；共享前缀共用一段路径',
    color: palette.accent,
    size: 12,
  })
  return model
}
