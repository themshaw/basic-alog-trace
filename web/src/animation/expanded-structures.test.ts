import { describe, expect, it } from 'vitest'
import type { TraceState } from '../types'
import { sceneModel } from './scene-model'
import { minimumCanvasHeight, minimumCanvasWidth } from './scene-layout'

const trie: TraceState = {
  nodes: [
    { id: 'root', label: '起点' },
    { id: 'roota', label: 'a' },
    { id: 'rootap', label: 'p✓' },
    { id: 'rootb', label: 'b' },
    { id: 'rootba', label: 'a✓' },
  ],
  edges: [
    { from: 'root', to: 'roota' },
    { from: 'roota', to: 'rootap' },
    { from: 'root', to: 'rootb' },
    { from: 'rootb', to: 'rootba' },
  ],
  variables: { word: 'ap' },
}
describe('expanded curriculum structures', () => {
  it.each([354, 980])(
    'lays trie roots above descendants and separates sibling prefixes at width %s',
    (width) => {
      const context = { topic: 'trie' as const }
      const height = minimumCanvasHeight(trie, 'graph', width, context)
      const scene = sceneModel(trie, 'graph', width, height, context)
      const nodes = new Map(scene.cells.map((c) => [c.id.slice(5), c]))
      for (const e of trie.edges!) expect(nodes.get(e.from)!.y).toBeLessThan(nodes.get(e.to)!.y)
      expect(nodes.get('roota')!.y).toBe(nodes.get('rootb')!.y)
      expect(nodes.get('roota')!.x + 44).toBeLessThan(nodes.get('rootb')!.x)
      expect(nodes.get('rootap')!.label).toBe('p✓')
      expect(scene.links).toHaveLength(trie.edges!.length)
      expect(
        scene.cells.every((n) => n.x - 22 >= 0 && n.x + 22 <= width && n.y + 22 < height),
      ).toBe(true)
    },
  )
  it('keeps a wide trie readable instead of shrinking letters, and sizes a deep trie vertically', () => {
    const state: TraceState = {
      nodes: [
        { id: 'root', label: '起点' },
        ...Array.from({ length: 26 }, (_, i) => ({
          id: `n${i}`,
          label: String.fromCharCode(97 + i),
        })),
      ],
      edges: Array.from({ length: 26 }, (_, i) => ({ from: 'root', to: `n${i}` })),
    }
    const context = { topic: 'trie' as const },
      width = minimumCanvasWidth(state, 354, context),
      height = minimumCanvasHeight(state, 'graph', width, context)
    expect(width).toBeGreaterThan(354)
    const scene = sceneModel(state, 'graph', width, height, context)
    const children = scene.cells.slice(1).sort((a, b) => a.x - b.x)
    for (let i = 1; i < children.length; i++)
      expect(children[i].x - children[i - 1].x).toBeGreaterThanOrEqual(64)
    state.edges = state.nodes!.slice(1).map((n, i) => ({ from: state.nodes![i].id, to: n.id }))
    expect(minimumCanvasWidth(state, 354, context)).toBe(354)
    const depthHeight = minimumCanvasHeight(state, 'graph', 354, context)
    expect(depthHeight).toBeGreaterThan(2000)
    expect(sceneModel(state, 'graph', 354, depthHeight, context).cells.at(-1)!.y + 22).toBeLessThan(
      depthHeight,
    )
  })
  it('does not turn ordinary graph nodes into a prefix tree', () => {
    const scene = sceneModel(trie, 'graph', 700, 400, { topic: 'graph' })
    expect(scene.labels.some((l) => l.id.startsWith('trie-'))).toBe(false)
    expect(minimumCanvasWidth(trie, 354, { topic: 'graph' })).toBe(354)
  })
  it('renders exact forward and reciprocal weights as visible model labels', () => {
    const forward = sceneModel(
      {
        nodes: [
          { id: 'a', label: 'a' },
          { id: 'b', label: 'b' },
        ],
        edges: [{ from: 'a', to: 'b', label: '2' }],
      },
      'graph',
      354,
      400,
      { problemId: 'evaluate-division' },
    )
    const reverse = sceneModel(
      {
        nodes: [
          { id: 'a', label: 'a' },
          { id: 'b', label: 'b' },
        ],
        edges: [{ from: 'b', to: 'a', label: '0.5', active: true }],
      },
      'graph',
      354,
      400,
      { problemId: 'evaluate-division' },
    )
    expect(forward.labels.find((l) => l.id.startsWith('edge-label:'))!.text).toBe('2')
    expect(reverse.labels.find((l) => l.id.startsWith('edge-label:'))!.text).toBe('0.5')
    expect(reverse.links[0].y1).not.toBe(forward.links[0].y1)
    expect(reverse.links[0].arrow).toBe(true)
  })
  it('labels LRU direction and eviction accurately without changing ordinary queue semantics', () => {
    const state = { queue: [2, 1], variables: { operation: 'get', key: 2 } }
    const cache = sceneModel(state, 'linked-list', 354, 400, { problemId: 'lru-cache' })
    expect(cache.labels.find((l) => l.id === 'lru-order')!.text).toBe('最近使用 → 最久未使用')
    expect(cache.labels.find((l) => l.id === 'lru-mru')!.x).toBeLessThan(
      cache.labels.find((l) => l.id === 'lru-evict')!.x,
    )
    expect(cache.labels.some((l) => l.text.includes('淘汰候选'))).toBe(true)
    const queue = sceneModel(state, 'graph', 354, 400, { problemId: 'course-schedule' })
    expect(queue.labels.some((l) => l.id.startsWith('lru-'))).toBe(false)
    expect(queue.labels.find((l) => l.id === 'seq-name')!.text).toBe('当前队列')
    const empty = sceneModel({ ...state, queue: [] }, 'linked-list', 354, 400, {
      problemId: 'lru-cache',
    })
    expect(empty.cells).toHaveLength(0)
    expect(empty.labels.some((l) => l.text === '缓存为空')).toBe(true)
    expect(empty.labels.some((l) => l.id === 'lru-evict')).toBe(false)
  })
})

describe('reviewed graph and cache boundaries', () => {
  it.each([250, 270])('routes a graph self-loop completely inside a %spx-high canvas', (height) => {
    const scene = sceneModel(
      { nodes: [{ id: 'a', label: 'a' }], edges: [{ from: 'a', to: 'a', label: '1' }] },
      'graph',
      354,
      height,
      { problemId: 'evaluate-division' },
    )
    const node = scene.cells[0]
    expect(scene.links).toHaveLength(4)
    expect(
      scene.links.every(
        (l) =>
          l.x1 >= 0 &&
          l.x1 <= 354 &&
          l.x2 >= 0 &&
          l.x2 <= 354 &&
          l.y1 >= 0 &&
          l.y1 <= height &&
          l.y2 >= 0 &&
          l.y2 <= height,
      ),
    ).toBe(true)
    expect(scene.links.every((l) => Math.hypot(l.x2 - l.x1, l.y2 - l.y1) > 0)).toBe(true)
    expect(scene.links.some((l) => l.y1 > node.y + node.height / 2 && l.y2 === l.y1)).toBe(true)
    expect(scene.links.at(-1)!.arrow).toBe(true)
    expect(scene.labels.some((l) => l.id.startsWith('edge-label:') && l.text === '1')).toBe(true)
  })
  it.each([20, 40])(
    'keeps %s LRU entries readable with MRU/LRU labels on the correct ends',
    (count) => {
      const context = { problemId: 'lru-cache' }
      const state = { queue: Array.from({ length: count }, (_, i) => count - i) }
      const width = minimumCanvasWidth(state, 354, context)
      const scene = sceneModel(state, 'linked-list', width, 400, context)
      expect(width).toBeGreaterThan(354)
      expect(scene.cells).toHaveLength(count)
      expect(
        scene.cells.every(
          (c) =>
            c.width >= 49 && c.height >= 49 && c.x - c.width / 2 >= 0 && c.x + c.width / 2 <= width,
        ),
      ).toBe(true)
      expect(scene.cells.map((c) => c.label)).toEqual(state.queue.map(String))
      for (let i = 1; i < scene.cells.length; i++)
        expect(scene.cells[i].x - scene.cells[i - 1].x).toBeGreaterThanOrEqual(57)
      expect(scene.labels.find((l) => l.id === 'lru-mru')!.x).toBe(scene.cells[0].x)
      expect(scene.labels.find((l) => l.id === 'lru-evict')!.x).toBe(scene.cells.at(-1)!.x)
      expect(minimumCanvasWidth(state, 354, { problemId: 'course-schedule' })).toBe(354)
      expect(minimumCanvasWidth({ queue: [2, 1] }, 354, context)).toBe(354)
    },
  )
})

describe('compact graph self-loop bounds', () => {
  it.each([60, 125])('keeps both the node and its complete loop in a %spx graph area', (height) => {
    const scene = sceneModel(
      { nodes: [{ id: 'a', label: 'a' }], edges: [{ from: 'a', to: 'a', label: '1' }] },
      'graph',
      354,
      height,
    )
    expect(scene.cells.every((c) => c.y - c.height / 2 >= 0 && c.y + c.height / 2 <= height)).toBe(
      true,
    )
    expect(
      scene.links.every(
        (l) =>
          l.x1 >= 0 &&
          l.x2 >= 0 &&
          l.x1 <= 354 &&
          l.x2 <= 354 &&
          l.y1 >= 0 &&
          l.y2 >= 0 &&
          l.y1 <= height &&
          l.y2 <= height,
      ),
    ).toBe(true)
    expect(scene.links.length).toBeGreaterThanOrEqual(3)
    expect(scene.links.at(-1)!.arrow).toBe(true)
  })
})
