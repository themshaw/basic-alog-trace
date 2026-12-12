import { describe, it, expect } from 'vitest'
import { sceneModel, visualFrame } from './scene-model'
describe('semantic scene layout', () => {
  it('makes a self-loop visible outside its linked-list node', () => {
    const m = sceneModel(
      { nodes: [{ id: 'n0', label: '7' }], edges: [{ from: 'n0', to: 'n0' }] },
      'linked-list',
      320,
      350,
    )
    const node = m.cells[0]
    expect(m.links.length).toBeGreaterThan(1)
    expect(m.links.every((l) => Math.hypot(l.x2 - l.x1, l.y2 - l.y1) > 0)).toBe(true)
    expect(m.links.some((l) => l.y1 < node.y - node.height / 2)).toBe(true)
    expect(m.links.at(-1)?.arrow).toBe(true)
  })
  it('routes a long cycle return above intermediate nodes', () => {
    const m = sceneModel(
      {
        nodes: [0, 1, 2, 3].map((i) => ({ id: `n${i}`, label: String(i) })),
        edges: [{ from: 'n3', to: 'n1', active: true }],
      },
      'linked-list',
      600,
      350,
    )
    const target = m.cells[1]
    expect(m.links.length).toBeGreaterThan(1)
    expect(m.links.some((l) => l.y1 < target.y - target.height / 2 && l.y2 === l.y1)).toBe(true)
    expect(m.links.at(-1)?.x2).toBe(target.x)
    expect(m.links.at(-1)?.arrow).toBe(true)
  })
  it('keeps sparse tree indices aligned with the actual current node', () => {
    const m = sceneModel({ array: [5, '∅', 8, 7], active: [3] }, 'tree', 600, 350)
    const node = m.cells.find((c) => c.id === 'node:3')!
    expect(node.label).toBe('7')
    expect(node.fill).not.toBe(m.cells[0].fill)
    expect(m.links).toHaveLength(2)
  })
  it('shows the actual reversed linked-list edge with stable node positions', () => {
    const m = sceneModel(
      {
        nodes: [
          { id: 'n0', label: '1' },
          { id: 'n1', label: '3' },
        ],
        edges: [{ from: 'n1', to: 'n0', active: true }],
      },
      'linked-list',
      600,
      350,
    )
    expect(m.cells[0].x).toBeLessThan(m.cells[1].x)
    expect(m.cells[0].y).toBe(m.cells[1].y)
    expect(m.links[0].x1).toBeGreaterThan(m.links[0].x2)
    expect(m.links[0].arrow).toBe(true)
  })
  it('preserves the final structure when a terminal frame contains only the answer', () => {
    const frames = [
      { index: 0, line: 1, message: 'step', state: { array: [1, 2], active: [1] } },
      { index: 1, line: 2, message: 'done', state: { result: 1 } },
    ]
    expect(visualFrame(frames, 1)?.state.array).toEqual([1, 2])
    expect(visualFrame(frames, 1)?.state.active).toBeUndefined()
    expect(visualFrame(frames, 1)?.state.result).toBe(1)
  })
  it('does not restore stale elements over an explicitly empty structure', () => {
    const frames = [
      { index: 0, line: 1, message: 'step', state: { array: [1, 2] } },
      { index: 1, line: 2, message: 'empty', state: { array: [] } },
    ]
    expect(visualFrame(frames, 1)?.state.array).toEqual([])
  })
  it('lays out empty matrix rows without invalid geometry', () => {
    const m = sceneModel({ matrix: [[], []] }, 'matrix', 350, 260)
    expect(m.cells).toHaveLength(0)
    expect(m.labels.every((l) => Number.isFinite(l.x) && Number.isFinite(l.y))).toBe(true)
  })
  it('renders backtracking choices beside their candidates, including undo to an empty path', () => {
    const state = { array: [1, 3, 5], path: [1, 3] }
    const m = sceneModel(state, 'backtracking', 600, 350)
    expect(m.cells.filter((c) => c.id.startsWith('arr:'))).toHaveLength(3)
    expect(m.cells.filter((c) => c.id.startsWith('track:path:')).map((c) => c.label)).toEqual([
      '1',
      '3',
    ])
    const empty = sceneModel({ ...state, path: [] }, 'backtracking', 600, 350)
    expect(empty.labels.some((l) => l.text.includes('空路径'))).toBe(true)
  })
})
