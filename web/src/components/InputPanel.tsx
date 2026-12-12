import { useState } from 'react'
import type { Problem } from '../types'
const labels: Record<string, string> = {
  nums: '数字数组',
  target: '目标值',
  s: '字符串',
  t: '目标字符串',
  root: '二叉树（层序）',
  head: '链表节点',
  grid: '网格',
  amount: '目标金额',
  coins: '硬币面额',
  n: '数量',
  k: '参数 k',
  matrix: '矩阵',
  intervals: '区间',
  heights: '高度',
  height: '高度',
  prices: '每日价格',
  word: '单词',
  text1: '第一个字符串',
  text2: '第二个字符串',
  numCourses: '课程数量',
  prerequisites: '先修关系',
}
export default function InputPanel({
  problem,
  input,
  onApply,
  busy = false,
}: {
  problem: Problem
  input: Record<string, unknown>
  onApply: (input: Record<string, unknown>) => void
  busy?: boolean
}) {
  const [values, setValues] = useState<Record<string, string>>(() =>
      Object.fromEntries(
        problem.parameters.map((p) => [p.name, JSON.stringify(input[p.name]) ?? 'null']),
      ),
    ),
    [error, setError] = useState('')
  function apply() {
    try {
      const out: Record<string, unknown> = {}
      for (const p of problem.parameters) {
        let v: unknown
        try {
          v = JSON.parse(values[p.name])
        } catch {
          if (p.goType === 'string') v = values[p.name]
          else throw new Error(`${p.name} 的格式不正确，请参考初始输入`)
        }
        out[p.name] = v
      }
      setError('')
      onApply(out)
    } catch (e) {
      setError((e as Error).message)
    }
  }
  return (
    <div className="input-panel">
      <div className="input-fields">
        {problem.parameters.map((p) => (
          <label key={p.name}>
            <span>
              {labels[p.name] || p.name}
              <code>
                {p.name} · {p.goType}
              </code>
            </span>
            <textarea
              rows={p.goType.startsWith('[][]') ? 3 : 1}
              className="text-input mono"
              value={values[p.name]}
              spellCheck={false}
              onChange={(e) => setValues({ ...values, [p.name]: e.target.value })}
            />
          </label>
        ))}
      </div>
      <div className="input-panel-footer">
        <span>使用小规模输入，更容易看清每一步。</span>
        <button
          className="button small"
          onClick={() =>
            setValues(
              Object.fromEntries(
                problem.parameters.map((p) => [
                  p.name,
                  JSON.stringify(problem.defaultInput[p.name]),
                ]),
              ),
            )
          }
        >
          恢复示例
        </button>
        <button className="button small primary" disabled={busy} onClick={apply}>
          {busy ? '正在准备…' : '应用输入'}
        </button>
      </div>
      {error && <p className="inline-error">{error}</p>}
    </div>
  )
}
