import { structureAtStep } from './lesson-structure'
import type { TraceState, TraceFrame, Problem } from '../types'
import { decorateScene } from './scene-decorations'
import type { SceneContext } from './scene-decorations'
import { arrayLayout, listLayout } from './scene-layout'
import { trieScene } from './trie-scene'
import { smallUndirectedGraph, undirectedScene } from './undirected-scene'
import { edgeLabels } from './edge-labels'
import { palette } from './scene-colors'
import { treeLayout, showDepth, showTraversal, treeSource } from './tree-layout'
export interface Cell {
  id: string
  x: number
  y: number
  width: number
  height: number
  label: string
  index?: string
  fill: number
  stroke: number
  ink: string
  round?: boolean
  alpha?: number
  excluded?: boolean
  linked?: boolean
}
export interface SceneModel {
  shapes?: {
    id: string
    x: number
    y: number
    width: number
    height: number
    fill: number
    stroke?: number
    alpha?: number
  }[]
  cells: Cell[]
  links: {
    x1: number
    y1: number
    x2: number
    y2: number
    color: number
    arrow?: boolean
    flow?: boolean
    label?: string
  }[]
  labels: { id: string; x: number; y: number; text: string; color: string; size: number }[]
}
export function sceneModel(
  state: TraceState,
  kind: Problem['visualization'],
  width: number,
  height: number,
  context: SceneContext = {},
): SceneModel {
  const graph = smallUndirectedGraph(context)
  if (graph) return undirectedScene(graph, state, width, height)
  const adapted = structureAtStep(state, kind, context)
  kind = adapted.kind
  state = adapted.state
  const source = kind === 'tree' ? treeSource(state, context.problemId, context.step) : undefined
  if (source) {
    kind = source.kind
    state = source.state
  }
  const model =
    context.topic === 'trie' && state.nodes?.length
      ? trieScene(state, width)
      : decorateScene(
          composedSceneModel(state, kind, width, height),
          state,
          kind,
          width,
          height,
          context,
        )
  if (context.problemId === 'maximum-depth-of-binary-tree')
    showDepth(model, state, context.step ?? 0, width, height)
  if (kind === 'tree') showTraversal(model, state, context.problemId, width, height)
  model.labels.push(...edgeLabels(model.links, width, height))
  return model
}
function composedSceneModel(
  state: TraceState,
  kind: Problem['visualization'],
  width: number,
  height: number,
): SceneModel {
  const tracks = (['path', 'stack', 'queue'] as const).filter((k) => state[k] !== undefined)
  const hasPrimary = !!(state.array?.length || state.matrix?.length || state.nodes?.length)
  if (!hasPrimary || !tracks.length) return baseSceneModel(state, kind, width, height)
  const reserve = tracks.length * 72,
    mainHeight = Math.max(125, height - reserve)
  const model = baseSceneModel(
    { ...state, path: undefined, stack: undefined, queue: undefined },
    kind,
    width,
    mainHeight,
  )
  tracks.forEach((key, row) => {
    const items = state[key] || [],
      size = Math.min(33, (width - 70) / Math.max(1, items.length) - 7),
      y = mainHeight + row * 72 + 39
    const name = { path: '当前选择路径', stack: '栈 · 右侧为栈顶', queue: '队列 · 从左侧取出' }[key]
    model.labels.push({
      id: 'track-title:' + key,
      x: width / 2,
      y: y - 30,
      text: name,
      color: palette.muted,
      size: 11,
    })
    if (!items.length)
      model.labels.push({
        id: 'track-empty:' + key,
        x: width / 2,
        y,
        text: key === 'path' ? '空路径 · 尚未选择 / 已撤销全部选择' : '空',
        color: palette.muted,
        size: 12,
      })
    items.forEach((v, i) =>
      model.cells.push({
        id: `track:${key}:${i}`,
        x: (width - items.length * (size + 7)) / 2 + i * (size + 7) + size / 2,
        y,
        width: size,
        height: size,
        label: String(v),
        fill: i === items.length - 1 ? palette.amber : palette.base,
        stroke: i === items.length - 1 ? palette.amberLine : palette.line,
        ink: palette.muted,
      }),
    )
  })
  return model
}
function baseSceneModel(
  state: TraceState,
  kind: Problem['visualization'],
  width: number,
  height: number,
): SceneModel {
  const model: SceneModel = { cells: [], links: [], labels: [] }
  const usable = Math.max(240, width - 60)
  const label = (
    id: string,
    x: number,
    y: number,
    text: string,
    color: string = palette.muted,
    size = 12,
  ) => model.labels.push({ id, x, y, text, color, size })
  const cell = (
    id: string,
    x: number,
    y: number,
    w: number,
    h: number,
    value: unknown,
    active = false,
    done = false,
    index?: string,
    round = false,
  ) => {
    model.cells.push({
      id,
      x,
      y,
      width: w,
      height: h,
      label: String(value ?? '∅'),
      index,
      round,
      fill: active ? palette.amber : done ? palette.done : palette.base,
      stroke: active ? palette.amberLine : done ? palette.doneLine : palette.line,
      ink: !active && done ? '#ffffff' : palette.ink,
    })
  }
  const array = state.array || []
  if (state.matrix && state.matrix.length) {
    const rows = state.matrix.length,
      cols = Math.max(1, ...state.matrix.map((r) => r.length))
    const size = Math.max(15, Math.min(47, usable / cols, (height - 100) / rows))
    const x0 = (width - cols * size) / 2,
      y0 = Math.max(38, (height - rows * size) / 2 - 8)
    for (let r = 0; r < rows; r++) {
      label('row' + r, x0 - 15, y0 + r * size + size / 2, String(r), palette.muted, 12)
      for (let c = 0; c < state.matrix[r].length; c++) {
        const active = state.cell?.[0] === r && state.cell?.[1] === c
        const visited = state.visited?.some((v) => v[0] === r && v[1] === c)
        cell(
          `matrix:${r}:${c}`,
          x0 + c * size + size / 2,
          y0 + r * size + size / 2,
          size - 5,
          size - 5,
          state.matrix[r][c],
          active,
          visited,
        )
        if (r === 0)
          label('col' + c, x0 + c * size + size / 2, y0 - 15, String(c), palette.muted, 12)
      }
    }
    label(
      'matrix-label',
      width / 2,
      height - 25,
      kind === 'dp' ? '每一格，都保存着一个已经解决的小问题' : '观察当前格子与已经访问的位置',
    )
  } else if ((state.nodes && state.nodes.length) || (kind === 'tree' && array.length)) {
    const tree = !state.nodes?.length ? treeLayout(array, width, height) : undefined
    const nodes = tree?.nodes ?? state.nodes ?? []
    const positions = new Map<string, { x: number; y: number }>()
    const radius = Math.min(
      25,
      tree ? 25 : (usable / Math.max(6, nodes.length)) * 1.2,
      kind === 'graph' ? Math.max(4, (height - 16) / 2) : 25,
    )
    const list = listLayout(nodes.length, width)
    nodes.forEach((n, i) => {
      const angle = (i / nodes.length) * Math.PI * 2 - Math.PI / 2
      const isList = kind === 'linked-list'
      const row = Math.floor(i / list.perRow),
        col = row % 2 ? list.perRow - 1 - (i % list.perRow) : i % list.perRow
      const x =
          n.x ??
          (isList
            ? (width - list.usable) / 2 + list.step * (col + 0.5)
            : width / 2 + Math.cos(angle) * Math.min(usable * 0.33, 135)),
        naturalY =
          n.y ??
          (isList ? 92 + row * 130 : height * 0.45 + Math.sin(angle) * Math.min(height * 0.3, 120)),
        y =
          kind === 'graph'
            ? Math.max(radius + 8, Math.min(height - radius - 8, naturalY))
            : naturalY
      positions.set(n.id, { x, y })
      const stateIndex = Number(n.id)
      cell(
        'node:' + n.id,
        x,
        y,
        isList ? list.nodeWidth : radius * 2,
        isList ? 44 : radius * 2,
        isList ? n.label.replace(/^n\d+ · /, '') : n.label,
        n.status === 'active' || state.active?.includes(stateIndex),
        n.status === 'done' || state.done?.includes(stateIndex),
        isList ? n.id : undefined,
        !isList,
      )
      if (isList) {
        const names = Object.entries(state.variables || {})
          .filter(([, v]) => v === n.id)
          .map(([k]) => k)
        names.forEach((name, j) =>
          label('pointer:' + name, x, y + 42 + j * 18, name, palette.accent, 13),
        )
      }
    })
    const edges = state.edges ?? tree?.edges ?? []
    edges.forEach((e) => {
      const a = positions.get(e.from),
        b = positions.get(e.to)
      if (a && b) {
        const d = Math.hypot(b.x - a.x, b.y - a.y) || 1
        const isList = kind === 'linked-list'
        const color = e.active ? palette.flow : palette.edge
        if (e.from === e.to) {
          const side = a.x >= width / 2 ? -1 : 1,
            halfWidth = isList ? list.nodeWidth / 2 : radius,
            halfHeight = isList ? 22 : radius,
            lane = a.x + side * (halfWidth + 22),
            vertical = a.y - halfHeight - 26 >= 18 ? -1 : 1,
            top = a.y + vertical * (halfHeight + 26)
          if (!isList && top > height - 12) {
            // Very short graph view: a side loop keeps its full direction visible without clipping.
            const upper = a.y - halfHeight * 0.5,
              lower = a.y + halfHeight * 0.5,
              end = a.x + side * (halfWidth + 4)
            model.links.push(
              { x1: end, y1: upper, x2: lane, y2: upper, color },
              { x1: lane, y1: upper, x2: lane, y2: lower, color, flow: !!e.active, label: e.label },
              { x1: lane, y1: lower, x2: end, y2: lower, color, arrow: true },
            )
            return
          }
          model.links.push(
            { x1: a.x + side * (halfWidth + 4), y1: a.y, x2: lane, y2: a.y, color },
            { x1: lane, y1: a.y, x2: lane, y2: top, color, flow: !!e.active },
            { x1: lane, y1: top, x2: a.x, y2: top, color, label: e.label },
            {
              x1: a.x,
              y1: top,
              x2: a.x,
              y2: a.y + vertical * (halfHeight + 4),
              color,
              arrow: true,
            },
          )
          return
        }
        // A long return link must not pass through nodes that it skips.
        if (isList && a.y === b.y && Math.abs(a.x - b.x) > list.step * 1.1) {
          const top = a.y - 48
          model.links.push(
            { x1: a.x, y1: a.y - 26, x2: a.x, y2: top, color },
            { x1: a.x, y1: top, x2: b.x, y2: top, color, label: e.label, flow: !!e.active },
            { x1: b.x, y1: top, x2: b.x, y2: b.y - 26, color, arrow: true },
          )
          return
        }
        if (isList && a.y !== b.y && Math.abs(a.x - b.x) < 1) {
          const side = a.x >= width / 2 ? 1 : -1,
            inset = list.nodeWidth / 2 + 4,
            lane = a.x + side * (list.nodeWidth / 2 + 22)
          const color = e.active ? palette.flow : palette.edge
          model.links.push(
            { x1: a.x + side * inset, y1: a.y, x2: lane, y2: a.y, color },
            { x1: lane, y1: a.y, x2: lane, y2: b.y, color, flow: !!e.active, label: e.label },
            { x1: lane, y1: b.y, x2: b.x + side * inset, y2: b.y, color, arrow: true },
          )
          return
        }
        const edgeInset = isList
          ? Math.min(
              list.nodeWidth / 2 / Math.max(0.001, Math.abs(b.x - a.x) / d),
              22 / Math.max(0.001, Math.abs(b.y - a.y) / d),
            ) + 4
          : radius + 3
        model.links.push({
          x1: a.x + ((b.x - a.x) * edgeInset) / d,
          y1: a.y + ((b.y - a.y) * edgeInset) / d,
          x2: b.x - ((b.x - a.x) * edgeInset) / d,
          y2: b.y - ((b.y - a.y) * edgeInset) / d,
          color: e.active ? palette.flow : palette.edge,
          label: e.label,
          flow: !!e.active,
          arrow: kind !== 'tree',
        })
      }
    })
  } else if (array.length) {
    const { gap, perRow, rows, size, rowHeight } = arrayLayout(state, width)
    const available = height - (state.auxiliary?.length ? 76 : 0)
    const y0 = Math.max(75 + size / 2, (available - (rows - 1) * rowHeight) / 2 - 17)
    array.forEach((value, i) => {
      const row = Math.floor(i / perRow),
        col = i % perRow
      const count = Math.min(perRow, array.length - row * perRow)
      const x = (width - (count * size + (count - 1) * gap)) / 2 + col * (size + gap) + size / 2
      const y = y0 + row * rowHeight
      cell(
        'arr:' + i,
        x,
        y,
        size,
        size,
        value,
        state.active?.includes(i),
        state.done?.includes(i),
        String(i),
      )
      if (
        !state.active?.includes(i) &&
        !state.done?.includes(i) &&
        Object.values(state.pointers || {}).includes(i)
      ) {
        const c = model.cells[model.cells.length - 1]
        c.fill = palette.pointer
        c.stroke = palette.pointerLine
        c.ink = '#ffffff'
      }
      if (state.discarded?.includes(i))
        Object.assign(model.cells[model.cells.length - 1], {
          fill: palette.excluded,
          stroke: palette.excludedLine,
          ink: palette.muted,
          excluded: true,
        })
      if (kind === 'linked-list' && col < count - 1)
        model.links.push({
          x1: x + size / 2 + 3,
          y1: y,
          x2: x + size / 2 + gap - 3,
          y2: y,
          color: palette.edge,
          arrow: true,
        })
      const ps = Object.entries(state.pointers || {}).filter(([, v]) => v === i)
      if (ps.length === 2 && state.pointers?.left === i && state.pointers.right === i) {
        label('pointer:both', x, y + size / 2 + 28, '▴\n左右同位', palette.accent, 12)
        return
      }
      ps.forEach(([key], pi) => {
        label(
          'pointer:' + key,
          x,
          y + size / 2 + 28 + pi * 19,
          (pi === 0 ? '▴\n' : '') + key,
          palette.accent,
          13,
        )
      })
    })
    if (state.auxiliary?.length) {
      const small = Math.min(32, usable / state.auxiliary.length - 5),
        y = height - 76
      state.auxiliary.forEach((v, i) =>
        cell(
          'aux:' + i,
          (width - state.auxiliary!.length * (small + 5)) / 2 + i * (small + 5) + small / 2,
          y,
          small,
          small,
          v,
        ),
      )
      label('aux-label', width / 2, y - 30, '辅助状态')
    }
  } else if (state.path?.length || state.stack?.length || state.queue?.length) {
    const items = state.path?.length
      ? state.path
      : state.stack?.length
        ? state.stack
        : state.queue || []
    const size = Math.min(49, usable / Math.max(1, items!.length) - 8)
    items!.forEach((v, i) =>
      cell(
        'sequence:' + i,
        (width - items!.length * (size + 8)) / 2 + i * (size + 8) + size / 2,
        height * 0.43,
        size,
        size,
        v,
        i === items!.length - 1,
      ),
    )
    label(
      'seq-name',
      width / 2,
      height * 0.43 - size - 10,
      state.path ? '当前选择路径' : state.stack ? '当前栈' : '当前队列',
    )
  } else {
    const vars = Object.entries(state.variables || {}).slice(0, 6)
    if (vars.length) {
      vars.forEach(([k, v], i) => {
        const cols = Math.min(3, vars.length),
          w = Math.min(140, usable / cols - 18)
        const x = (width - cols * (w + 18)) / 2 + (i % cols) * (w + 18) + w / 2,
          y = height * 0.35 + Math.floor(i / cols) * 95
        cell('var:' + k, x, y, w, 60, display(v), true)
        label('var-label:' + k, x, y - 43, k)
      })
    } else {
      label(
        'empty-center',
        width / 2,
        height * 0.44,
        state.result !== undefined ? '计算完成' : '从输入出发，观察第一步',
        palette.muted,
        17,
      )
    }
  }
  if (state.queue?.length && array.length) {
    label(
      'queue',
      width / 2,
      height - 23,
      '队列  ' + state.queue.map(String).join('   →   '),
      palette.muted,
      12,
    )
  } else if (state.stack?.length && array.length) {
    label(
      'stack',
      width / 2,
      height - 23,
      '栈  [ ' + state.stack.map(String).join(' , ') + ' ]',
      palette.muted,
      12,
    )
  }
  return model
}
export function display(value: unknown): string {
  if (typeof value === 'string') return value
  if (value === undefined) return '—'
  try {
    return JSON.stringify(value)
  } catch {
    return String(value)
  }
}
/** A terminal result can reuse structural geometry, without stale pointer highlights. */
export function visualFrame(
  frames: TraceFrame[],
  index: number,
  problemId?: string,
): TraceFrame | undefined {
  const frame = frames[index]
  if (!frame) return undefined
  // Recursive solve(root) emits a local subtree at each return. Keep its
  // global position on screen while the inspector shows the raw snapshot.
  if (problemId === 'maximum-depth-of-binary-tree' && frames[0]?.state.array) {
    return { ...frame, state: { ...frame.state, array: frames[0].state.array } }
  }
  const keys = ['array', 'matrix', 'nodes', 'edges', 'auxiliary', 'stack', 'queue', 'path'] as const
  if (keys.some((k) => k in frame.state)) return frame
  for (let i = index - 1; i >= 0; i--) {
    const state = frames[i].state
    if (keys.some((k) => k in state)) {
      const structure = Object.fromEntries(keys.filter((k) => k in state).map((k) => [k, state[k]]))
      return { ...frame, state: { ...structure, ...frame.state } }
    }
  }
  return frame
}
