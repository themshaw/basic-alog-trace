import { palette } from './scene-colors'
import type { TraceState } from '../types'
import type { SceneModel } from './scene-model'
const blue = 0x319bf3,
  barColor = 0x9383df,
  orange = palette.amber
const ink = palette.ink

/** The water is bounded by the two selected walls, not by a decorative bar chart. */
export function waterScene(state: TraceState, width: number, height: number): SceneModel {
  const values = state.array!.map(Number),
    max = Math.max(1, ...values)
  const n = values.length,
    step = (width - 96) / Math.max(1, n),
    bar = Math.min(24, step * 0.42)
  const floor = height - 95,
    chartHeight = Math.max(85, height - 205)
  const left = state.pointers?.left,
    right = state.pointers?.right
  const point = (i: number) => 48 + step * (i + 0.5)
  const model: SceneModel = { cells: [], links: [], labels: [], shapes: [] }
  const label = (id: string, x: number, y: number, text: string, color = ink, size = 14) =>
    model.labels.push({ id, x, y, text, color, size })
  label(
    'water-title',
    width / 2,
    26,
    width < 480 ? '较矮的墙，决定水的高度' : '容器能装多少水，由较矮的那一边决定',
    ink,
    width < 480 ? 15 : 18,
  )
  if (left !== undefined && right !== undefined && left >= 0 && right < n && left < right) {
    const waterHeight = (Math.min(values[left], values[right]) / max) * chartHeight
    model.shapes!.push({
      id: 'water',
      x: point(left),
      y: floor - waterHeight,
      width: point(right) - point(left),
      height: waterHeight,
      fill: 0x71c7ff,
      alpha: 0.55,
      stroke: blue,
    })
    model.links.push({
      x1: point(left),
      y1: floor - waterHeight,
      x2: point(right),
      y2: floor - waterHeight,
      color: blue,
    })
    label(
      'water-area',
      width / 2,
      57,
      `${values[left] <= values[right] ? values[left] : values[right]} × ${right - left} = ${Math.min(values[left], values[right]) * (right - left)}`,
      '#17639a',
      step < 24 ? 12 : 17,
    )
    label(
      'water-bottom',
      width / 2,
      height - 12,
      width < 480
        ? `短板 ${Math.min(values[left], values[right])} × 宽 ${right - left} · 尝试移动短板`
        : `短板高度 ${Math.min(values[left], values[right])}  ×  两端距离 ${right - left}  ·  移动短板才可能更好`,
      '#17639a',
      width < 480 ? 11 : 14,
    )
  } else
    label(
      'water-bottom',
      width / 2,
      height - 25,
      state.result !== undefined
        ? `最大容量：${String(state.result)}`
        : '选取左右两堵墙，蓝色区域就是水的容量',
      '#17639a',
      14,
    )
  values.forEach((v, i) => {
    const selected = i === left || i === right,
      h = Math.max(2, (v / max) * chartHeight)
    model.cells.push({
      id: `water:${i}`,
      x: point(i),
      y: floor - h / 2,
      width: bar,
      height: h,
      label: '',
      fill: selected ? orange : barColor,
      stroke: selected ? palette.amberLine : palette.pointer,
      ink,
    })
    label(`value:${i}`, point(i), floor - h - 13, String(v), palette.ink, Math.min(14, step * 0.62))
    label(`index:${i}`, point(i), floor + 17, String(i), palette.muted, 11)
    if (selected) {
      const pointerY = floor + (i === left ? 36 : 53)
      label(`pointer:${i}`, point(i), pointerY, i === left ? 'left' : 'right', palette.accent, 12)
      model.links.push({
        x1: point(i),
        y1: pointerY - 10,
        x2: point(i),
        y2: floor + 25,
        color: blue,
        arrow: true,
      })
    }
  })
  model.links.push({ x1: 36, y1: floor, x2: width - 36, y2: floor, color: 0xb8c8d4 })
  return model
}
