import type { TraceFrame, TraceState, TraceResult } from '../types'

export type Prediction = {
  question: string
  answer: string
  options: string[]
  reason: string
}

const fmt = (v: unknown) => (typeof v === 'string' ? v : JSON.stringify(v))
const toID = (id: unknown) => (id === '∅' || id == null ? 'nil' : String(id))

// A question always targets the immediately following recorded state.
// Never infer an algorithm from the names of its variables.
export function predictionFor(id: string, trace: TraceResult, index: number): Prediction | null {
  const { frames } = trace
  const here = frames[index],
    after = frames[index + 1]
  if (!here || !after) return null
  const current = here.state,
    next = after.state
  function ask(question: string, answer: string, others: string[], reason = after.message) {
    const alternatives = [...new Set(others)].filter((v) => v && v !== answer).slice(0, 2)
    const slot = (index * 7 + answer.length + question.length) % (alternatives.length + 1)
    alternatives.splice(slot, 0, answer)
    return { question, answer, options: alternatives, reason }
  }
  if (id === 'reverse-linked-list' && next.nodes?.length) {
    const node = current.variables?.current
    const prev = toID(current.variables?.prev)
    const active = toID(node)
    const nextNode = toID(current.edges?.find((e) => e.from === node)?.to)
    const others = [active, prev, nextNode, 'nil', ...next.nodes.map((n) => n.id)]
    if (after.message.startsWith('第一步'))
      return ask(
        '动手改向前，next 要记住谁？',
        toID(next.variables?.next),
        others,
        '顺着 ' + active + ' 的原箭头看。保存它的去向后，改写 Next 才不会丢掉剩下的链。',
      )
    if (after.message.startsWith('第二步'))
      return ask(
        '改向后，' + active + '.Next 会指向谁？',
        toID(next.edges?.find((e) => e.from === node)?.to),
        others,
        '已反转部分的头是 ' + prev + '。把当前节点接到它前面，原来的后继由 next 保管。',
      )
    if (after.message.startsWith('第三步'))
      return ask(
        '推进后，current 会到哪里？',
        toID(next.variables?.current),
        others,
        '要走的是刚才保存的 next。沿改过的 Next 走，就又回到已处理的一侧了。',
      )
    if (next.nodes.length)
      return ask(
        '最后应该返回哪个头节点？',
        toID(next.variables?.prev),
        ['nil', ...next.nodes.map((n) => n.id)],
        'current 已经走到末尾，prev 指着反转后的整条链。',
      )
  }
  if (id === 'binary-search' && next.pointers && next.array) {
    const { left, right, mid } = next.pointers
    if (next.active?.includes(mid)) {
      const others = [left, right, mid + 1, mid - 1].filter((n) => n >= 0 && n < next.array!.length)
      if (others.some((n) => n !== mid))
        return ask(
          '下一次检查的中点下标是多少？',
          String(mid),
          others.map(String),
          '闭区间 [' +
            left +
            ', ' +
            right +
            '] 的中点向下取整，得到下标 ' +
            mid +
            '，对应的值是 ' +
            next.array[mid] +
            '。',
        )
    } else if (current.pointers) {
      const { left: l, right: r } = current.pointers
      const pair = (a: number, b: number) => (a <= b ? '[' + a + ', ' + b + ']' : '空区间')
      return ask('比较之后，哪个下标区间还有可能？', pair(left, right), [
        pair(l, mid - 1),
        pair(mid + 1, r),
        pair(l, r),
      ])
    }
  }
  const numberQuestion = (label: string, value: number, old?: unknown, reason?: string) => {
    const options = [old, value + 1, value - 1, value + 2].filter((v): v is number =>
      Number.isSafeInteger(v),
    )
    return ask(label, String(value), options.map(String), reason)
  }
  if (index === frames.length - 2 && !trace.truncated) {
    const result = trace.result
    if (id === 'maximum-depth-of-binary-tree' && result === 0)
      return ask(
        '空树的深度是多少？',
        '0',
        ['1', '2'],
        '空树没有根节点，一层也没有，所以深度为 0。',
      )
    if (id === 'maximum-depth-of-binary-tree' && typeof result === 'number')
      return numberQuestion(
        '根节点会交回多少层？',
        result,
        undefined,
        '取左右子树中更大的高度，并把根节点自己这一层加回来。',
      )
    if (typeof result === 'number' && Number.isSafeInteger(result))
      return numberQuestion(
        '这组输入最终会返回什么？',
        result,
        current.result,
        id === 'binary-search'
          ? result < 0
            ? '候选区间已经为空，没有找到目标。'
            : '返回目标所在的下标，不是元素的值。'
          : after.message,
      )
    if (typeof result === 'boolean')
      return ask('最后的判断结果是什么？', String(result), ['true', 'false'])
    if (Array.isArray(result) && JSON.stringify(result).length < 55) {
      const candidates = (result.length ? [result.slice(0, -1), [...result, result[0]], []] : [])
        .map(fmt)
        .filter((x) => x.length < 65)
      if (candidates.some((c) => c !== fmt(result)))
        return ask(
          '这段 Go 代码最终返回哪个序列？',
          fmt(result),
          candidates,
          '跟着这次推演看，结果一共有 ' + result.length + ' 项。' + after.message,
        )
    }
  }
  if (id === 'maximum-depth-of-binary-tree' && typeof next.variables?.depth === 'number') {
    const { leftDepth, rightDepth, depth } = next.variables
    return numberQuestion(
      '下一棵算完的子树，根节点 ' + next.array?.[0] + ' 会交回多少层？',
      depth,
      undefined,
      '左边有 ' +
        leftDepth +
        ' 层，右边有 ' +
        rightDepth +
        ' 层。沿更深的一边走，再加当前节点这一层。',
    )
  }
  for (const [name, v] of Object.entries(next.pointers || {})) {
    const old = current.pointers?.[name]
    if (v !== old && Number.isSafeInteger(v))
      return numberQuestion('下一步，指针 ' + name + ' 的下标是多少？', v, old)
  }
  if (next.cell && next.matrix) {
    const [r, c] = next.cell
    const value = next.matrix[r]?.[c],
      old = current.matrix?.[r]?.[c]
    if (typeof value === 'number' && Number.isSafeInteger(value) && old !== value)
      return numberQuestion(
        '下一步，第 ' + r + ' 行第 ' + c + ' 列会填入什么？（从 0 开始）',
        value,
        old,
      )
  }
  for (const [key, v] of Object.entries(next.variables || {})) {
    const old = current.variables?.[key]
    if (v === old) continue
    if (typeof v === 'number' && Number.isSafeInteger(v))
      return numberQuestion('下一步，' + key + ' 的值是多少？', v, old)
    if (typeof v === 'boolean')
      return ask('下一步，' + key + ' 会是哪个值？', String(v), ['true', 'false'])
  }
  for (const key of ['queue', 'stack', 'path'] as const) {
    const items = next[key],
      old = current[key]
    if (items && old && items.length !== old.length)
      return numberQuestion(
        '下一步，' + { queue: '队列', stack: '栈', path: '路径' }[key] + '里有几个元素？',
        items.length,
        old.length,
      )
  }
  if (next.active?.length === 1 && next.array && next.array.length > 1) {
    const index = next.active[0]
    return ask(
      '下一步高亮的是哪个数组下标？',
      String(index),
      next.array.map((_, i) => String(i)),
    )
  }
  const alternatives = [frames[index + 2], here, frames[index - 1], frames[0]]
    .filter(Boolean)
    .map((f) => f.message)
  if (after.message && alternatives.some((m) => m && m !== after.message))
    return ask(
      '下一步，算法会做什么？',
      after.message,
      alternatives,
      '对照画面和这一步执行的 Go 代码，再试着复述原因。',
    )
  return null
}

export function observations(frame: TraceFrame, previous?: TraceFrame) {
  const items = (state?: TraceState): Record<string, unknown> => {
    if (!state) return {}
    const out: Record<string, unknown> = { ...state.variables, ...state.pointers }
    for (const [key, label] of [
      ['cell', '当前格'],
      ['stack', '栈'],
      ['queue', '队列'],
      ['path', '路径'],
      ['result', '当前结果'],
    ] as const)
      if (state[key] !== undefined) out[label] = state[key]
    return out
  }
  const before = items(previous?.state)
  return Object.entries(items(frame.state))
    .map(([name, value]) => {
      const changed =
        Object.prototype.hasOwnProperty.call(before, name) && fmt(before[name]) !== fmt(value)
      return { name, value, changed, old: before[name] }
    })
    .sort((a, b) => Number(b.changed) - Number(a.changed))
}
