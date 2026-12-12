import { describe, expect, it } from 'vitest'
import { structureAtStep, windowBounds } from './lesson-structure'
import { sceneModel } from './scene-model'
import { minimumCanvasHeight } from './scene-layout'

describe('扩展课的高亮与指针', () => {
  it('反映可收缩到空的滑窗和刚开始积累的定长窗', () => {
    const state = { array: [2, 1, 4], variables: { l: 1, i: 0 } }
    expect(windowBounds(state, { problemId: 'count-subarrays-with-score-less-than-k' })).toEqual({
      left: 1,
      right: 0,
    })
    expect(windowBounds(state, { problemId: 'sliding-subarray-beauty', input: { k: 3 } })).toEqual({
      left: 0,
      right: 0,
    })
    expect(windowBounds(state, { problemId: 'defuse-the-bomb' })).toBeUndefined()
    expect(
      windowBounds(
        { ...state, result: 4 },
        { problemId: 'count-subarrays-with-score-less-than-k' },
      ),
    ).toBeUndefined()
    expect(state).not.toHaveProperty('pointers')
    const scene = sceneModel({ ...state, variables: { l: 1, i: 1 } }, 'array', 640, 360, {
      topic: 'sliding-window',
      problemId: 'count-subarrays-with-score-less-than-k',
    })
    expect(scene.labels.filter((l) => l.id.startsWith('pointer:')).map((l) => l.text)).toEqual([
      '▴\n左右同位',
    ])
  })
  it('链表快照按当前位置而非相同的值高亮，跨行仍有完整指向', () => {
    const state = { array: [1, 1, 1, 1, 1], variables: { 'p.Val': 1 } }
    const context = { topic: 'linked-list' as const, step: 2, problemId: 'linked-list-components' }
    const adapted = structureAtStep(state, 'array', context)
    expect(adapted.state.nodes?.map((n) => n.status === 'active')).toEqual([
      false,
      true,
      false,
      false,
      false,
    ])
    const h = minimumCanvasHeight(state, 'array', 300, context)
    const scene = sceneModel(state, 'array', 300, h, context)
    expect(scene.links.filter((l) => l.arrow)).toHaveLength(4)
    expect(scene.cells.every((c) => c.y + c.height / 2 <= h)).toBe(true)
    expect(state).not.toHaveProperty('nodes')
  })
  it('优先展示插入排序已接回的部分，空结果不复用旧节点', () => {
    const context = { topic: 'linked-list' as const, step: 1, problemId: 'insertion-sort-list' }
    const a = structureAtStep(
      { array: [2], variables: { 'encodeList(dummy.Next)': [1, 2] } },
      'array',
      context,
    )
    expect(a.state.nodes?.map((n) => n.label)).toEqual(['1', '2'])
    expect(structureAtStep({ array: [], result: [] }, 'array', context).state.nodes).toBeUndefined()
  })
  it('树节点只有唯一值匹配时才自动高亮', () => {
    const vars = { 'p.Val': 4 }
    expect(structureAtStep({ array: [1, 2, 4], variables: vars }, 'tree', {}).state.active).toEqual(
      [2],
    )
    expect(
      structureAtStep({ array: [1, 4, 4], variables: vars }, 'tree', {}).state.active,
    ).toBeUndefined()
  })
})
