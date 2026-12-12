import type { Problem, TopicId, TraceFrame, TraceState } from '../types'
import type { Cell, SceneModel } from './scene-model'
import { waterScene } from './water-scene'
import { palette } from './scene-colors'
import { explainProblem } from './scene-lessons'

export type SceneContext = {
  topic?: TopicId
  problemId?: string
  input?: Record<string, unknown>
  step?: number
  previous?: TraceFrame
}
const blue = palette.pointer,
  orange = palette.amber,
  ink = palette.ink

/** Visual meaning is opt-in. An arbitrary left/right pair is not necessarily an array interval. */
export function decorateScene(
  model: SceneModel,
  state: TraceState,
  kind: Problem['visualization'],
  width: number,
  height: number,
  context: SceneContext,
): SceneModel {
  model.shapes = []
  const label = (id: string, x: number, y: number, text: string, color = ink, size = 15) =>
    model.labels.push({ id, x, y, text, color, size })
  model.cells.forEach((c) => {
    if (c.fill === orange) c.ink = ink
    if (c.id.startsWith('arr:')) c.index = c.index === undefined ? undefined : `[${c.index}]`
  })
  if (context.problemId === 'lru-cache' && state.queue !== undefined) {
    model.labels = model.labels.filter((l) => l.id !== 'seq-name' && l.id !== 'track-title:queue')
    const queueCells = model.cells.filter(
      (c) => c.id.startsWith('sequence:') || c.id.startsWith('track:queue:'),
    )
    const y = queueCells.length ? queueCells[0].y : height * 0.43
    label(
      'lru-order',
      width / 2,
      y - 60,
      '最近使用 → 最久未使用',
      palette.accent,
      width < 480 ? 15 : 17,
    )
    if (!state.queue.length) {
      model.cells = []
      model.links = []
      model.labels = model.labels.filter((l) => l.id === 'lru-order')
      label('lru-empty', width / 2, y, '缓存为空', palette.accent, 14)
    } else {
      const first = queueCells[0],
        last = queueCells[queueCells.length - 1]
      if (first && last) {
        label('lru-mru', first.x, y + first.height / 2 + 27, '最近使用', palette.accent, 12)
        label(
          'lru-evict',
          last.x,
          y + last.height / 2 + (first === last ? 49 : 27),
          '淘汰候选',
          '#a66a14',
          12,
        )
      }
    }
  }
  explainProblem(model, state, context, width, height)
  const array = state.array || []
  if (
    context.problemId === 'max-water' &&
    array.length &&
    array.every((v) => typeof v === 'number' && v >= 0)
  ) {
    return waterScene(state, width, height)
  }
  const arr = model.cells.filter((c) => c.id.startsWith('arr:'))
  const left = state.pointers?.left,
    right = state.pointers?.right
  const bounded = Number.isInteger(left) && Number.isInteger(right)
  const binary = context.problemId === 'binary-search'
  const window = context.topic === 'sliding-window'
  if (arr.length && (binary || window)) {
    const start = bounded ? left! : 0
    const end = bounded ? right! : array.length - 1
    const selected = arr.filter((c) => {
      const i = Number(c.id.slice(4))
      return state.result === undefined && (binary || bounded) && i >= start && i <= end
    })
    const prev = context.previous?.state.pointers
    const startChange = bounded && prev?.left !== undefined ? start - prev.left : 0
    const endChange = bounded && prev?.right !== undefined ? end - prev.right : 0
    const movement = [
      startChange > 0 && `左侧移出 ${startChange} 个`,
      endChange > 0 && `右侧移入 ${endChange} 个`,
    ]
      .filter(Boolean)
      .join('  ·  ')
    const title = binary
      ? state.result !== undefined
        ? '二分查找完成'
        : bounded && !selected.length
          ? '左右边界已交错，候选区间为空'
          : selected.length < array.length
            ? `排除 ${array.length - selected.length} 个位置，还剩 ${selected.length} 个候选`
            : '比较中点，缩小候选范围'
      : state.result !== undefined
        ? '窗口扫描完成'
        : movement ||
          (bounded
            ? `窗口 [${start}, ${end}]  ·  长度 ${selected.length}`
            : '移动左右边界，观察连续区间')
    label('concept-title', width / 2, 27, title, ink, width < 480 ? 16 : 19)
    const groups = new Map<number, Cell[]>()
    selected.forEach((c) => groups.set(c.y, [...(groups.get(c.y) || []), c]))
    groups.forEach((cells, y) => {
      const first = cells[0],
        last = cells[cells.length - 1]
      model.shapes!.push({
        id: `range:${y}`,
        x: first.x - first.width / 2 - 8,
        y: y - first.height / 2 - 9,
        width: last.x - first.x + first.width + 16,
        height: first.height + 18,
        fill: 0xe8e2ff,
        stroke: blue,
        alpha: 1,
      })
      label(
        `range:${y}`,
        Math.max(70, Math.min(width - 70, (first.x + last.x) / 2)),
        y - first.height / 2 - 40,
        `${binary ? '候选区间' : '当前窗口'}  ·  ${cells.length}${groups.size > 1 ? ' 格' : ' 个'}`,
        palette.accent,
        13,
      )
    })
    if (!binary && bounded && state.result === undefined) {
      for (const cell of arr) {
        const i = Number(cell.id.slice(4))
        if (i < start || i > end) {
          cell.fill = 0xf8f7fc
          cell.stroke = 0xdad6e9
          cell.ink = palette.muted
        }
      }
    }
    if (binary && (bounded || state.result !== undefined)) {
      const low = bounded ? start : (prev?.left ?? 0)
      const high = bounded ? end : (prev?.right ?? array.length - 1)
      arr.forEach((c) => {
        const i = Number(c.id.slice(4))
        if (i < low || i > high || state.result === -1) {
          c.fill = palette.excluded
          c.stroke = palette.excludedLine
          c.ink = palette.muted
          c.excluded = true
        }
      })
    }
    if (binary) {
      const target = state.variables?.target ?? context.input?.target
      const mid = state.pointers?.mid
      if (
        target !== undefined &&
        typeof mid === 'number' &&
        array[mid] !== undefined &&
        selected.length
      ) {
        const value = array[mid]
        const symbol = value === target ? '=' : Number(value) < Number(target) ? '<' : '>'
        label(
          'comparison',
          width / 2,
          height - 25,
          `${value}  ${symbol}  ${String(target)}${symbol === '=' ? '   找到了！' : symbol === '<' ? '   目标更大，往右找 →' : '   ← 目标更小，往左找'}`,
          palette.accent,
          width < 480 ? 15 : 18,
        )
      } else if (state.result !== undefined) {
        label(
          'comparison',
          width / 2,
          height - 25,
          Number(state.result) === -1
            ? '候选已排除完，目标不在数组中'
            : `找到目标，返回下标 ${state.result}`,
          '#087d6a',
          18,
        )
        const result = arr.find((c) => c.id === `arr:${state.result}`)
        if (result) {
          result.fill = palette.done
          result.stroke = palette.doneLine
          result.ink = '#ffffff'
          result.excluded = false
        }
      } else if (bounded && !selected.length) {
        label(
          'comparison',
          width / 2,
          height - 25,
          `left = ${start}  >  right = ${end}`,
          palette.accent,
          16,
        )
      } else if (target !== undefined)
        label(
          'comparison',
          width / 2,
          height - 25,
          `寻找目标  ${String(target)}  ·  数字已从小到大排列`,
          palette.accent,
          16,
        )
    } else {
      const details = [
        'sum',
        'length',
        'best',
        'product',
        'zeros',
        'vowels',
        'missing',
        'budget',
        'gain',
        'total',
        'newCount',
      ]
        .filter((k) => state.variables?.[k] !== undefined)
        .map(
          (k) =>
            `${({ sum: '窗口和', length: '窗口长度', best: '历史最优', product: '乘积', zeros: '零的个数', vowels: '元音数', missing: '还缺', budget: '预算', gain: '挽回量', total: '累计', newCount: '新增' } as Record<string, string>)[k]} ${String(state.variables![k])}`,
        )
      label(
        'window-summary',
        width / 2,
        height - 26,
        state.result !== undefined
          ? `计算结果  ${JSON.stringify(state.result)}`
          : details.length
            ? details.slice(0, 3).join('   ·   ')
            : bounded
              ? '紫色边框内是这一步保留的元素'
              : '先找到左右边界，再观察一进一出的变化',
        palette.accent,
        14,
      )
    }
  }
  if (
    context.topic === 'two-pointers' &&
    arr.length &&
    bounded &&
    ['two-sum-sorted', 'valid-palindrome', 'reverse-string', 'three-sum'].includes(
      context.problemId || '',
    )
  ) {
    const a = arr.find((c) => c.id === `arr:${left}`),
      b = arr.find((c) => c.id === `arr:${right}`)
    if (a && b && a.y === b.y) {
      const y = a.y - a.height / 2 - 40
      model.links.push({ x1: a.x, y1: y, x2: b.x, y2: y, color: blue })
      model.links.push({
        x1: a.x,
        y1: y,
        x2: a.x,
        y2: a.y - a.height / 2 - 26,
        color: blue,
        arrow: true,
      })
      model.links.push({
        x1: b.x,
        y1: y,
        x2: b.x,
        y2: b.y - b.height / 2 - 26,
        color: blue,
        arrow: true,
      })
      const sum = state.variables?.sum,
        target = state.variables?.target
      const text =
        sum !== undefined && context.problemId === 'two-sum-sorted'
          ? `${a.label} + ${b.label} = ${sum}  ${target !== undefined ? `· 目标 ${target}` : ''}`
          : context.problemId === 'reverse-string'
            ? '交换两端，然后向中间靠拢'
            : context.problemId === 'valid-palindrome'
              ? '两个指针，比较对应字符'
              : '固定一个数，再让两端协作'
      label('pair-title', width / 2, 29, text, palette.accent, width < 480 ? 16 : 19)
      if (target !== undefined && sum !== undefined)
        label(
          'pair-decision',
          width / 2,
          height - 26,
          sum === target
            ? '和等于目标，找到这一对！'
            : Number(sum) < Number(target)
              ? '和太小：左端向右移，寻找更大的数 →'
              : '← 和太大：右端向左移，寻找更小的数',
          palette.accent,
          14,
        )
    }
  }
  if (kind === 'linked-list' && state.nodes?.length) {
    label(
      'list-title',
      width / 2,
      28,
      context.problemId === 'reverse-linked-list'
        ? '节点留在原地，改变的是 Next 的指向'
        : '沿着箭头，找到下一个节点',
      ink,
      width < 480 ? 15 : 18,
    )
    model.cells
      .filter((c) => c.id.startsWith('node:'))
      .forEach((c) => {
        c.linked = true
      })
    const names: Record<string, string> = {
      prev: 'prev · 已反转链头',
      current: 'current · 正在处理',
      next: 'next · 保留后续链',
    }
    let count = 0
    Object.entries(state.variables || {}).forEach(([key, value]) => {
      if (!(key in names)) return
      label(
        `list-legend:${key}`,
        width / 2,
        height - 66 + count * 21,
        `${names[key]}  →  ${value === null || value === 'nil' ? '∅' : String(value)}`,
        palette.accent,
        12,
      )
      count++
    })
  }
  return model
}
