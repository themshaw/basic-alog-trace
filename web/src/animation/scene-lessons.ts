import type { TraceState } from '../types'
import type { SceneContext } from './scene-decorations'
import type { SceneModel } from './scene-model'
import { palette } from './scene-colors'

const resolved = { fill: palette.done, stroke: palette.doneLine, ink: '#ffffff' }
const reference = { fill: palette.pointer, stroke: palette.pointerLine, ink: '#ffffff' }

/** Use only information the named solution actually records, never infer from a common variable name. */
export function explainProblem(
  model: SceneModel,
  state: TraceState,
  context: SceneContext,
  width: number,
  height: number,
) {
  const { problemId, input } = context
  const vars = state.variables || {}
  const caption = (id: string, text: string, y = height - 29) =>
    model.labels.push({
      id,
      x: width / 2,
      y,
      text,
      color: palette.accent,
      size: width < 480 ? 14 : 17,
    })

  if (problemId === 'two-sum' && state.array?.length) {
    const table = Object.entries((vars.seen ?? {}) as Record<string, number>).sort(
      (a, b) => a[1] - b[1],
    )
    const found = table.find(([v]) => vars.found === true && Number(v) === vars.need)
    const result = Array.isArray(state.result) ? state.result : undefined
    for (const c of model.cells) {
      const i = Number(c.id.slice(4))
      if (result?.includes(i) || found?.[1] === i) Object.assign(c, resolved)
      else if (!state.active?.includes(i) && table.some(([, index]) => index === i))
        Object.assign(c, reference)
    }
    if (result) {
      caption(
        'two-result',
        result.length === 2
          ? `${state.array[result[0]]} + ${state.array[result[1]]} = ${input?.target}    →    下标 [${result.join(', ')}]`
          : '遍历结束，没有两张不同的券可以凑齐目标',
      )
    } else {
      const current = state.active?.[0]
      caption(
        'two-rule',
        vars.need !== undefined
          ? `${input?.target} − (${vars.value}) = ${vars.need}   ·   ${found ? '命中下标 ' + found[1] : '表中未找到'}`
          : current !== undefined
            ? `记录 ${state.array[current]} 对应的下标 ${current}`
            : `目标和 ${input?.target}   ·   每个位置只能用一次`,
        35,
      )
      // Keep the matched key in view even when it is far from the newest entry.
      const tail = table.slice(width < 480 ? -2 : -5)
      const entries = found && !tail.includes(found) ? [found, ...tail.slice(1)] : tail
      caption(
        'two-seen',
        !entries.length
          ? '哈希表为空，先查找再记录'
          : `值 → 下标    ${entries.length < table.length ? '…  ' : ''}${entries.map(([k, v]) => k + ' → ' + v).join('    ')}`,
      )
    }
  }

  if (problemId === 'longest-common-subsequence' && state.matrix?.length) {
    const a = String(input?.text1 ?? ''),
      b = String(input?.text2 ?? '')
    for (const label of model.labels) {
      const m = /^(row|col)(\d+)$/.exec(label.id)
      if (!m) continue
      const i = Number(m[2])
      label.text = i === 0 ? '∅' : ((m[1] === 'row' ? a : b)[i - 1] ?? label.text)
      label.size = 14
      if (i === state.cell?.[m[1] === 'row' ? 0 : 1]) label.color = palette.accent
    }
    const title = model.labels.find((l) => l.id === 'matrix-label')
    if (!title) return
    if (state.result !== undefined) {
      title.text = '两个完整前缀的答案为 ' + state.result
      Object.assign(model.cells[model.cells.length - 1], resolved)
    } else if (state.cell) {
      const [i, j] = state.cell
      if (i < 1 || j < 1) return
      const left = state.matrix[i][j - 1],
        up = state.matrix[i - 1][j],
        diagonal = state.matrix[i - 1][j - 1]
      const equal = vars.leftCharacter === vars.rightCharacter
      const sources = equal
        ? [`matrix:${i - 1}:${j - 1}`]
        : [`matrix:${i - 1}:${j}`, `matrix:${i}:${j - 1}`]
      for (const c of model.cells) if (sources.includes(c.id)) Object.assign(c, reference)
      title.text = equal
        ? `${a[i - 1]} = ${b[j - 1]}    左上 ${diagonal} + 1 = ${state.matrix[i][j]}`
        : `${a[i - 1]} ≠ ${b[j - 1]}    max(上 ${up}, 左 ${left}) = ${state.matrix[i][j]}`
    }
    title.color = palette.accent
    title.size = width < 480 ? 14 : 17
  }
  if (problemId === 'maximum-subarray' && state.array?.length && state.active?.length) {
    const end = vars['以这里结尾'],
      best = vars['全局最优']
    const i = state.active[0]
    const prev =
      context.previous?.state.variables?.['以这里结尾'] ?? (i === 1 ? state.array[0] : undefined)
    if (prev !== undefined)
      caption('ending', `max(${state.array[i]}, ${prev} + (${state.array[i]})) = ${end}`, 38)
    caption('running-best', `必须在这里结束  ${end}     ·     全局最优  ${best}`)
  }
}
