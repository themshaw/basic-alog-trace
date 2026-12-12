import { useEffect, useRef, useState } from 'react'
import type { Dispatch, SetStateAction } from 'react'
import {
  ArrowRight,
  Brain,
  Check,
  ChevronRight,
  Code2,
  Footprints,
  ListOrdered,
  RotateCcw,
  X,
} from 'lucide-react'
import { display } from '../animation/scene-model'
import { observations, predictionFor } from '../animation/prediction'
import type { TraceFrame, TraceResult, Problem } from '../types'
import CodeView from './CodeView'

type GuideProps = {
  problem: Problem
  trace: TraceResult
  index: number
  seek: (i: number) => void
  answers: Record<number, string>
  setAnswers: Dispatch<SetStateAction<Record<number, string>>>
  predict: boolean
  onPredict: (v: boolean) => void
  onPractice: () => void
}

function RouteSteps({ trace, index, seek }: Pick<GuideProps, 'trace' | 'index' | 'seek'>) {
  const active = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    const row = active.current
    if (row?.parentElement) {
      const list = row.parentElement
      if (
        row.offsetTop < list.scrollTop ||
        row.offsetTop + row.offsetHeight > list.scrollTop + list.clientHeight
      )
        list.scrollTop = Math.max(0, row.offsetTop - list.clientHeight / 3)
    }
  }, [index])
  return (
    <div className="studio-steps" aria-label="全部动画步骤">
      {trace.frames.map((f, i) => (
        <button
          key={i}
          onClick={() => seek(i)}
          ref={i === index ? active : undefined}
          aria-current={i === index ? 'step' : undefined}
        >
          <span>{String(i + 1).padStart(2, '0')}</span>
          <span>{f.message}</span>
        </button>
      ))}
    </div>
  )
}

function Forecast({
  problem,
  trace,
  index,
  seek,
  onPredict,
  onPractice,
  answers,
  setAnswers,
}: GuideProps) {
  const question = predictionFor(problem.id, trace, index)
  const choice = answers[index],
    attempted = choice !== undefined
  const feedback = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const reason = feedback.current
    const panel = reason?.closest('.guide-area')
    if (!reason || !panel || panel.scrollHeight <= panel.clientHeight) return
    const overflow = reason.getBoundingClientRect().bottom - panel.getBoundingClientRect().bottom
    if (overflow > 0)
      panel.scrollTop += Math.min(
        overflow + 16,
        reason.getBoundingClientRect().top - panel.getBoundingClientRect().top,
      )
  }, [choice, index])
  const last = index === trace.frames.length - 1
  const entries = Object.entries(answers)
  const mistakes = entries.filter(
    ([key, value]) => predictionFor(problem.id, trace, Number(key))?.answer !== value,
  )
  const count = entries.length
  const replay = () => {
    setAnswers({})
    seek(0)
  }
  return (
    <div className="studio-forecast">
      <div className="forecast-head">
        <Brain size={18} />
        预测下一步{' '}
        <span>
          答对 {count - mistakes.length} / {count}
        </span>
      </div>
      {last ? (
        <div className="forecast-finish">
          <h3>{trace.truncated ? '已到演示截断处' : count ? '这一轮推演结束' : '已到最后一步'}</h3>
          <p>
            {mistakes.length
              ? '回到判断出错的地方，再看一次条件是怎样改变的。'
              : count
                ? '试着合上讲解，把刚才做的判断写成代码。'
                : '从头开始，在画面变化之前先作出判断。'}
          </p>
          {mistakes.length > 0 && (
            <button
              className="button primary"
              onClick={() => {
                setAnswers(Object.fromEntries(entries.filter(([key]) => key !== mistakes[0][0])))
                seek(Number(mistakes[0][0]))
              }}
            >
              重做第 {Number(mistakes[0][0]) + 1} 步 <RotateCcw size={15} />
            </button>
          )}
          {count > 0 && !mistakes.length && (
            <button className="button primary" onClick={onPractice}>
              动手实现 <ArrowRight size={15} />
            </button>
          )}
          <button className="button" onClick={replay}>
            从头预测
          </button>
        </div>
      ) : question ? (
        <>
          <h3>{question.question}</h3>
          <div className="forecast-choices">
            {question.options.map((v, i) => {
              const right = attempted && v === question.answer
              const wrong = attempted && choice === v && !right
              return (
                <button
                  key={v}
                  disabled={attempted}
                  data-verdict={right ? 'right' : wrong ? 'wrong' : undefined}
                  onClick={() => setAnswers((old) => ({ ...old, [index]: v }))}
                >
                  <b>{String.fromCharCode(i + 65)}</b>
                  <span>{v}</span>
                  {right ? <Check size={16} /> : wrong ? <X size={16} /> : null}
                </button>
              )
            })}
          </div>
          {attempted ? (
            <div ref={feedback} className="forecast-reason" role="status">
              <strong>{choice === question.answer ? '判断正确' : '再看一下这个条件'}</strong>
              <p>{question.reason}</p>
              <button onClick={() => seek(index + 1)} className="button primary small">
                看下一步 <ArrowRight size={14} />
              </button>
            </div>
          ) : (
            <p>选一个答案，再用动画验证你的判断。</p>
          )}
        </>
      ) : (
        <>
          <h3>下一步会发生什么？</h3>
          <p>先说出自己的判断，再前进一步，观察变化。</p>
          <button className="button" onClick={() => seek(index + 1)}>
            观察下一步 <ChevronRight size={15} />
          </button>
        </>
      )}
      <button className="forecast-back" onClick={() => onPredict(false)}>
        回到步骤讲解
      </button>
    </div>
  )
}

// Trace callbacks follow the operation. An immediately preceding closing
// brace is a snapshot boundary, not an executable instruction.
export function instructionLine(trace: TraceResult, frame: TraceFrame) {
  const lines = trace.code.split('\n')
  const line = frame.line
  const value = lines[line - 1]?.trim()
  if (
    frame.index === trace.frames.length - 1 &&
    !trace.truncated &&
    lines[line]?.trim().startsWith('return ')
  )
    return line + 1
  if (value === '}' && lines[line]?.trim().startsWith('return ')) return line + 1
  return line
}

function StepText({
  problem,
  frame,
  previous,
  trace,
  onPredict,
  onPractice,
}: Pick<GuideProps, 'problem' | 'trace' | 'onPredict' | 'onPractice'> & {
  frame: TraceFrame
  previous?: TraceFrame
}) {
  const last = frame.index === trace.frames.length - 1
  const items = observations(frame, previous).filter(
    (item) => item.name !== '当前结果' || !((last && !trace.truncated) || problem.number === 206),
  )
  const first = frame.index === 0
  const line = instructionLine(trace, frame)
  const source = trace.code.split('\n')[line - 1]?.trim()
  const reverse = problem.id === 'reverse-linked-list'
  const readable = (v: unknown) => (reverse && v === '∅' ? 'nil' : display(v))
  const firstHint = reverse
    ? '从头节点出发，先记住通往下一个节点的路，再把箭头反过来。'
    : problem.intuition
  const phase = reverse
    ? ({ 第一步: '暂存后继', 第二步: '反转连接', 第三步: '推进指针' } as Record<string, string>)[
        frame.message.split('：')[0]
      ]
    : undefined
  const title = last
    ? trace.truncated
      ? '演示已截断'
      : '得到结果'
    : first
      ? '从输入出发'
      : frame.message.split(/[：:，。；]/)[0]
  const hasTitle = title.length > 1 && title.length <= 14 && frame.message !== title
  return (
    <div className="guide-text">
      <div className="guide-heading">
        <span>第 {String(frame.index + 1).padStart(2, '0')} 步</span>
        <h3>{phase || (first || last || hasTitle ? title : '观察变化')}</h3>
      </div>
      {first && !last && (
        <p className="guide-goal">
          <b>目标</b>
          {problem.description.split('\n')[0]}
        </p>
      )}
      <p aria-live="polite">
        {first && !last
          ? firstHint
          : hasTitle && !last
            ? frame.message.slice(title.length + 1)
            : frame.message}
      </p>
      {last && !trace.truncated && (
        <div className="guide-output">
          输出 <code>{display(trace.result)}</code>
        </div>
      )}
      {source && (
        <div className="guide-line">
          <span>L{line}</span>
          <code>{source}</code>
        </div>
      )}
      {items.length > 0 && (
        <div className="guide-vars">
          {items.map(({ name, value, changed, old }) => (
            <div key={name} data-change={changed}>
              <span>{name}</span>
              <code>
                {changed && (
                  <>
                    <s>{readable(old)}</s>
                    <ArrowRight size={13} />
                  </>
                )}
                <b>{readable(value)}</b>
              </code>
            </div>
          ))}
        </div>
      )}
      {!items.length && !last && (
        <div className="guide-idea">
          <b>始终成立</b>
          {problem.invariant}
        </div>
      )}
      <details className="guide-raw">
        <summary>查看完整状态</summary>
        <pre>{JSON.stringify(frame.state, null, 2)}</pre>
      </details>
      <button className="guide-challenge" onClick={() => (last ? onPractice() : onPredict(true))}>
        {last ? <Code2 size={17} /> : <Brain size={17} />}
        {last ? '动手实现' : '预测下一步'}
        <ArrowRight size={16} />
      </button>
    </div>
  )
}

export default function StepGuide(props: GuideProps) {
  const [side, setSide] = useState<'explain' | 'code' | 'steps'>('explain')
  const { trace, index, predict } = props,
    frame = trace.frames[index]
  const area = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (area.current) area.current.scrollTop = 0
  }, [index, predict, side])
  useEffect(() => {
    if (predict) setSide('explain')
  }, [predict])
  return (
    <aside className="studio-guide" aria-label="推演助手">
      {!predict && (
        <div className="guide-tabs">
          {(
            [
              ['explain', '步骤讲解', Footprints],
              ['code', 'Go 代码', Code2],
              ['steps', '全部步骤', ListOrdered],
            ] as const
          ).map(([id, label, Icon]) => (
            <button key={id} aria-pressed={side === id} onClick={() => setSide(id)}>
              <Icon size={16} />
              {label}
            </button>
          ))}
        </div>
      )}
      <div className="guide-area" ref={area}>
        {predict ? (
          <Forecast {...props} />
        ) : side === 'steps' ? (
          <RouteSteps {...props} />
        ) : side === 'code' ? (
          <CodeView code={trace.code} line={instructionLine(trace, frame)} />
        ) : (
          <StepText {...props} frame={frame} previous={trace.frames[index - 1]} />
        )}
      </div>
    </aside>
  )
}
