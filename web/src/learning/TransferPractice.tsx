import { useState } from 'react'
import {
  ArrowRight,
  Check,
  ChevronLeft,
  ChevronRight,
  CornerDownRight,
  Lightbulb,
  Shuffle,
  X,
} from 'lucide-react'
import { useApp } from '../state'
import { topicById } from '../topics'
import type { Problem } from '../types'
import { casesFor, nextLesson } from './casebook'
import { CaseDiagram } from './CaseDiagram'
import './principles.css'

export default function Principles({ problem }: { problem: Problem }) {
  return <TopicExercises key={problem.id} problem={problem} />
}

function TopicExercises({ problem }: { problem: Problem }) {
  const { problems } = useApp()
  const cases = casesFor(problem)
  const [position, setPosition] = useState(0)
  const [selections, setSelections] = useState<Record<number, number>>({})
  const item = cases[position]
  const selected = selections[position]
  const answered = selected !== undefined
  const correct = selected === item.answer
  const transfer = nextLesson(item, problem, problems)
  return (
    <section className="idea-lab" aria-label="举一反三">
      <div className="idea-header">
        <div>
          <Shuffle size={16} /> 举一反三 <span>{topicById[problem.topic].name}</span>
        </div>
        <div className="idea-pages">
          <button
            aria-label="上一道思考题"
            disabled={position === 0}
            onClick={() => setPosition(position - 1)}
          >
            <ChevronLeft size={16} />
          </button>
          <span>
            {position + 1} / {cases.length}
          </span>
          <button
            aria-label="下一道思考题"
            disabled={position === cases.length - 1}
            onClick={() => setPosition(position + 1)}
          >
            <ChevronRight size={16} />
          </button>
        </div>
      </div>
      <div key={item.title} className="idea-body">
        <div aria-live="polite" aria-atomic="true">
          <h3>{item.title}</h3>
          <p>{item.question}</p>
        </div>
        {item.diagram && (
          <CaseDiagram kind={item.diagram} success={answered ? correct : undefined} />
        )}
        <div className="idea-choices" role="group" aria-label={item.question}>
          {item.choices.map((choice, index) => {
            const isSelected = selected === index
            return (
              <button
                key={index}
                aria-pressed={isSelected}
                data-outcome={isSelected ? (correct ? 'right' : 'wrong') : undefined}
                onClick={() => setSelections((old) => ({ ...old, [position]: index }))}
              >
                <span>
                  {isSelected ? (
                    correct ? (
                      <Check size={15} />
                    ) : (
                      <X size={15} />
                    )
                  ) : index === 0 ? (
                    'A'
                  ) : (
                    'B'
                  )}
                </span>
                {choice}
              </button>
            )
          })}
        </div>
        <div role="status" aria-live="polite" aria-atomic="true">
          {answered && (
            <div className="idea-feedback">
              <strong data-correct={correct}>
                {correct ? '判断正确' : '再想一遍，答案是 ' + (item.answer === 0 ? 'A' : 'B')}
              </strong>
              <p>{item.explanation}</p>
              <div>
                <CornerDownRight size={16} />
                {item.principle}
              </div>
            </div>
          )}
        </div>
        {!answered && (
          <details className="idea-hint">
            <summary>
              <Lightbulb size={15} /> 给我一点思路
            </summary>
            <p>{item.principle}</p>
          </details>
        )}
        {transfer && (
          <a className="idea-transfer" href={'#/lesson/' + transfer.problem.id}>
            <div>
              <small>迁移练习 · #{transfer.problem.number}</small>
              <strong>{transfer.problem.title}</strong>
              <span>{transfer.reason}</span>
            </div>
            <ArrowRight size={18} />
          </a>
        )}
      </div>
    </section>
  )
}
