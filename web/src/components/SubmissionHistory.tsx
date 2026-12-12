import { useState, useEffect } from 'react'
import { request } from '../api'
import type { SubmissionSummary, JudgeResult } from '../types'
import CodeView from './CodeView'
export default function SubmissionHistory({
  problemId,
  revision,
  onResult,
  onRestore,
}: {
  problemId: string
  revision?: number
  onResult: (result: JudgeResult) => void
  onRestore: (code: string) => void
}) {
  const [items, setItems] = useState<SubmissionSummary[]>([]),
    [hasMore, setHasMore] = useState(false),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(''),
    [selected, setSelected] = useState<{ id: number; code: string; result: JudgeResult } | null>(
      null,
    ),
    [confirm, setConfirm] = useState(false)
  useEffect(() => {
    let current = true
    setBusy(true)
    void request<{ items: SubmissionSummary[]; hasMore: boolean }>(
      `/submissions?problemId=${encodeURIComponent(problemId)}&limit=20`,
    )
      .then((r) => {
        if (current) {
          setItems(r.items)
          setHasMore(r.hasMore)
          setError('')
        }
      })
      .catch((e) => {
        if (current) setError(e.message)
      })
      .finally(() => {
        if (current) setBusy(false)
      })
    return () => {
      current = false
    }
  }, [problemId, revision])
  async function more() {
    setBusy(true)
    try {
      const r = await request<{ items: SubmissionSummary[]; hasMore: boolean }>(
        `/submissions?problemId=${encodeURIComponent(problemId)}&beforeId=${items[items.length - 1].id}&limit=20`,
      )
      setItems([...items, ...r.items])
      setHasMore(r.hasMore)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="submission-history">
      <div className="history-list">
        {items.map((s) => (
          <button
            className={s.id === selected?.id ? 'selected' : ''}
            key={s.id}
            onClick={async () => {
              try {
                const sub = await request<{ id: number; code: string; result: JudgeResult }>(
                  `/submissions/${s.id}`,
                )
                setSelected(sub)
                setConfirm(false)
                onResult(sub.result)
              } catch (e) {
                setError((e as Error).message)
              }
            }}
          >
            <span className={s.status === 'accepted' ? 'healthy' : 'unhealthy'}>
              {s.status === 'accepted' ? '通过' : '未通过'}
            </span>
            <span>{new Date(s.createdAt).toLocaleString('zh-CN')}</span>
            <span>#{s.id}</span>
          </button>
        ))}
      </div>
      {!busy && !items.length && !error && <p>完成一次提交后，会在这里留下记录。</p>}
      {error && <p className="inline-error">{error}</p>}
      {busy && <p>正在读取提交记录…</p>}
      {hasMore && (
        <button className="text-link" disabled={busy} onClick={() => void more()}>
          加载更早的记录
        </button>
      )}
      {selected && (
        <div className="history-source">
          <div>
            <strong>第 {selected.id} 次提交的代码</strong>
            <button className="text-link" onClick={() => setSelected(null)}>
              收起
            </button>
          </div>
          <CodeView code={selected.code} />
          {confirm ? (
            <div className="inline-confirm">
              <span>用这份历史代码替换当前草稿？</span>
              <button onClick={() => setConfirm(false)}>取消</button>
              <button
                onClick={() => {
                  onRestore(selected.code)
                  setConfirm(false)
                }}
              >
                确认恢复
              </button>
            </div>
          ) : (
            <button className="button small" onClick={() => setConfirm(true)}>
              恢复到编辑器
            </button>
          )}
        </div>
      )}
    </div>
  )
}
