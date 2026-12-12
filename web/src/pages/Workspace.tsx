import { useEffect, useReducer, useRef, useState } from 'react'
import {
  ArrowLeft,
  ArrowRight,
  ChevronRight,
  Bookmark,
  Check,
  ChevronDown,
  BookOpen,
  Brain,
  Code2,
  Clock3,
  Lightbulb,
  StickyNote,
} from 'lucide-react'
import { api } from '../api'
import {
  interviewNumbers,
  collections,
  collectionId,
  selectLessons,
  extendedNumbers,
} from '../collections'
import { navigate, useApp } from '../state'
import { difficultyNames as difficultyLabels, topicById as topicMap } from '../topics'
import type { Problem, TraceResult } from '../types'
import { initialPlayback, playbackReducer } from '../animation/playback'
import Studio from '../components/Studio'
import Principles from '../learning/TransferPractice'
import { display } from '../animation/scene-model'
import { pendingText, stageText, clearText } from '../persistence'
import Practice from '../components/Practice'

function Notes({ id }: { id: string }) {
  const { progress, save } = useApp()
  const [note, setNote] = useState(pendingText(id, 'note') ?? progress[id]?.note ?? ''),
    [status, setStatus] = useState('自动保存在本机')
  const latest = useRef(note),
    saved = useRef(progress[id]?.note || ''),
    inFlight = useRef(0),
    saveFn = useRef(save)
  saveFn.current = save
  useEffect(() => {
    latest.current = note
    if (note === saved.current && inFlight.current === 0) {
      clearText(id, 'note', note)
      setStatus(latest.current === note ? '已保存' : '正在保存…')
      return
    }
    stageText(id, 'note', note)
    setStatus('正在保存…')
    const t = setTimeout(() => {
      inFlight.current++
      void save(id, { note })
        .then(() => {
          saved.current = note
          clearText(id, 'note', note)
          setStatus(latest.current === note ? '已保存' : '正在保存…')
        })
        .catch(() => setStatus('保存失败，已保留本机副本'))
        .finally(() => {
          inFlight.current--
        })
    }, 650)
    return () => clearTimeout(t)
  }, [id, note, save])
  useEffect(
    () => () => {
      if (latest.current !== saved.current || inFlight.current > 0) {
        const value = latest.current
        void saveFn
          .current(id, { note: value })
          .then(() => clearText(id, 'note', value))
          .catch(() => {})
      }
    },
    [id],
  )
  return (
    <details className="note-panel">
      <summary>
        <StickyNote size={16} />
        用自己的话记下来<span>{status}</span>
      </summary>
      <textarea
        value={note}
        onChange={(e) => {
          latest.current = e.target.value
          stageText(id, 'note', e.target.value)
          setNote(e.target.value)
        }}
        placeholder="我用什么条件做判断？每一步必须保留什么？哪个例子最容易出错？"
        rows={5}
      />
    </details>
  )
}
function Checkpoint({ problem }: { problem: Problem }) {
  const [choice, setChoice] = useState<number | null>(null),
    [checked, setChecked] = useState(false)
  return (
    <section className="checkpoint">
      <div className="eyebrow">
        <Brain size={16} />
        停下来，想一小步
      </div>
      <h3>{problem.quiz.question}</h3>
      <div className="quiz-options">
        {problem.quiz.options.map((o, i) => (
          <button
            key={i}
            className={
              (choice === i ? 'chosen ' : '') +
              (checked && i === problem.quiz.answer ? 'correct ' : '') +
              (checked && choice === i && i !== problem.quiz.answer ? 'incorrect' : '')
            }
            onClick={() => {
              setChoice(i)
              setChecked(false)
            }}
          >
            <span>{String.fromCharCode(65 + i)}</span>
            {o}
            {checked && i === problem.quiz.answer && <Check size={17} />}
          </button>
        ))}
      </div>
      {checked ? (
        <div className="quiz-explanation">
          <strong>
            {choice === problem.quiz.answer ? '你抓住了关键。' : '接近了，我们再看一下关键。'}
          </strong>
          <p>{problem.quiz.explanation}</p>
        </div>
      ) : (
        <button
          className="button small"
          disabled={choice === null}
          onClick={() => setChecked(true)}
        >
          检查我的理解
          <ArrowRight size={14} />
        </button>
      )}
    </section>
  )
}
function Explanation({ problem }: { problem: Problem }) {
  const { progress, save, toast } = useApp()
  const p = progress[problem.id]
  return (
    <div className="lesson-reading">
      <section className="story-block" id="story">
        <div className="eyebrow">从一个熟悉的场景开始</div>
        <h2>先理解它在解决什么</h2>
        <p>{problem.story}</p>
      </section>
      <section className="lesson-section" id="task">
        <h3>这道题要做什么</h3>
        <p>{problem.description}</p>
        <div className="sample-list">
          {(problem.sampleTests || problem.tests || []).slice(0, 2).map((t, i) => (
            <div className="sample-card" key={i}>
              <span>例子 {i + 1}</span>
              <div>
                <small>输入</small>
                <code>{display(t.input)}</code>
              </div>
              <div>
                <small>输出</small>
                <code>{display(t.expected)}</code>
              </div>
            </div>
          ))}
        </div>
        <details className="constraints">
          <summary>
            输入范围与约定
            <ChevronDown size={14} />
          </summary>
          <ul>
            {problem.constraints.map((c, i) => (
              <li key={i}>{c}</li>
            ))}
          </ul>
        </details>
      </section>
      <section className="lesson-section" id="idea">
        <div className="section-kicker">01 / 找到突破口</div>
        <h3>为什么可以这样做</h3>
        <p>{problem.intuition}</p>
        <div className="invariant">
          <Lightbulb size={20} />
          <div>
            <strong>始终记住这个事实</strong>
            <p>{problem.invariant}</p>
          </div>
        </div>
      </section>
      <section className="lesson-section" id="steps">
        <div className="section-kicker">02 / 把想法拆成步骤</div>
        <h3>跟着思路，走一遍</h3>
        <div className="walkthrough">
          {problem.walkthrough.map((step, i) => (
            <div key={i}>
              <span>{String(i + 1).padStart(2, '0')}</span>
              <article>
                <h4>{step.title}</h4>
                <p>{step.text}</p>
              </article>
            </div>
          ))}
        </div>
      </section>
      <Checkpoint problem={problem} />
      <section className="lesson-section" id="cost">
        <div className="section-kicker">03 / 理解代价与边界</div>
        <h3>它为什么高效</h3>
        <div className="complexity-cards">
          <div>
            <span>时间复杂度</span>
            <strong>{problem.complexity.time}</strong>
          </div>
          <div>
            <span>额外空间</span>
            <strong>{problem.complexity.space}</strong>
          </div>
        </div>
        <p>{problem.complexity.explanation}</p>
        <h4>容易忽略的地方</h4>
        <ul className="pitfalls">
          {problem.pitfalls.map((s, i) => (
            <li key={i}>{s}</li>
          ))}
        </ul>
      </section>
      <section className="lesson-section">
        <h3>卡住的时候，打开一点提示</h3>
        {problem.hints.map((h, i) => (
          <details className="hint" key={i}>
            <summary>
              <Lightbulb size={15} />
              提示 {i + 1}
              <ChevronDown size={14} />
            </summary>
            <p>{h}</p>
          </details>
        ))}
      </section>
      <div id="transfer">
        <Principles problem={problem} />
      </div>
      <div id="notes">
        <Notes id={problem.id} />
      </div>
      <LearningRating id={problem.id} />
      <div className="reading-complete">
        <button
          className={'button ' + (p?.read ? '' : 'primary')}
          onClick={() =>
            void save(problem.id, { read: !p?.read })
              .then(() => toast(p?.read ? '已取消读完标记' : '已记下你的进步，接下来试着独立实现'))
              .catch((e) => toast(e.message))
          }
        >
          <Check size={16} />
          {p?.read ? '已读懂这篇讲解' : '我读懂了，标记完成'}
        </button>
      </div>
    </div>
  )
}
function LearningRating({ id }: { id: string }) {
  const { save, progress, toast } = useApp()
  const [busy, setBusy] = useState(false)
  const p = progress[id]
  return (
    <section className="learning-rating">
      <h3>现在，你理解到哪一步了？</h3>
      <p>诚实地记录就好，我们会安排下一次回顾。</p>
      <div>
        {(
          [
            ['learning', 'again', '还需要想想'],
            ['understood', 'good', '我能解释原理'],
            ['mastered', 'easy', '我能独立解决'],
          ] as const
        ).map(([mastery, reviewRating, label]) => (
          <button
            className={p?.mastery === mastery ? 'active' : ''}
            key={mastery}
            disabled={busy}
            onClick={async () => {
              setBusy(true)
              try {
                await save(id, { mastery, reviewRating })
                toast('已记录理解程度，并安排下一次复习')
              } catch (e) {
                toast((e as Error).message)
              } finally {
                setBusy(false)
              }
            }}
          >
            {label}
          </button>
        ))}
      </div>
      {p?.nextReviewAt && (
        <span>
          下次回顾：
          {new Date(p.nextReviewAt).toLocaleString('zh-CN', {
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
          })}
        </span>
      )}
    </section>
  )
}
export default function Workspace({ id, route = '' }: { id: string; route?: string }) {
  const from = new URLSearchParams(route.split('?')[1] || '').get('from') || ''
  const returnTo = from === '/library' || from.startsWith('/library?') ? from : ''
  const origin = new URLSearchParams(returnTo.split('?')[1] || '')
  const originCollection = collectionId(origin.get('collection'))
  const {
    problems,
    progress,
    save,
    toast,
    loading: appLoading,
    error: appError,
    refresh,
  } = useApp()
  const [problem, setProblem] = useState<Problem | null>(null),
    [error, setError] = useState(''),
    [mode, setMode] = useState<'learn' | 'animate' | 'practice'>('learn'),
    [trace, setTrace] = useState<TraceResult | null>(null),
    [traceError, setTraceError] = useState(''),
    [loading, setLoading] = useState(false),
    [input, setInput] = useState<Record<string, unknown> | null>(null)

  const [answers, setAnswers] = useState<Record<number, string>>({})
  const [playback, dispatch] = useReducer(playbackReducer, initialPlayback)
  const abort = useRef<AbortController | null>(null)
  useEffect(() => {
    let current = true
    void api
      .problem(id)
      .then((p) => {
        if (current) {
          setProblem(p)
          setInput(p.defaultInput)
        }
      })
      .catch((e) => {
        if (current) setError(e.message)
      })
    return () => {
      current = false
      abort.current?.abort()
    }
  }, [id])
  useEffect(() => {
    if (problem && !appLoading && !appError)
      void save(id, { viewed: true }).catch((e) => toast(e.message))
  }, [id, problem, appLoading, appError, save, toast])
  useEffect(() => {
    if (!problem || !input) return
    const controller = new AbortController()
    abort.current?.abort()
    abort.current = controller
    setLoading(true)
    setTraceError('')
    setTrace(null)
    dispatch({ type: 'load', total: 0 })
    void api
      .trace(problem.id, input, controller.signal)
      .then((t) => {
        if (!controller.signal.aborted) {
          setTrace(t)
          dispatch({ type: 'load', total: t.frames.length })
        }
      })
      .catch((e) => {
        if (!controller.signal.aborted) setTraceError(e.message)
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    return () => controller.abort()
  }, [problem, input])
  useEffect(() => {
    if (!playback.playing || mode !== 'learn') return
    const t = setTimeout(() => dispatch({ type: 'tick' }), 2200 / playback.speed)
    return () => clearTimeout(t)
  }, [playback.playing, playback.index, playback.speed, mode])
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (e.defaultPrevented || e.altKey || e.metaKey || e.ctrlKey) return
      const target = e.target as HTMLElement
      if (
        target.closest('input,textarea,select,summary,a,[contenteditable=true],.monaco-editor') ||
        (target.closest('button,[role=button]') &&
          (e.code === 'Space' || !target.closest('.studio'))) ||
        mode === 'practice'
      )
        return
      if (e.code === 'Space' && mode === 'learn') {
        e.preventDefault()
        dispatch({ type: playback.playing ? 'pause' : 'play' })
      } else if (e.key === 'ArrowRight') {
        e.preventDefault()
        dispatch({ type: 'next' })
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault()
        dispatch({ type: 'previous' })
      }
    }
    window.addEventListener('keydown', key)
    return () => window.removeEventListener('keydown', key)
  }, [playback.playing, mode])
  if (appError)
    return (
      <div className="page">
        <div className="empty-state">
          <h2>学习记录还没有加载成功</h2>
          <p>{appError}</p>
          <p>请先重新连接，以便安全地继续编辑你的笔记和代码。</p>
          <button className="button primary" onClick={() => void refresh()}>
            重新连接
          </button>
        </div>
      </div>
    )
  if (error)
    return (
      <div className="page">
        <div className="empty-state">
          <h2>这节课暂时打不开</h2>
          <p>{error}</p>
          <button className="button" onClick={() => navigate('/library')}>
            返回题库
          </button>
        </div>
      </div>
    )
  if (!problem || appLoading)
    return (
      <div className="page loading-state">
        <span className="loading-orbit" />
        正在准备这节课…
      </div>
    )
  const sequence = returnTo ? selectLessons(problems, progress, origin, id).filtered : problems
  const currentIndex = sequence.findIndex((x) => x.id === id)
  const topic = topicMap[problem.topic],
    p = progress[id],
    next = currentIndex < 0 ? undefined : sequence[currentIndex + 1]
  function changeMode(m: typeof mode) {
    dispatch({ type: 'pause' })
    setMode(m)
  }
  const practice = () => {
    changeMode('practice')
    window.scrollTo({ top: 0 })
  }
  return (
    <div className={'workspace mode-' + mode}>
      <div className="lesson-top">
        <button
          className="back-link"
          onClick={() => navigate(returnTo || '/library?topic=' + problem.topic)}
        >
          <ArrowLeft size={15} />
          {returnTo
            ? '返回' + (collections.find((c) => c.id === originCollection)?.name || '题库')
            : topic.name}
        </button>
        <span className="lesson-num">
          <ChevronRight size={14} />
          {extendedNumbers.includes(problem.number) ? (
            <a
              href={'https://leetcode.cn/problems/' + problem.id + '/'}
              target="_blank"
              rel="noopener noreferrer"
              title="在力扣打开原题"
            >
              LeetCode {problem.number} ↗
            </a>
          ) : (
            <>LeetCode {problem.number}</>
          )}
        </span>
        <div>
          <span className={'difficulty ' + problem.difficulty}>
            {difficultyLabels[problem.difficulty]}
          </span>
          <span className="lesson-duration">
            <Clock3 size={14} /> {problem.minutes} 分钟
          </span>
          {(interviewNumbers as readonly number[]).includes(problem.number) && (
            <a className="core-course-label" href="#/library?collection=interview">
              面试核心
            </a>
          )}
          <button
            className={'icon-button ' + (p?.bookmarked ? 'bookmarked' : '')}
            aria-label={p?.bookmarked ? '取消收藏' : '收藏这道题'}
            onClick={() =>
              void save(id, { bookmarked: !p?.bookmarked }).catch((e) => toast(e.message))
            }
          >
            <Bookmark size={17} fill={p?.bookmarked ? 'currentColor' : 'none'} />
          </button>
        </div>
      </div>
      <div className="lesson-bar">
        <div className="lesson-title">
          <h1>{problem.title}</h1>
          <p>{problem.englishTitle}</p>
        </div>
        <div className="lesson-mode" role="tablist" aria-label="学习方式">
          {(
            [
              ['learn', BookOpen, '图解原理'],
              ['animate', Brain, '预测挑战'],
              ['practice', Code2, '动手实现'],
            ] as const
          ).map(([v, Icon, label]) => (
            <button
              key={v}
              role="tab"
              aria-selected={mode === v}
              onClick={() => changeMode(v)}
              className={mode === v ? 'active' : ''}
            >
              <Icon size={16} />
              {label}
            </button>
          ))}
        </div>
      </div>
      <div className="workbench-grid">
        <div className="reading-column">
          <nav className="lesson-outline" aria-label="本课目录">
            <strong>本课目录</strong>
            {[
              ['story', '情景引入'],
              ['task', '题目与示例'],
              ['idea', '核心原理'],
              ['steps', '解题步骤'],
              ['cost', '复杂度与边界'],
              ['transfer', '举一反三'],
              ['notes', '我的笔记'],
            ].map(([target, name], i) => (
              <button
                key={target}
                onClick={() => {
                  const element = document.getElementById(target)
                  if (target === 'notes')
                    element?.querySelector('details')?.setAttribute('open', '')
                  element?.scrollIntoView({ block: 'start' })
                }}
              >
                <span>{String(i + 1).padStart(2, '0')}</span>
                {name}
              </button>
            ))}
            <button className="jump-up" onClick={() => window.scrollTo({ top: 0 })}>
              ↑ 回到动画
            </button>
          </nav>
          <Explanation problem={problem} />
        </div>
        <div className="experiment-column">
          {mode === 'practice' ? (
            <Practice key={id} problem={problem} />
          ) : (
            <Studio
              problem={problem}
              trace={trace}
              input={input || problem.defaultInput}
              answers={answers}
              setAnswers={setAnswers}
              onInput={(v) => {
                setAnswers({})
                setTrace(null)
                setTraceError('')
                dispatch({ type: 'load', total: 0 })
                setInput(v)
              }}
              loading={loading}
              error={traceError}
              playback={playback}
              dispatch={dispatch}
              predict={mode === 'animate'}
              onPredict={(v) => changeMode(v ? 'animate' : 'learn')}
              onPractice={practice}
            />
          )}
        </div>
      </div>
      <div className="lesson-bottom">
        <button className="text-link" onClick={() => navigate('/path')}>
          <ArrowLeft size={15} />
          回到学习路线
        </button>
        {next && (
          <button
            className="button"
            onClick={() =>
              navigate(
                '/lesson/' + next.id + (returnTo ? '?from=' + encodeURIComponent(returnTo) : ''),
              )
            }
          >
            下一课：{next.title}
            <ArrowRight size={15} />
          </button>
        )}
      </div>
    </div>
  )
}
