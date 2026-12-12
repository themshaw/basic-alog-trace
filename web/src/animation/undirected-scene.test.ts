import { describe, expect, it } from 'vitest'
import type { TraceState } from '../types'
import { sceneModel } from './scene-model'
import { minimumCanvasHeight, minimumCanvasWidth } from './scene-layout'
import { palette } from './scene-colors'

const visits = 'shortest-path-visiting-all-nodes'
const countPairs = 'count-unreachable-pairs-of-nodes-in-an-undirected-graph'
const tree = 'sum-of-distances-in-tree'

function draw(
  problemId: string,
  input: Record<string, unknown>,
  state: TraceState = {},
  viewport = 354,
) {
  const context = { problemId, input }
  const width = minimumCanvasWidth(state, viewport, context, 'matrix')
  const height = minimumCanvasHeight(state, 'matrix', width, context)
  const scene = sceneModel(state, 'matrix', width, height, context)
  const ids = (fill: number) =>
    scene.cells.filter((c) => c.fill === fill).map((c) => Number(c.label))
  return { ...scene, width, height, active: ids(palette.amber), done: ids(palette.done) }
}

describe('small undirected graph lessons', () => {
  it('changes flow direction when re-rooting, even when the input edge order is reversed', () => {
    const input = {
      n: 4,
      edges: [
        [1, 0],
        [1, 2],
        [1, 3],
      ],
    }
    const upward = draw(tree, input, {
      matrix: input.edges,
      variables: { v: 1, d: 1, 'size[v]': 3, 'ans[0]': 5 },
    })
    const down = draw(tree, input, {
      matrix: input.edges,
      variables: { v: 0, u: 1, 'size[u]': 3, 'ans[u]': 3 },
    })
    expect(upward.active).toEqual([1])
    expect(upward.done).toEqual([2, 3])
    expect(down.active).toEqual([1])
    expect(down.done).toEqual([])
    expect(down.links.filter((e) => e.flow)).toHaveLength(1)
    expect(down.links.every((e) => e.arrow === false)).toBe(true)
    const edge = upward.links.find((e) => e.flow)!
    expect(down.links.find((e) => e.flow)).toMatchObject({
      x1: edge.x2,
      y1: edge.y2,
      x2: edge.x1,
      y2: edge.y1,
    })
    const result = draw(tree, input, { result: [5, 3, 5, 5] })
    expect(result.active).toHaveLength(0)
    expect(result.links.some((e) => e.flow)).toBe(false)
    expect(result.cells.map((c) => [c.x, c.y])).toEqual(upward.cells.map((c) => [c.x, c.y]))
  })
  it('draws each pair only once and reads the mask, not the previous BFS entry', () => {
    const graph = [[1, 2, 3], [0], [0], [0]]
    const m = draw(visits, { graph }, { matrix: graph, variables: { v: 0, mask: 5, step: 1 } })
    expect(m.links).toHaveLength(3)
    expect(m.links.every((e) => !e.arrow && !e.flow)).toBe(true)
    expect(m.active).toEqual([0])
    expect(m.done).toEqual([2])
    expect(m.labels[1].text).toContain('0101')
    expect(draw(visits, { graph: [[]] }, { matrix: [[]] }).cells).toHaveLength(1)
  })
  it('retains isolates, including the component of size one', () => {
    const input = {
      n: 5,
      edges: [
        [0, 1],
        [2, 3],
      ],
    }
    const m = draw(countPairs, input, { variables: { u: 2, q: [2, 3], remain: 1, ans: 8 } })
    expect(m.cells).toHaveLength(5)
    expect(m.links).toHaveLength(2)
    expect(m.done).toEqual([0, 1])
    expect(m.active).toEqual([2, 3])
    expect(m.links.filter((e) => e.color === palette.flow)).toHaveLength(1)
    const isolated = draw('count-the-number-of-complete-components', input, {
      variables: { u: 4, k: 1, s: 0, ans: 3 },
    })
    expect(isolated.active).toEqual([4])
    expect(isolated.done).toEqual([0, 1, 2, 3])
  })
  it('reconstructs removed layers without confusing remaining n with the original size', () => {
    const input = {
      n: 5,
      edges: [
        [0, 1],
        [1, 2],
        [2, 3],
        [3, 4],
      ],
    }
    const middle = draw('minimum-height-trees', input, { variables: { n: 3, q: [1, 3] } })
    expect(middle.active).toEqual([1, 3])
    expect(middle.cells.filter((c) => c.alpha! < 1).map((c) => c.label)).toEqual(['0', '4'])
    const result = draw('minimum-height-trees', input, { result: [2] })
    expect(result.done).toEqual([2])
  })
  it('counts a shared road once without assigning a direction to it', () => {
    const roads = [
      [0, 1],
      [0, 3],
      [1, 2],
      [1, 3],
      [2, 3],
    ]
    const rank = draw(
      'maximal-network-rank',
      { n: 4, roads },
      { variables: { u: 0, v: 1, rank: 4, best: 4 } },
    )
    expect(rank.active).toEqual([0, 1])
    expect(rank.links.filter((e) => e.color === palette.flow)).toHaveLength(4)
    expect(rank.links.every((e) => !e.arrow && !e.flow)).toBe(true)
  })
  it('distinguishes the destination from the node being dequeued', () => {
    const input = { n: 3, edges: [[0, 1]], source: 0, destination: 2 }
    const step = draw('find-if-path-exists-in-graph', input, {
      variables: { u: 1, destination: 2 },
    })
    expect(step.active).toEqual([1])
    const result = draw('find-if-path-exists-in-graph', input, { result: false })
    expect(result.active).toEqual([])
    expect(result.labels[0].text).toContain('不连通')
  })
  it('sends passengers to their parent, and charges no edge at the capital', () => {
    const id = 'minimum-fuel-cost-to-report-to-the-capital'
    const input = {
      roads: [
        [0, 1],
        [1, 2],
        [1, 3],
      ],
      seats: 2,
    }
    const step = draw(id, input, { variables: { u: 1, n: 3, ans: 4 } })
    expect(step.active).toEqual([1])
    expect(step.done).toEqual([2, 3])
    expect(step.links.filter((e) => e.flow)).toHaveLength(1)
    const root = draw(id, input, { variables: { u: 0, n: 4, ans: 4 } })
    expect(root.links.some((e) => e.flow)).toBe(false)
  })
  it.each([230, 354, 980])('keeps the graph and labels separate at width %s', (viewport) => {
    const edges = Array.from({ length: 7 }, (_, i) => [i, i + 1])
    const m = draw(tree, { n: 8, edges }, { matrix: edges }, viewport)
    expect(m.cells).toHaveLength(8)
    expect(m.height).toBeLessThanOrEqual(330)
    for (const [i, c] of m.cells.entries()) {
      expect(c.x - c.width / 2).toBeGreaterThan(0)
      expect(c.x + c.width / 2).toBeLessThan(m.width)
      expect(c.y - c.height / 2).toBeGreaterThan(32)
      expect(c.y + c.height / 2).toBeLessThan(m.height - 32)
      for (const d of m.cells.slice(i + 1))
        expect(Math.hypot(c.x - d.x, c.y - d.y)).toBeGreaterThan(c.width + 8)
    }
  })
  it('preserves the original matrix for directed, ambiguous, malformed or oversized inputs', () => {
    const matrix = [
      [0, 1],
      [1, 2],
    ]
    const cases: [string, Record<string, unknown>][] = [
      ['minimum-number-of-vertices-to-reach-all-nodes', { n: 3, edges: matrix }],
      ['all-ancestors-of-a-node-in-a-directed-acyclic-graph', { n: 3, edges: matrix }],
      ['find-eventual-safe-states', { graph: [[1], [0]] }],
      ['number-of-ways-to-arrive-at-destination', { n: 2, roads: [[0, 1, 7]] }],
      [visits, { graph: [[1], []] }],
      [
        tree,
        {
          n: 3,
          edges: [
            [0, 1],
            [1, 0],
          ],
        },
      ],
      [
        tree,
        {
          n: 3,
          edges: [
            [0, 1],
            [1, 3],
          ],
        },
      ],
      [countPairs, { n: 3, edges: [[0, 0]] }],
      [countPairs, { n: 9, edges: matrix }],
      [
        countPairs,
        {
          n: 5,
          edges: [
            [0, 1],
            [0, 2],
            [0, 3],
            [0, 4],
            [1, 2],
            [1, 3],
            [1, 4],
            [2, 3],
          ],
        },
      ],
      [countPairs, {}],
    ]
    for (const [id, input] of cases) {
      const m = draw(id, input, { matrix })
      expect(m.cells.map((c) => c.id)).toEqual([
        'matrix:0:0',
        'matrix:0:1',
        'matrix:1:0',
        'matrix:1:1',
      ])
      expect(m.links).toEqual([])
      expect(m.height).toBe(minimumCanvasHeight({ matrix }, 'matrix', m.width))
    }
  })
})
