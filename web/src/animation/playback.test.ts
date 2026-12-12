import { describe, it, expect } from 'vitest'
import { initialPlayback, playbackReducer as reduce } from './playback'
describe('算法步骤播放器', () => {
  it('新输入清除旧索引与播放状态，保留用户速度', () => {
    expect(
      reduce({ index: 8, total: 10, playing: true, speed: 2 }, { type: 'load', total: 3 }),
    ).toEqual({ index: 0, total: 3, playing: false, speed: 2 })
  })
  it('跳转限制在真实步骤内并暂停', () => {
    expect(
      reduce({ index: 1, total: 4, playing: true, speed: 1 }, { type: 'seek', index: 100 }),
    ).toEqual({ index: 3, total: 4, playing: false, speed: 1 })
    expect(
      reduce({ index: 1, total: 4, playing: true, speed: 1 }, { type: 'seek', index: -10 }).index,
    ).toBe(0)
  })
  it('最后一步停止计时，重新播放从头开始', () => {
    const end = reduce({ index: 2, total: 4, playing: true, speed: 1 }, { type: 'tick' })
    expect(end).toEqual({ index: 3, total: 4, playing: false, speed: 1 })
    expect(reduce(end, { type: 'play' })).toEqual({ index: 0, total: 4, playing: true, speed: 1 })
  })
  it('前进后退精确恢复索引，不改变步骤数量', () => {
    const first = reduce(initialPlayback, { type: 'load', total: 5 })
    const next = reduce(first, { type: 'next' })
    expect(next.index).toBe(1)
    expect(reduce(next, { type: 'previous' })).toEqual(first)
  })
  it('空结果不可播放且索引不会为负', () => {
    expect(reduce(initialPlayback, { type: 'play' }).playing).toBe(false)
    expect(reduce(initialPlayback, { type: 'previous' }).index).toBe(0)
  })
})
