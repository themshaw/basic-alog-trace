import { describe, it, expect } from 'vitest'
import type { TraceFrame } from '../types'
import { reverseModel, reverseGeometry } from './reverse-model'

const initial: TraceFrame = {
  index: 0,
  line: 1,
  message: '初始',
  state: {
    nodes: [
      { id: 'n0', label: 'n0 · 7', status: 'active' },
      { id: 'n1', label: 'n1 · 7', status: 'pending' },
    ],
    edges: [{ from: 'n0', to: 'n1' }],
    variables: { prev: '∅', current: 'n0', next: '∅' },
  },
}
const saved: TraceFrame = {
  index: 1,
  line: 5,
  message: '第一步',
  state: { ...initial.state, variables: { prev: '∅', current: 'n0', next: 'n1' } },
}
const turned: TraceFrame = {
  index: 2,
  line: 6,
  message: '第二步',
  state: { ...saved.state, edges: [] },
}
const moved: TraceFrame = {
  index: 3,
  line: 8,
  message: '第三步',
  state: {
    nodes: [
      { id: 'n0', label: 'n0 · 7', status: 'done' },
      { id: 'n1', label: 'n1 · 7', status: 'active' },
    ],
    edges: [],
    variables: { prev: 'n0', current: 'n1', next: 'n1' },
  },
}
const end: TraceFrame = {
  index: 7,
  line: 9,
  message: '完成',
  state: {
    nodes: initial.state.nodes!.map((n) => ({ ...n, status: 'done' })),
    edges: [{ from: 'n1', to: 'n0' }],
    variables: { prev: 'n1', current: '∅', next: '∅' },
  },
}

describe('反转链表的可视化', () => {
  it('keeps equal values distinct and shows a saved destination even after the edge is gone', () => {
    const before = reverseModel(saved, initial)
    expect(before.phase).toBe('save')
    expect(before.entries.map((n) => n.value)).toEqual(['7', '7'])
    expect(before.entries.map((n) => n.to)).toEqual(['n1', null])
    const after = reverseModel(turned, saved)
    expect(after.phase).toBe('turn')
    expect(after.reversed).toBe(1)
    expect(after.next).toBe('n1')
    expect(after.entries.map((n) => n.to)).toEqual([null, null])
    const advance = reverseModel(moved, turned)
    expect(advance.phase).toBe('move')
    expect(advance.prev).toBe('n0')
    expect(advance.current).toBe(advance.next)
  })
  it('can seek to completion and rewind without carrying over a reversed link', () => {
    const done = reverseModel(end)
    expect(done.entries.map((n) => n.to)).toEqual([null, 'n0'])
    expect(done.reversed).toBe(2)
    expect(done.phase).toBe('finish')
    expect(done.pointerNext).toBe(false)
    expect(reverseModel(initial).reversed).toBe(0)
    expect(reverseModel(initial).entries[0].to).toBe('n1')
  })
  it('distinguishes a nil assignment from reading nil for the singleton, and handles empty lists', () => {
    const state = { ...initial.state, nodes: initial.state.nodes!.slice(0, 1), edges: [] }
    const save = reverseModel({ ...saved, state })
    const turn = reverseModel({ ...turned, state })
    expect(save.phase).toBe('save')
    expect(save.reversed).toBe(0)
    expect(turn.phase).toBe('turn')
    expect(turn.reversed).toBe(1)
    expect(turn.entries[0].to).toBeNull()
    expect(
      reverseModel({
        ...end,
        state: { nodes: [], edges: [], variables: { prev: '∅', current: '∅', next: '∅' } },
      }).summary,
    ).toContain('空链表')
  })
  it.each([310, 740])(
    'fits a four-node lesson at %d px, panning larger lists rather than hiding destinations',
    (width) => {
      const { width: track, x, box } = reverseGeometry(width, ['1', '3', '5', '7'])
      expect(track).toBe(width)
      expect(x(0) - x(-1)).toBeGreaterThan(box)
      expect(x(4)).toBeLessThan(width)
      const long = reverseGeometry(width, Array(50).fill('-2147483648'))
      expect(long.width).toBeGreaterThan(width)
      expect(long.x(49) - long.x(48) - long.box).toBeGreaterThan(13)
      expect(long.x(50)).toBeLessThan(long.width)
      expect(long.x(-1)).toBeGreaterThan(0)
    },
  )
})
