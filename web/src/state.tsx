import { createContext, useContext, useEffect, useState, useCallback, useRef } from 'react'
import type { ReactNode } from 'react'
import { api, request } from './api'
import type { ProblemSummary, Progress, SubmissionSummary } from './types'
import { SaveQueue, clearPendingText } from './persistence'
import { topics } from './topics'
type State = {
  problems: ProblemSummary[]
  progress: Record<string, Progress>
  submissions: SubmissionSummary[]
  submissionCount: number
  restore: (data: unknown) => Promise<void>
  loading: boolean
  error: string
  refresh: () => Promise<void>
  save: (
    id: string,
    patch: Partial<Progress> & { reviewRating?: string; viewed?: boolean },
  ) => Promise<void>
  toast: (message: string) => void
}
const Context = createContext<State | null>(null)
export function Provider({ children }: { children: ReactNode }) {
  const [problems, setProblems] = useState<ProblemSummary[]>([]),
    [progress, setProgress] = useState<Record<string, Progress>>({}),
    [submissions, setSubmissions] = useState<SubmissionSummary[]>([])
  const [loading, setLoading] = useState(true),
    [error, setError] = useState(''),
    [notice, setNotice] = useState('')
  const [submissionCount, setSubmissionCount] = useState(0)
  const queue = useRef(new SaveQueue())
  const refresh = useCallback(async () => {
    try {
      await queue.current.drain()
      const [p, s] = await Promise.all([api.problems(), api.progress()])
      setProblems(
        (p.problems || []).sort((a, b) =>
          a.number === 704
            ? -1
            : b.number === 704
              ? 1
              : topics.findIndex((t) => t.id === a.topic) -
                  topics.findIndex((t) => t.id === b.topic) || a.order - b.order,
        ),
      )
      setProgress(Object.fromEntries((s.items || []).map((x) => [x.problemId, x])))
      setSubmissions(s.submissions || [])
      setSubmissionCount(s.submissionCount ?? s.submissions?.length ?? 0)
      setError('')
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [])
  useEffect(() => {
    void refresh()
  }, [refresh])
  useEffect(() => {
    if (!notice) return
    const t = setTimeout(() => setNotice(''), 3500)
    return () => clearTimeout(t)
  }, [notice])
  const save = useCallback(
    (id: string, patch: Partial<Progress> & { reviewRating?: string; viewed?: boolean }) =>
      queue.current.enqueue(id, async () => {
        const p = await api.save(id, patch)
        setProgress((old) => ({ ...old, [id]: p }))
      }),
    [],
  )
  const restore = useCallback(
    async (data: unknown) => {
      await queue.current.drain()
      await request('/restore', { method: 'POST', body: JSON.stringify(data) })
      clearPendingText()
      await refresh()
    },
    [refresh],
  )
  return (
    <Context.Provider
      value={{
        problems,
        progress,
        submissions,
        submissionCount,
        restore,
        loading,
        error,
        refresh,
        save,
        toast: setNotice,
      }}
    >
      {children}
      {notice && (
        <div className="toast" role="status">
          {notice}
        </div>
      )}
    </Context.Provider>
  )
}
export function useApp() {
  const value = useContext(Context)
  if (!value) throw new Error('Missing Provider')
  return value
}
export function navigate(path: string) {
  window.location.hash = path
  window.scrollTo({ top: 0 })
}
export function useRoute() {
  const [route, setRoute] = useState(window.location.hash.slice(1) || '/')
  useEffect(() => {
    const update = () => setRoute(window.location.hash.slice(1) || '/')
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  return route
}
