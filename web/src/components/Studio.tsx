import { useEffect, useRef, useState } from 'react'
import type { Dispatch, SetStateAction } from 'react'
import {
  ChevronLeft,
  ChevronRight,
  Maximize2,
  Minimize2,
  Pause,
  Play,
  RotateCcw,
  SlidersHorizontal,
  X,
  Waypoints,
} from 'lucide-react'
import type { Problem, TraceResult } from '../types'
import type { Action, Playback } from '../animation/playback'
import { display, visualFrame } from '../animation/scene-model'
import AlgorithmCanvas from '../animation/AlgorithmCanvas'
import ReverseDiagram from '../animation/ReverseDiagram'
import InputPanel from './InputPanel'
import StepGuide from './StepGuide'
import '../styles/studio.css'

type Props = {
  problem: Problem
  trace: TraceResult | null
  input: Record<string, unknown>
  onInput: (v: Record<string, unknown>) => void
  loading: boolean
  error: string
  playback: Playback
  dispatch: Dispatch<Action>
  answers: Record<number, string>
  setAnswers: Dispatch<SetStateAction<Record<number, string>>>
  predict: boolean
  onPredict: (v: boolean) => void
  onPractice: () => void
}
function Controls({
  playback,
  dispatch,
  predict,
}: Pick<Props, 'playback' | 'dispatch' | 'predict'>) {
  const { total, index, speed, playing } = playback
  const percent = total > 1 ? (100 * index) / (total - 1) : 0
  return (
    <div className="studio-controls">
      <button
        className="studio-reset"
        disabled={!total}
        aria-label="重新开始"
        title="重新开始"
        onClick={() => dispatch({ type: 'reset' })}
      >
        <RotateCcw size={17} />
      </button>
      <button
        disabled={index === 0}
        aria-label="上一步"
        title="上一步（←）"
        onClick={() => dispatch({ type: 'previous' })}
      >
        <ChevronLeft size={21} />
      </button>
      {!predict && (
        <button
          className="studio-play"
          disabled={total < 2}
          aria-label={playing ? '暂停动画' : '播放动画'}
          title={playing ? '暂停动画（空格）' : '播放动画（空格）'}
          onClick={() => dispatch({ type: playing ? 'pause' : 'play' })}
        >
          {playing ? (
            <Pause size={17} fill="currentColor" />
          ) : (
            <Play size={17} fill="currentColor" />
          )}
        </button>
      )}
      <button
        className={predict ? 'studio-skip' : ''}
        disabled={index >= total - 1}
        aria-label="下一步"
        title="下一步（→）"
        onClick={() => dispatch({ type: 'next' })}
      >
        {predict ? '前进' : ''}
        <ChevronRight size={21} />
      </button>
      <div className="studio-track">
        <input
          type="range"
          min={0}
          max={Math.max(0, total - 1)}
          aria-label="动画进度"
          disabled={!total}
          value={index}
          onChange={(e) => dispatch({ type: 'seek', index: Number(e.target.value) })}
          style={{
            background: `linear-gradient(to right, var(--accent) ${percent}%, #e5e1f0 ${percent}%)`,
          }}
        />
      </div>
      <span className="studio-index">
        <b>{total ? index + 1 : 0}</b> / {total}
      </span>
      {!predict && (
        <select
          aria-label="播放速度"
          value={speed}
          onChange={(e) => dispatch({ type: 'speed', speed: Number(e.target.value) })}
        >
          {[0.5, 0.75, 1, 1.5, 2].map((v) => (
            <option key={v} value={v}>
              {v}×
            </option>
          ))}
        </select>
      )}
    </div>
  )
}
export default function Studio(props: Props) {
  const {
    problem,
    trace,
    input,
    onInput,
    loading,
    error,
    playback,
    dispatch,
    predict,
    onPredict,
    onPractice,
  } = props
  const [showInput, setShowInput] = useState(false)
  const [focus, setFocus] = useState(false)
  const area = useRef<HTMLDivElement>(null)
  const focusButton = useRef<HTMLButtonElement>(null)
  const { index, total } = playback
  const frame = trace ? visualFrame(trace.frames, index, problem.id) : undefined
  const previous = trace?.frames[index - 1]
  const reverse = problem.id === 'reverse-linked-list'
  const valid = !!trace && !!frame
  const samples = problem.sampleTests || problem.tests || []
  useEffect(() => {
    if (!focus) return
    const root = area.current!
    const before = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    const off: HTMLElement[] = []
    for (let el: HTMLElement | null = root; el && el !== document.body; el = el.parentElement) {
      for (const other of el.parentElement?.children || []) {
        if (
          other !== el &&
          other instanceof HTMLElement &&
          !other.inert &&
          !other.matches('script,style,link,.toast')
        ) {
          other.inert = true
          off.push(other)
        }
      }
    }
    const escape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setFocus(false)
        focusButton.current?.focus()
      }
    }
    window.addEventListener('keydown', escape)
    return () => {
      window.removeEventListener('keydown', escape)
      off.forEach((el) => (el.inert = false))
      document.body.style.overflow = before
    }
  }, [focus])
  function apply(v: Record<string, unknown>) {
    dispatch({ type: 'pause' })
    setShowInput(false)
    onInput({ ...v })
  }
  return (
    <div
      ref={area}
      className={'studio' + (focus ? ' is-focus' : '')}
      role={focus ? 'dialog' : undefined}
      aria-modal={focus || undefined}
      aria-label={problem.title + ' · 动画推演'}
    >
      <div className="studio-board">
        <div className="studio-tools">
          <strong>
            <Waypoints size={18} />
            {focus ? problem.title : '动画推演'}
          </strong>
          <button
            className="studio-change"
            aria-expanded={showInput}
            onClick={() => {
              dispatch({ type: 'pause' })
              setShowInput(!showInput)
            }}
          >
            {showInput ? <X size={15} /> : <SlidersHorizontal size={15} />}
            {showInput ? '收起输入' : '改变输入'}
          </button>
          <button
            ref={focusButton}
            className="studio-focus"
            aria-label={focus ? '退出专注模式' : '专注模式'}
            title={focus ? '退出专注模式（Esc）' : '专注模式'}
            onClick={() => setFocus(!focus)}
          >
            {focus ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
            <span>{focus ? '退出专注' : '专注模式'}</span>
          </button>
        </div>
        {showInput && (
          <div className="studio-input">
            <div className="studio-examples">
              {samples.slice(0, 4).map((s, i) => (
                <button key={i} disabled={loading} onClick={() => apply(s.input)}>
                  {s.name || '示例 ' + (i + 1)}
                </button>
              ))}
            </div>
            <InputPanel
              key={JSON.stringify(input)}
              problem={problem}
              input={input}
              onApply={apply}
              busy={loading}
            />
          </div>
        )}
        <div className="studio-paper">
          <div className="studio-values">
            {Object.entries(input).map(([k, v]) => (
              <code key={k} title={k + ' = ' + JSON.stringify(v)}>
                {k} = <b>{JSON.stringify(v)}</b>
              </code>
            ))}
          </div>
          <div className="animation-stage">
            {frame ? (
              reverse ? (
                <ReverseDiagram frame={frame} previous={previous} input={input} />
              ) : (
                <AlgorithmCanvas
                  frame={frame}
                  previous={previous}
                  kind={problem.visualization}
                  topic={problem.topic}
                  problemId={problem.id}
                  input={input}
                />
              )
            ) : error || (!loading && trace) ? (
              <div className="stage-overlay stage-error" role="alert">
                <strong>这组输入暂时无法演示</strong>
                <p>{error || '本次演算没有返回可播放的步骤。'}</p>
                <button className="button small" onClick={() => apply(problem.defaultInput)}>
                  恢复课程示例
                </button>
              </div>
            ) : (
              <div className="stage-overlay">
                <span className="loading-orbit" />
                <strong>正在演算这组输入…</strong>
              </div>
            )}
          </div>
          {!reverse && (
            <div className="canvas-legend">
              <span>
                <i className="comparison" />
                当前操作
              </span>
              <span>
                <i className="current" />
                指针与范围
              </span>
              <span>
                <i className="complete" />
                已确定
              </span>
              <span>
                <i className="discard" />
                已排除
              </span>
            </div>
          )}
          {valid && index === total - 1 && !trace.truncated && (
            <div className="studio-result">
              最终结果 <code>{display(trace.result)}</code>
            </div>
          )}
        </div>
        {trace?.truncated && (
          <p className="trace-warning">只展示了前 {total} 步。请缩小输入后再查看完整推演。</p>
        )}
        <Controls {...props} />
      </div>
      {valid ? (
        <StepGuide
          answers={props.answers}
          setAnswers={props.setAnswers}
          key={JSON.stringify(input)}
          problem={problem}
          trace={trace}
          index={index}
          predict={predict}
          onPredict={onPredict}
          onPractice={onPractice}
          seek={(i) => dispatch({ type: 'seek', index: i })}
        />
      ) : (
        <aside className="studio-guide pending-guide">
          <b>先想一想</b>
          <p>{problem.intuition}</p>
        </aside>
      )}
    </div>
  )
}
