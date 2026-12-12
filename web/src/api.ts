import type {
  Problem,
  ProblemSummary,
  Progress,
  SubmissionSummary,
  TraceResult,
  JudgeResult,
} from './types'

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch('/api' + path, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  })
  const body = await response.json().catch(() => ({ error: '本地服务返回了无法读取的结果' }))
  if (!response.ok) throw new Error(body.error || `请求失败（${response.status}）`)
  return body as T
}
export const api = {
  problems: () => request<{ problems: ProblemSummary[] }>('/problems'),
  problem: (id: string) => request<Problem>(`/problems/${encodeURIComponent(id)}`),
  progress: () =>
    request<{ items: Progress[]; submissions: SubmissionSummary[]; submissionCount?: number }>(
      '/progress',
    ),
  save: (id: string, patch: Partial<Progress> & { reviewRating?: string; viewed?: boolean }) =>
    request<Progress>(`/progress/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: JSON.stringify(patch),
    }),
  trace: (id: string, input: Record<string, unknown>, signal?: AbortSignal) =>
    request<TraceResult>(`/trace/${encodeURIComponent(id)}`, {
      method: 'POST',
      body: JSON.stringify({ input }),
      signal,
    }),
  judge: (
    kind: 'run' | 'submit',
    problemId: string,
    code: string,
    input?: Record<string, unknown>,
  ) =>
    request<JudgeResult>(`/${kind}`, {
      method: 'POST',
      body: JSON.stringify({ problemId, code, ...(input ? { input } : {}) }),
    }),
  health: () => request<{ ok: boolean; docker: boolean; version: string }>('/health'),
}
