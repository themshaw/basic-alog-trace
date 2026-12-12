import { describe, expect, it } from 'vitest'
import { sceneModel, visualFrame } from './scene-model'

describe('algorithm visual explanations', () => {
  it('shows exactly the binary candidates, including the previous midpoint excluded by a branch', () => {
    const scene = sceneModel(
      { array: [2, 5, 8, 12, 17], pointers: { left: 3, mid: 2, right: 4 } },
      'array',
      900,
      420,
      { problemId: 'binary-search', input: { target: 12 } },
    )
    expect(scene.cells.filter((c) => c.excluded).map((c) => c.id)).toEqual([
      'arr:0',
      'arr:1',
      'arr:2',
    ])
    expect(scene.labels.some((l) => l.text.includes('候选区间  ·  2 个'))).toBe(true)
    expect(scene.labels.some((l) => l.text.includes('8  <  12'))).toBe(true)
    const full = sceneModel(
      { array: [2, 5, 8, 12, 17], pointers: { left: 0, mid: 2, right: 4 } },
      'array',
      900,
      420,
      { problemId: 'binary-search', input: { target: 12 } },
    )
    expect(full.cells.every((c) => !c.excluded)).toBe(true)
  })
  it('does not infer binary search semantics from numeric bounds used by other algorithms', () => {
    const scene = sceneModel(
      { array: [1, 2, 3], pointers: { left: 1, right: 2 } },
      'array',
      600,
      350,
      { problemId: 'eating-speed', topic: 'binary-search' },
    )
    expect(scene.cells.every((c) => !c.excluded)).toBe(true)
    expect(scene.labels.some((l) => l.text.includes('候选区间'))).toBe(false)
  })
  it('shows no invented window until actual window bounds are present', () => {
    const initial = sceneModel({ array: ['a', 'b', 'c'] }, 'array', 600, 350, {
      topic: 'sliding-window',
    })
    expect(initial.shapes).toHaveLength(0)
    const active = sceneModel(
      { array: ['a', 'b', 'c'], pointers: { left: 1, right: 2 } },
      'array',
      600,
      350,
      { topic: 'sliding-window' },
    )
    expect(active.shapes).toHaveLength(1)
    expect(active.labels.some((l) => l.text.includes('当前窗口  ·  2 个'))).toBe(true)
    expect(active.cells.every((c) => !c.excluded)).toBe(true)
  })
  it('ends binary search without restoring an obsolete candidate window', () => {
    const frame = visualFrame(
      [
        {
          index: 0,
          line: 1,
          message: '查找',
          state: { array: [2, 5, 8], pointers: { left: 0, right: 2, mid: 1 } },
        },
        { index: 1, line: 2, message: '完成', state: { result: 1 } },
      ],
      1,
    )!
    const scene = sceneModel(frame.state, 'array', 600, 350, { problemId: 'binary-search' })
    expect(scene.labels.some((l) => l.text.includes('候选区间'))).toBe(false)
    expect(scene.labels.some((l) => l.text.includes('返回下标 1'))).toBe(true)
  })
  it('draws the actual short-wall area at a non-default custom input', () => {
    const scene = sceneModel(
      { array: [3, 9, 2, 4], pointers: { left: 0, right: 3 } },
      'array',
      700,
      420,
      { problemId: 'max-water' },
    )
    const water = scene.shapes![0]
    const left = scene.cells[0],
      right = scene.cells[3]
    expect(water.x).toBe(left.x)
    expect(water.width).toBe(right.x - left.x)
    expect(water.height).toBeCloseTo(left.height)
    expect(scene.labels.some((l) => l.text === '3 × 3 = 9')).toBe(true)
  })
  it('keeps short arrays and water geometry finite at narrow widths', () => {
    for (const input of [[0], [1, 8, 0, 4]]) {
      const scene = sceneModel(
        { array: input, pointers: { left: 0, right: input.length - 1 } },
        'array',
        330,
        350,
        { problemId: 'max-water' },
      )
      expect(
        scene.cells.every((c) => Number.isFinite(c.x) && Number.isFinite(c.y) && c.height > 0),
      ).toBe(true)
    }
  })
})

describe('responsive diagram geometry', () => {
  it('wraps a long linked list into positive-size nodes and keeps real cross-row edges', async () => {
    const { minimumCanvasHeight } = await import('./scene-layout')
    const nodes = Array.from({ length: 13 }, (_, i) => ({ id: `n${i}`, label: `n${i} · ${i}` }))
    const edges = nodes.slice(1).map((n, i) => ({ from: n.id, to: nodes[i].id, active: i === 4 }))
    const state = { nodes, edges, variables: { prev: 'n3', current: 'n4', next: 'n5' } }
    const height = minimumCanvasHeight(state, 'linked-list', 330)
    const scene = sceneModel(state, 'linked-list', 330, height, {
      problemId: 'reverse-linked-list',
    })
    expect(scene.cells).toHaveLength(13)
    expect(
      scene.cells.every(
        (c) =>
          c.width > 30 &&
          c.height > 0 &&
          c.x - c.width / 2 >= 0 &&
          c.x + c.width / 2 <= 330 &&
          c.y + c.height / 2 < height,
      ),
    ).toBe(true)
    const uniqueRows = new Set(scene.cells.map((c) => c.y))
    expect(uniqueRows.size).toBeGreaterThan(1)
    expect(scene.links.filter((l) => l.arrow)).toHaveLength(12)
    for (const a of scene.cells)
      for (const b of scene.cells) {
        if (a.id === b.id) continue
        expect(
          Math.abs(a.x - b.x) >= (a.width + b.width) / 2 ||
            Math.abs(a.y - b.y) >= (a.height + b.height) / 2,
        ).toBe(true)
      }
  })
  it('leaves space after three coincident pointers before the next array row', async () => {
    const { minimumCanvasHeight } = await import('./scene-layout')
    const state = { array: [1, 2, 3, 4, 5, 6, 7, 8, 9], pointers: { left: 2, mid: 2, right: 2 } }
    const height = minimumCanvasHeight(state, 'array', 354)
    const scene = sceneModel(state, 'array', 354, height, { problemId: 'binary-search' })
    const pointerBottom = Math.max(
      ...scene.labels.filter((l) => l.id.startsWith('pointer:')).map((l) => l.y + l.size / 2),
    )
    const nextRow = Math.min(
      ...scene.cells.filter((c) => c.y > scene.cells[0].y).map((c) => c.y - c.height / 2 - 22),
    )
    expect(pointerBottom + 16).toBeLessThan(nextRow)
    expect(scene.labels.every((l) => l.y > 0 && l.y < height)).toBe(true)
  })
  it('keeps the water equation above the tallest wall value at mobile widths', () => {
    const scene = sceneModel(
      { array: [1, 8, 6, 2, 5, 4, 8, 3, 7], pointers: { left: 6, right: 7 } },
      'array',
      354,
      400,
      { problemId: 'max-water' },
    )
    const equation = scene.labels.find((l) => l.id === 'water-area')!
    const values = scene.labels.filter((l) => l.id.startsWith('value:'))
    expect(equation.y + equation.size / 2 + 12).toBeLessThan(
      Math.min(...values.map((l) => l.y - l.size / 2)),
    )
    expect(scene.labels.find((l) => l.id === 'pointer:6')!.y).not.toBe(
      scene.labels.find((l) => l.id === 'pointer:7')!.y,
    )
  })
})
