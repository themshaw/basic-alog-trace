import { lazy, Suspense, useState, useEffect, useRef, useCallback } from 'react'
import { Play, Send, Check, AlertCircle, RotateCcw, ChevronDown, History } from 'lucide-react'
import { api } from '../api'
import { useApp } from '../state'
import type { Problem, JudgeResult } from '../types'
import { display } from '../animation/scene-model'
import InputPanel from './InputPanel'
import SubmissionHistory from './SubmissionHistory'
import { pendingText, stageText, clearText } from '../persistence'
const GoEditor = lazy(() => import('./GoEditor'))
const verdicts: Record<string, string> = {
  accepted: '全部通过',
  wrong_answer: '还有一个细节需要想想',
  compile_error: '代码还不能编译',
  runtime_error: '运行中遇到了问题',
  time_limit: '运行时间超出限制',
  memory_limit: '内存超出限制',
  system_error: '运行环境遇到了问题',
  output_limit: '程序输出超过限制',
}
export default function Practice({ problem }: { problem: Problem }) {
  const { progress, save, refresh, toast } = useApp()
  const [code, setCode] = useState(
      pendingText(problem.id, 'draft') ??
        (progress[problem.id]?.draftSaved
          ? progress[problem.id].draft
          : progress[problem.id]?.draft || problem.starterCode),
    ),
    [saved, setSaved] = useState(true),
    [saveError, setSaveError] = useState(''),
    [busy, setBusy] = useState<'run' | 'submit' | null>(null),
    [attempt, setAttempt] = useState<{
      result: JudgeResult
      code?: string
      input?: Record<string, unknown>
      kind: 'run' | 'submit' | 'history'
    } | null>(null),
    [error, setError] = useState(''),
    [input, setInput] = useState<Record<string, unknown> | undefined>(),
    [showInput, setShowInput] = useState(false),
    [showHistory, setShowHistory] = useState(false),
    [showReset, setShowReset] = useState(false)
  const outcome = useRef<HTMLDivElement>(null)
  const result = attempt?.result
  const stale =
    attempt && (code !== attempt.code || (attempt.kind === 'run' && attempt.input !== input))
  const latest = useRef(code),
    lastSaved = useRef(
      progress[problem.id]?.draftSaved
        ? progress[problem.id].draft
        : progress[problem.id]?.draft || problem.starterCode,
    ),
    inFlight = useRef(0),
    saveFn = useRef(save)
  saveFn.current = save
  const persistDraft = useCallback(
    async (value: string) => {
      inFlight.current++
      setSaved(false)
      try {
        await save(problem.id, { draft: value })
        lastSaved.current = value
        clearText(problem.id, 'draft', value)
        setSaved(latest.current === value)
        setSaveError('')
      } catch (e) {
        setSaveError((e as Error).message)
        throw e
      } finally {
        inFlight.current--
      }
    },
    [problem.id, save],
  )
  useEffect(() => {
    latest.current = code
    if (code === lastSaved.current && inFlight.current === 0) {
      clearText(problem.id, 'draft', code)
      setSaved(true)
      return
    }
    stageText(problem.id, 'draft', code)
    setSaved(false)
    const timer = setTimeout(() => {
      void persistDraft(code).catch(() => {})
    }, 700)
    return () => clearTimeout(timer)
  }, [code, problem.id, persistDraft])
  useEffect(
    () => () => {
      if (latest.current !== lastSaved.current || inFlight.current > 0) {
        const value = latest.current
        void saveFn
          .current(problem.id, { draft: value })
          .then(() => clearText(problem.id, 'draft', value))
          .catch(() => {})
      }
    },
    [problem.id],
  )
  async function judge(kind: 'run' | 'submit') {
    setBusy(kind)
    setAttempt(null)
    setError('')
    try {
      await persistDraft(code)
      const r = await api.judge(kind, problem.id, code, kind === 'run' ? input : undefined)
      setAttempt({ result: r, kind, code, input })
      if (kind === 'submit') await refresh()
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(null)
    }
  }
  return (
    <div className="practice-panel">
      <div className="editor-toolbar">
        <span className="language-tag">
          Go <span>1.25</span>
        </span>
        <span className="practice-status" role="status">
          {busy ? (
            busy === 'run' ? (
              '运行中…'
            ) : (
              '判题中…'
            )
          ) : result || error ? (
            <button
              onClick={() => outcome.current?.scrollIntoView({ block: 'nearest' })}
              className={stale ? 'outdated' : result?.status === 'accepted' ? 'ok' : 'needs-work'}
              title="查看测试结果"
            >
              {error
                ? '运行失败'
                : attempt?.kind === 'history'
                  ? '历史'
                  : stale
                    ? '上次结果'
                    : attempt?.kind === 'submit'
                      ? '提交'
                      : input
                        ? '自测'
                        : '样例'}
              {result && (result.total ? ' ' + result.passed + '/' + result.total : ' 未通过')}{' '}
              <ChevronDown size={14} />
            </button>
          ) : null}
        </span>
        <span className="draft-status">
          {saveError ? '草稿保存失败' : saved ? '草稿已保存' : '正在保存…'}
        </span>
        <button
          className={'icon-button ' + (showHistory ? 'active' : '')}
          title="提交历史"
          aria-label="查看提交历史"
          onClick={() => setShowHistory(!showHistory)}
        >
          <History size={16} />
        </button>
        <button
          className="icon-button"
          title="重置代码"
          aria-label="重置代码"
          onClick={() => setShowReset(true)}
        >
          <RotateCcw size={15} />
        </button>
      </div>
      {showReset && (
        <div className="inline-confirm">
          <span>恢复初始代码？当前编辑内容会被替换。</span>
          <button onClick={() => setShowReset(false)}>取消</button>
          <button
            onClick={() => {
              setCode(problem.starterCode)
              setShowReset(false)
            }}
          >
            确认重置
          </button>
        </div>
      )}
      {saveError && (
        <div className="inline-error">
          草稿尚未保存：{saveError}。
          <button className="text-link" onClick={() => void persistDraft(code).catch(() => {})}>
            重新保存
          </button>
        </div>
      )}
      {showHistory && (
        <SubmissionHistory
          problemId={problem.id}
          revision={result?.submissionId}
          onResult={(result) => {
            if (!busy) {
              setError('')
              setAttempt({ result, kind: 'history' })
            }
          }}
          onRestore={(v) => {
            stageText(problem.id, 'draft', v)
            setCode(v)
            toast('历史代码已恢复到编辑器')
          }}
        />
      )}
      <details className="editor-contract">
        <summary>函数与类型约定</summary>
        <p>
          只需完成下面的函数，不用写 package、import 或 main。可直接使用
          fmt、sort、strings、strconv、math、unicode、utf8 和 heap 标准库。
        </p>
        {problem.parameters.some((p) => p.goType.includes('ListNode')) && (
          <pre>{'type ListNode struct { Val int; Next *ListNode }'}</pre>
        )}
        {problem.parameters.some((p) => p.goType.includes('TreeNode')) && (
          <pre>{'type TreeNode struct { Val int; Left, Right *TreeNode }'}</pre>
        )}
        <p>链表用数组输入，二叉树用含 null 的层序数组输入；以左侧题目中的返回值约定为准。</p>
      </details>
      <div className="editor-container">
        <Suspense fallback={<div className="loading-state">正在打开 Go 编辑器…</div>}>
          <GoEditor
            value={code}
            onChange={(v) => {
              latest.current = v
              stageText(problem.id, 'draft', v)
              setCode(v)
            }}
          />
        </Suspense>
      </div>
      <div className="practice-actions">
        <button className="text-link" onClick={() => setShowInput(!showInput)}>
          测试输入 <ChevronDown size={14} />
        </button>
        <div>
          <button className="button" disabled={!!busy} onClick={() => void judge('run')}>
            <Play size={15} />
            {busy === 'run' ? '正在运行…' : '运行样例'}
          </button>
          <button className="button primary" disabled={!!busy} onClick={() => void judge('submit')}>
            <Send size={15} />
            {busy === 'submit' ? '正在检查…' : '提交解答'}
          </button>
        </div>
      </div>
      {showInput && (
        <InputPanel
          key={problem.id}
          problem={problem}
          input={input || problem.defaultInput}
          onApply={(v) => {
            setInput(v)
            setShowInput(false)
            toast('自定义输入已设置，点击运行样例执行')
          }}
          busy={!!busy}
        />
      )}
      {busy && (
        <div className="judge-pending">
          <span className="loading-orbit" />
          <div>
            <strong>{busy === 'submit' ? '正在检查你的解法' : '正在运行这组输入'}</strong>
            <p>在本地编译 Go 代码，并执行测试。你可以继续阅读左侧讲解。</p>
          </div>
        </div>
      )}
      {error && (
        <div ref={outcome} className="inline-error">
          {error}
        </div>
      )}
      {result && !busy && (
        <div
          ref={!error ? outcome : undefined}
          className={'judge-result ' + (result.status === 'accepted' ? 'accepted' : '')}
        >
          <div className="verdict-heading">
            {result.status === 'accepted' ? <Check size={22} /> : <AlertCircle size={22} />}
            <div>
              <h3>
                {attempt?.kind === 'history' ? '历史提交 · ' : stale ? '上次结果 · ' : ''}
                {verdicts[result.status] || result.status}
              </h3>
              <p>
                {result.passed} / {result.total} 个测试通过 ·{' '}
                {(result.durationMs / 1000).toFixed(2)} 秒
              </p>
            </div>
          </div>
          {result.compileOutput && <pre className="compiler-output">{result.compileOutput}</pre>}
          {result.error && <p className="inline-error">{result.error}</p>}
          <div className="test-results">
            {(result.cases || []).map((c, i) => (
              <details key={i} open={c.status !== 'accepted'}>
                <summary>
                  <span className={c.status === 'accepted' ? 'healthy' : 'unhealthy'}>
                    {c.status === 'accepted' ? <Check size={14} /> : <AlertCircle size={14} />}
                  </span>
                  <span>{c.name || `测试 ${i + 1}`}</span>
                  <span>{verdicts[c.status] || c.status}</span>
                </summary>
                <div className="case-detail">
                  <label>
                    输入<code>{display(c.input)}</code>
                  </label>
                  <label>
                    期望输出<code>{display(c.expected)}</code>
                  </label>
                  <label>
                    你的输出<code>{display(c.actual)}</code>
                  </label>
                  {c.error && <pre>{c.error}</pre>}
                </div>
              </details>
            ))}
          </div>
          {result.status === 'accepted' && (
            <p className="result-note">再想一想：你能解释为什么这个解法对所有有效输入都成立吗？</p>
          )}
        </div>
      )}
      {!result && !busy && (
        <div className="practice-empty">
          <span>每一次尝试，都在帮助你理解。</span>
          <p>先运行样例检查想法，再提交解答检查完整测试集。</p>
        </div>
      )}
    </div>
  )
}
