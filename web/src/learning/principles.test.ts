import { describe, expect, it } from 'vitest'
import { topics } from '../topics'
import type { ProblemSummary } from '../types'
import { casebook, casesFor, nextLesson } from './casebook'
import { topicInsight } from './principles'

const lessons = Object.values(
  import.meta.glob<ProblemSummary>('../../../content/problems/*.json', {
    eager: true,
    import: 'default',
  }),
)

describe('举一反三专题练习', () => {
  it('covers each real lesson once, starts with its assigned case and avoids dead or circular links', () => {
    expect(lessons).toHaveLength(1000)
    expect(Object.values(casebook).flat()).toHaveLength(64)
    for (const { id } of topics) {
      const inTopic = lessons.filter((p) => p.topic === id)
      expect(topicInsight(id)).toBeTruthy()
      expect(casebook[id].flatMap((c) => c.lessons).sort()).toEqual(
        inTopic.map((p) => p.number).sort(),
      )
      for (const lesson of inTopic) {
        const cases = casesFor(lesson)
        expect(cases[0].lessons).toContain(lesson.number)
        expect(new Set(cases.map((c) => c.question)).size).toBe(casebook[id].length)
        for (const item of cases) {
          const target = nextLesson(item, lesson, lessons)
          expect(target?.problem.id, lesson.id + ' · ' + item.title).toBeTruthy()
          expect(target?.problem.id).not.toBe(lesson.id)
          expect(target?.reason).toBeTruthy()
          expect(item.choices[item.answer]).toBeTruthy()
          expect(item.choices[0]).not.toBe(item.choices[1])
        }
      }
    }
  })
  it('asks for a boundary decision before linking to the corresponding follow-up lesson', () => {
    const reverse = lessons.find((l) => l.number === 206)!
    const search = lessons.find((l) => l.number === 704)!
    const local = casesFor(reverse)[0]
    const boundary = casesFor(search)[0]
    expect(local.choices[local.answer]).toBe('指向 D')
    expect(boundary.choices[boundary.answer]).toContain('继续查左边')
    expect(nextLesson(local, reverse, lessons)?.problem.number).toBe(92)
    expect(nextLesson(boundary, search, lessons)?.problem.number).toBe(34)
    expect(nextLesson(boundary, search, [])).toBeUndefined()
  })
})
