import { describe, it, expect } from 'vitest'
import { observations, predictionFor } from './prediction'
import { sceneModel, visualFrame } from './scene-model'
import { palette } from './scene-colors'
import type { TraceResult, TraceState } from '../types'
function trace(states: TraceState[], result: unknown, messages: string[] = []): TraceResult {
  return {
    frames: states.map((state, index) => ({
      index,
      line: index + 1,
      state,
      message: messages[index] ?? '执行' + index,
    })),
    code: '',
    result,
    truncated: false,
  }
}
describe('interactive predictions from trace snapshots', () => {
  it('asks about the actual new interval, even when it becomes empty', () => {
    const a = [2, 4, 6, 9]
    const t = trace(
      [
        { array: a },
        { array: a, active: [1], pointers: { left: 0, mid: 1, right: 3 } },
        { array: a, pointers: { left: 2, mid: 1, right: 3 } },
        { array: a, active: [2], pointers: { left: 2, mid: 2, right: 3 } },
        { array: a, pointers: { left: 2, mid: 2, right: 1 } },
        { result: -1 },
      ],
      -1,
    )
    expect(predictionFor('binary-search', t, 0)?.answer).toBe('1')
    expect(predictionFor('binary-search', t, 1)?.answer).toBe('[2, 3]')
    expect(predictionFor('binary-search', t, 3)?.answer).toBe('空区间')
    expect(predictionFor('binary-search', t, 4)?.answer).toBe('-1')
    expect(predictionFor('binary-search', t, 5)).toBeNull()
  })
  it('distinguishes pointers with repeated values and predicts an initial nil edge', () => {
    const nodes = [
      { id: 'n0', label: '6' },
      { id: 'n1', label: '6' },
    ]
    const start = {
      nodes,
      edges: [{ from: 'n0', to: 'n1' }],
      variables: { current: 'n0', next: '∅', prev: '∅' },
    }
    const saved = { ...start, variables: { ...start.variables, next: 'n1' } }
    const t = trace(
      [start, saved, { ...saved, edges: [] }],
      [6, 6],
      ['开始', '第一步：保存', '第二步：改变'],
    )
    expect(predictionFor('reverse-linked-list', t, 0)?.answer).toBe('n1')
    expect(predictionFor('reverse-linked-list', t, 1)?.answer).toBe('nil')
  })
  it('never proposes reordered valid solutions as a wrong answer', () => {
    for (const result of [
      [1, 2],
      [[2, 2, 3], [7]],
    ]) {
      const p = predictionFor('two-sum', trace([{ array: [2, 1] }, { result }], result), 0)!
      expect(p.options).not.toContain(JSON.stringify([...result].reverse()))
      expect(p.options.filter((o) => o === JSON.stringify(result))).toHaveLength(1)
      expect(p.options.length).toBeGreaterThan(1)
    }
  })
  it('does not reveal a final answer when a trace has been truncated', () => {
    const t = trace([{ array: [3] }, { pointers: { i: 1 } }], 99)
    t.truncated = true
    expect(predictionFor('anything', t, 0)?.answer).not.toBe('99')
  })
  it('reports zero and false as real values, not missing or unchanged values', () => {
    const t = trace(
      [{ variables: { size: 1, seen: true } }, { variables: { size: 0, seen: false } }],
      false,
    )
    expect(
      observations(t.frames[1], t.frames[0])
        .filter((x) => x.changed)
        .map((x) => x.value),
    ).toEqual([0, false])
  })
  it('explains that an empty tree has no root level to add', () => {
    const t = trace([{ array: [] }, { result: 0 }], 0)
    const q = predictionFor('maximum-depth-of-binary-tree', t, 0)!
    expect(q.answer).toBe('0')
    expect(q.reason).toContain('没有根节点')
    expect(q.question).not.toContain('根节点会')
    expect(q.options).not.toContain('-1')
  })
  it('keeps the whole tree visible while raw Go frames only contain a recursive subtree', () => {
    const id = 'maximum-depth-of-binary-tree'
    const t = trace(
      [
        { array: [5, 2, 8, '∅', 3] },
        { array: [3] },
        { array: [2, '∅', 3] },
        { array: [8], variables: { leftDepth: 0, rightDepth: 0, depth: 1 } },
      ],
      3,
    )
    const f = visualFrame(t.frames, 3, id)!
    const m = sceneModel(f.state, 'tree', 720, 330, { problemId: id, step: 3 })
    expect(m.cells).toHaveLength(4)
    expect(m.cells.find((c) => c.fill === palette.amber)?.label).toBe('8')
    expect(t.frames[3].state.array).toEqual([8])
  })
})
