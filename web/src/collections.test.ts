import { describe, expect, it } from 'vitest'
import type { ProblemSummary, Progress } from './types'
import {
  collectionId,
  collectionRank,
  inCollection,
  collections,
  extendedNumbers,
  matchesLesson,
  selectLessons,
} from './collections'
import extensionIndex from './learning/extension-index.json'

describe('题库分组与题号搜索', () => {
  it('保留原题单的顺序，新增题按题号排列，专题归属不重叠', () => {
    expect(collections.map((c) => c.numbers.length)).toEqual([30, 120, 670])
    expect(new Set(extendedNumbers).size).toBe(670)
    expect(Object.keys(extensionIndex)).toHaveLength(17)
    expect(extendedNumbers.every((n, i) => !i || n > extendedNumbers[i - 1])).toBe(true)
    for (const c of collections) {
      expect(collectionId(c.id)).toBe(c.id)
      c.numbers.forEach((number, i) => {
        const problem = { number } as ProblemSummary
        expect(inCollection(problem, c.id)).toBe(true)
        expect(collectionRank(problem, c.id)).toBe(i)
        expect(inCollection(problem, 'extended')).toBe(c.id === 'extended')
      })
    }
    expect(collectionId('unknown')).toBe('')
  })
  it('纯数字精确匹配，文字可按中文、英文、专题和链接名检索', () => {
    const problem = {
      number: 834,
      title: '树中距离之和',
      englishTitle: 'Sum of Distances in Tree',
      id: 'sum-of-distances-in-tree',
    } as ProblemSummary
    for (const q of [
      ' 834 ',
      'LeetCode 834',
      'lc834',
      '#834',
      '距离',
      'DISTANCES',
      '图论',
      'sum-of-distances',
      '',
    ]) {
      expect(matchesLesson(problem, q, '图论')).toBe(true)
    }
    for (const q of ['83', '#34', '树深', 'LC1834'])
      expect(matchesLesson(problem, q, '图论')).toBe(false)
  })
  it('下一课保留搜索、收藏和专题条件，当前题状态改变后仍能找到后继', () => {
    const lessons = [16, 29, 31].map(
      (number) =>
        ({
          number,
          id: String(number),
          title: '练习',
          englishTitle: 'Lesson',
          topic: 'array',
          difficulty: 'medium',
        }) as ProblemSummary,
    )
    const progress = { '31': { bookmarked: true } as Progress }
    const params = new URLSearchParams(
      'collection=extended&status=bookmarked&topic=array&difficulty=medium',
    )
    expect(selectLessons(lessons, progress, params).filtered.map((p) => p.number)).toEqual([31])
    expect(selectLessons(lessons, progress, params, '16').filtered.map((p) => p.number)).toEqual([
      16, 31,
    ])
    params.set('q', '#16')
    expect(selectLessons(lessons, progress, params, '16').filtered.map((p) => p.number)).toEqual([
      16,
    ])
  })
})
