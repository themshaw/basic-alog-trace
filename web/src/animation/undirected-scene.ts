import type { TraceState } from '../types'
import type { SceneContext } from './scene-decorations'
import type { SceneModel } from './scene-model'
import { palette } from './scene-colors'

// Only these zero-based, unweighted problems have the trace semantics below.
// Never infer direction, the vertex count or a traversal from a generic matrix.
const lessons = new Map([
  ['minimum-height-trees', 310],
  ['sum-of-distances-in-tree', 834],
  ['shortest-path-visiting-all-nodes', 847],
  ['maximal-network-rank', 1615],
  ['find-if-path-exists-in-graph', 1971],
  ['count-unreachable-pairs-of-nodes-in-an-undirected-graph', 2316],
  ['minimum-fuel-cost-to-report-to-the-capital', 2477],
  ['count-the-number-of-complete-components', 2685],
])

export function smallUndirectedGraph({ problemId, input }: SceneContext) {
  const lesson = lessons.get(problemId ?? '')
  if (!lesson || !input) return
  const rows =
    lesson === 847 ? input.graph : lesson === 1615 || lesson === 2477 ? input.roads : input.edges
  if (!Array.isArray(rows)) return
  const n = lesson === 847 ? rows.length : lesson === 2477 ? rows.length + 1 : input.n
  if (typeof n !== 'number' || !Number.isInteger(n) || n < 1 || n > 8 || rows.length > n + 2) return
  const vertex = (x: unknown): x is number =>
    typeof x === 'number' && Number.isInteger(x) && x >= 0 && x < n
  if (lesson === 1971 && (!vertex(input.source) || !vertex(input.destination))) return
  const adj: number[][] = Array.from({ length: n }, () => [])
  const edges: [number, number][] = []
  for (const [i, row] of rows.entries()) {
    if (!Array.isArray(row)) return
    if (lesson === 847) {
      if (row.length >= n) return
      for (const j of row) {
        if (!vertex(j) || j === i || adj[i].includes(j)) return
        adj[i].push(j)
        if (i < j) edges.push([i, j])
      }
    } else {
      const [u, v] = row
      if (row.length !== 2 || !vertex(u) || !vertex(v) || u === v || adj[u].includes(v)) return
      adj[u].push(v)
      adj[v].push(u)
      edges.push([u, v])
    }
  }
  if (edges.length > n + 2 || adj.some((row, i) => row.some((j) => !adj[j].includes(i)))) return

  // Consecutive arcs keep components together and prevent crossings in trees.
  const components: number[][] = []
  const parent = new Map<number, number>()
  function visit(u: number, p: number, group: number[]) {
    parent.set(u, p)
    group.push(u)
    for (const v of adj[u]) if (!parent.has(v)) visit(v, u, group)
  }
  for (let u = 0; u < n; u++) {
    if (parent.has(u)) continue
    const group: number[] = []
    components.push(group)
    visit(u, -1, group)
  }
  if ([310, 834, 2477].includes(lesson) && (edges.length !== n - 1 || components.length !== 1))
    return
  if (lesson === 847 && components.length !== 1) return
  return { lesson, n, adj, edges, components, parent, vertex, input }
}

type Graph = NonNullable<ReturnType<typeof smallUndirectedGraph>>

function focus(graph: Graph, { variables: vars = {}, result }: TraceState) {
  const { lesson, n, adj, edges, components, parent, vertex, input } = graph
  const { u, v, q, mask } = vars
  let title = '无向图 · 每条线都能双向通行'
  let detail = n + ' 个节点 · ' + edges.length + ' 条边'
  let active: number[] = [],
    done: number[] = [],
    faded: number[] = []
  let move: [number, number] | undefined
  if (lesson === 1971) title = '从 ' + input.source + ' 出发，寻找节点 ' + input.destination
  if (result !== undefined) {
    title = lesson === 1971 ? '起点与终点' + (result ? '相连' : '不连通') : '计算完成'
    detail = '结果  ' + JSON.stringify(result)
    if (lesson === 310 && Array.isArray(result)) {
      done = result.filter(vertex)
      title = '留下的节点就是树的中心'
    }
  } else if (lesson === 310 && Array.isArray(q) && typeof vars.n === 'number') {
    active = q.filter(vertex)
    let left = adj.map((_, i) => i)
    while (left.length > vars.n && left.length > 2) {
      const next = left.filter((i) => adj[i].filter((j) => left.includes(j)).length > 1)
      if (next.length === left.length) break
      left = next
    }
    faded = adj.map((_, i) => i).filter((i) => !left.includes(i))
    title = '同时移除最外层的叶子'
    detail = '剩余 ' + vars.n + ' 个节点 · 橙色为新一层叶子'
  } else if (lesson === 834 && vertex(v) && vertex(u) && adj[v].includes(u)) {
    active = [u]
    move = [v, u]
    title = '把根从 ' + v + ' 移到 ' + u
    detail = '子树内 ' + vars['size[u]'] + ' 个点各近一步 · 新距离和 ' + vars['ans[u]']
  } else if ((lesson === 834 && vertex(v)) || (lesson === 2477 && vertex(u))) {
    const root = lesson === 834 ? v : u
    if (vertex(root)) {
      active = [root]
      const p = parent.get(root)
      if (vertex(p)) move = [root, p]
      // The DFS insertion order visits each parent before its children.
      for (const [i, ancestor] of parent)
        if (ancestor === root || done.includes(ancestor)) done.push(i)
      title = '汇总以 ' + root + ' 为根的子树'
      detail =
        lesson === 834
          ? '深度 ' + vars.d + ' · 子树大小 ' + vars['size[v]']
          : '共 ' + vars.n + ' 人 · 已用 ' + vars.ans + ' 升油'
    }
  } else if (lesson === 847 && vertex(v) && typeof mask === 'number') {
    // Consecutive BFS entries may describe entirely different walks.
    active = [v]
    done = adj.map((_, i) => i).filter((i) => mask & (1 << i))
    title = '第 ' + vars.step + ' 步 · 当前在节点 ' + v
    detail =
      '本条路径已访问 ' +
      done.length +
      ' / ' +
      n +
      ' 个点 · 掩码 ' +
      mask.toString(2).padStart(n, '0')
  } else if (lesson === 1615 && vertex(u) && vertex(v)) {
    active = [u, v]
    title = '统计连接城市 ' + u + ' 或 ' + v + ' 的道路'
    detail = '网络秩 ' + vars.rank + ' · 当前最大值 ' + vars.best
  } else if (lesson === 1971 && vertex(u)) {
    active = [u]
    detail = '从队列取出节点 ' + u + (u === input.destination ? ' · 到达终点' : '')
  } else if ((lesson === 2316 || lesson === 2685) && vertex(u)) {
    const index = components.findIndex((group) => group.includes(u))
    done = components.slice(0, index).flat()
    active = components[index]
    title = '第 ' + (index + 1) + ' 个连通块 · ' + active.length + ' 个节点'
    detail =
      lesson === 2316
        ? '新增 ' + active.length + ' × ' + vars.remain + ' 对 · 累计 ' + vars.ans + ' 对'
        : '度数和 ' +
          vars.s +
          ' / ' +
          active.length * (active.length - 1) +
          ' · 完全连通块 ' +
          vars.ans +
          ' 个'
  }
  return { title, detail, active, done, faded, move }
}

export function undirectedScene(
  graph: Graph,
  state: TraceState,
  width: number,
  height: number,
): SceneModel {
  const { n, adj, edges, components, lesson } = graph
  const { title, detail, active, done, faded, move } = focus(graph, state)
  const hub = n > 3 && edges.length === n - 1 ? adj.findIndex((row) => row.length === n - 1) : -1
  const ring = components.flat().filter((i) => i !== hub)
  const radius = Math.min(23, width / 12, height / 14)
  const cells = adj.map((_, i) => {
    const angle =
      (ring.indexOf(i) / ring.length) * 2 * Math.PI - (ring.length === 2 ? 0 : Math.PI / 2)
    const center = n === 1 || i === hub
    const current = active.includes(i),
      complete = !current && done.includes(i)
    return {
      id: 'node:' + i,
      label: String(i),
      round: true,
      x: width / 2 + (center ? 0 : Math.cos(angle) * Math.min(155, width / 2 - 35)),
      y: height / 2 + (center ? 0 : Math.sin(angle) * Math.min(125, height / 2 - 60)),
      width: 2 * radius,
      height: 2 * radius,
      fill: current ? palette.amber : complete ? palette.done : palette.base,
      stroke: current ? palette.amberLine : complete ? palette.doneLine : palette.line,
      ink: complete ? '#ffffff' : palette.ink,
      alpha: faded.includes(i) ? 0.38 : 1,
    }
  })
  const links = edges.map(([i, j]) => {
    const flow = !!move && move.includes(i) && move.includes(j)
    const highlighted =
      lesson === 1615
        ? active.includes(i) || active.includes(j)
        : active.includes(i) && active.includes(j)
    const [a, b] = flow && move[0] === j ? [cells[j], cells[i]] : [cells[i], cells[j]]
    const dx = b.x - a.x,
      dy = b.y - a.y
    const inset = (radius + 3) / Math.hypot(dx, dy)
    return {
      x1: a.x + dx * inset,
      y1: a.y + dy * inset,
      x2: b.x - dx * inset,
      y2: b.y - dy * inset,
      color:
        flow || highlighted
          ? palette.flow
          : faded.includes(i) || faded.includes(j)
            ? palette.excludedLine
            : palette.edge,
      arrow: false,
      flow,
    }
  })
  return {
    cells,
    links,
    labels: [
      { id: 'graph-title', x: width / 2, y: 21, text: title, size: 16, color: palette.ink },
      {
        id: 'graph-detail',
        x: width / 2,
        y: height - 21,
        text: detail,
        size: 13,
        color: palette.accent,
      },
    ],
  }
}
