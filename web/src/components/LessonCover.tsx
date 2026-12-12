import { useId } from 'react'
import type { ProblemSummary } from '../types'
import previews from './lesson-previews.json'

type Label = string | number
type Preview =
  | { kind: 'tree'; values: (Label | null)[]; focus: number }
  | { kind: 'chain'; rows: Label[][]; cycle?: number; active?: number[] }
  | {
      kind: 'network'
      values: Label[]
      edges: number[][]
      focus: number
      directed: boolean
      colors?: ('red' | 'blue')[]
    }
  | { kind: 'matrix'; rows: Label[][]; cell?: number[] }
  | { kind: 'tiles' | 'bars'; values: Label[]; active?: number[]; badge?: string }
type Point = [number, number]

const covers = previews as Record<string, Preview & { description: string }>

export function lessonDescription(problem: ProblemSummary): string {
  return covers[problem.id]?.description || problem.englishTitle
}
const inks = [
  ['#eeeaff', '#5540ae', '#6847df', '#c7b7ff'],
  ['#def6ee', '#126b62', '#0b947c', '#95e4cd'],
  ['#fff0db', '#994a23', '#de7334', '#ffc57d'],
  ['#e1efff', '#25558c', '#427dd2', '#9ccaff'],
  ['#ffe7ec', '#983f60', '#cb557c', '#f8aac3'],
]
const treePositions: Point[] = [
  [200, 30],
  [132, 84],
  [268, 84],
  [94, 135],
  [170, 135],
  [230, 135],
  [306, 135],
]

/** Each illustration uses a bounded excerpt. No lesson or trace request is made by the grid. */
export default function LessonCover({ problem }: { problem: ProblemSummary }) {
  const id = useId().replace(/:/g, '')
  const item: Preview = covers[problem.id] ?? { kind: 'tiles', values: ['#' + problem.number] }
  const [paper, line, accent, light] =
    inks[problem.number === 104 ? 2 : problem.number % inks.length]
  const marker = 'url(#' + id + 'arrow)'
  function sparkle(x: number, y: number, size: number) {
    return (
      <path
        transform={`translate(${x},${y}) scale(${size})`}
        d="M0 -1Q0 0 1 0Q0 0 0 1Q0 0 -1 0Q0 0 0 -1"
        stroke={accent}
        strokeWidth=".22"
        fill={accent}
      />
    )
  }
  function label(value: Label, width: number, size: number, chosen: boolean) {
    const units = Array.from(String(value)).reduce(
      (n, c) => n + (/[^\x00-\x7f]/.test(c) ? 1.04 : 0.66),
      0,
    )
    const fontSize = Math.min(size, width / Math.max(1, units))
    return (
      <text fontSize={fontSize} y={fontSize * 0.34} fill={chosen ? 'white' : line}>
        {value}
      </text>
    )
  }
  function node(value: Label, [x, y]: Point, radius: number, i: number, chosen: boolean) {
    return (
      <g key={i} transform={`translate(${x},${y})`}>
        <circle r={radius} cy="4" fill={line} />
        <circle r={radius} fill={chosen ? accent : '#fffdf9'} stroke={line} strokeWidth="2.3" />
        {label(value, radius * 1.72, radius * 0.96, chosen)}
      </g>
    )
  }
  function pointer(x: number, y: number) {
    // The upper-left corner is reserved for the topic label on the home page.
    const d = x < 105 && y < 50 ? `M${x + 72} ${y - 21}q-45 0 -68 21` : `M${x} ${y - 21}v21`
    return <path d={d} fill="none" stroke={line} strokeWidth="3" markerEnd={marker} />
  }
  function diagram() {
    if (item.kind === 'tree' || item.kind === 'network') {
      const { values, focus } = item
      const tree = item.kind === 'tree'
      const directed = !tree && item.directed
      const radius = tree ? 18 : values.length > 6 ? 17 : 21
      const diamond =
        !tree && values.length === 4 && item.edges.some(([a, b]) => a === 0 && b === 2)
      const points = tree
        ? treePositions
        : values.map((_, i): Point => {
            const angle = (2 * Math.PI * (diamond ? [0, 1, 3, 2][i] : i)) / values.length
            return [200 + 106 * Math.sin(angle), 86 - 52 * Math.cos(angle)]
          })
      const edges = tree ? values.slice(1).map((_, i) => [Math.floor(i / 2), i + 1]) : item.edges
      return (
        <>
          {edges.map(([a, b], i) => {
            if (values[b] === null) return null
            const [x1, y1] = points[a]
            const [x2, y2] = points[b]
            const offset = directed ? (radius + 6) / Math.hypot(x2 - x1, y2 - y1) : 0
            const color = tree ? undefined : item.colors?.[i]
            return (
              <line
                key={i}
                x1={x1}
                y1={y1}
                x2={x2 + (x1 - x2) * offset}
                y2={y2 + (y1 - y2) * offset}
                markerEnd={directed ? marker : undefined}
                stroke={
                  color === 'red'
                    ? '#c0324f'
                    : color === 'blue'
                      ? '#2858bd'
                      : a === focus || b === focus
                        ? accent
                        : line
                }
                strokeWidth={color ? 4 : directed ? 2.5 : a === focus || b === focus ? 4 : 2.8}
              />
            )
          })}
          {values.map(
            (value, i) => value !== null && node(value, points[i], radius, i, i === focus),
          )}
        </>
      )
    }
    if (item.kind === 'chain') {
      const count = item.rows.length
      const active = item.active ?? [0]
      const radius = count === 3 ? 16 : count === 2 || item.rows[0].length > 5 ? 20 : 23
      return (
        <g transform={count === 1 ? 'rotate(-6 200 87)' : ''}>
          {item.rows.map((row, j) => {
            const step = Math.min(84, 300 / Math.max(1, row.length - 1))
            const start = 200 - (step * (row.length - 1)) / 2
            const end = 400 - start
            const y = 85 + (j - (count - 1) / 2) * (count === 2 ? 66 : 49)
            return (
              <g key={j}>
                {row.slice(1).map((_, i) => (
                  <path
                    key={i}
                    d={`M${start + i * step + radius + 3} ${y}h${step - radius * 2 - 7}`}
                    stroke={line}
                    strokeWidth="2.5"
                    markerEnd={marker}
                  />
                ))}
                {item.cycle !== undefined && item.cycle >= 0 && (
                  <path
                    d={`M${end} ${y + radius + 7}q0 26 -26 26H${start + item.cycle * step + 26}q-26 0 -26 -26`}
                    stroke={line}
                    strokeWidth="2.6"
                    markerEnd={marker}
                    fill="none"
                  />
                )}
                {row.map((value, i) =>
                  node(value, [start + i * step, y], radius, i, active.includes(i)),
                )}
                {count === 1 && pointer(start + step * active[0], y - radius - 7)}
              </g>
            )
          })}
        </g>
      )
    }
    if (item.kind === 'matrix') {
      const { rows, cell } = item
      const columns = Math.max(...rows.map((r) => r.length))
      const size = Math.min(51, 144 / rows.length, 297 / columns)
      const w = Math.min(58, size * 1.28)
      return (
        <g transform="rotate(-4 200 87)">
          {rows.map((row, i) =>
            row.map((value, j) => {
              const chosen = cell ? cell[0] === i && cell[1] === j : i === 0 && j === 0
              const tint = value === 1 || value === '1'
              return (
                <g
                  key={i + '-' + j}
                  transform={`translate(${200 + w * (j - (row.length - 1) / 2)},${85 + size * (i - (rows.length - 1) / 2)})`}
                >
                  <rect
                    x={-w / 2 + 2}
                    y={-size / 2 + 4}
                    width={w - 4}
                    height={size - 4}
                    rx="6"
                    fill={line}
                  />
                  <rect
                    x={-w / 2 + 2}
                    y={-size / 2 + 2}
                    width={w - 4}
                    height={size - 4}
                    rx="6"
                    fill={chosen ? accent : tint ? light : '#fffdf9'}
                    stroke={line}
                    strokeWidth="1.7"
                  />
                  {label(value, w - 10, size * 0.49, chosen)}
                </g>
              )
            }),
          )}
        </g>
      )
    }
    const { values, active = [], badge } = item
    const bars = item.kind === 'bars'
    const max = Math.max(1, ...values.map((v) => Number(v) || 0))
    const step = Math.min(
      330 / values.length,
      Math.max(55, Math.max(...values.map((v) => String(v).length)) * 12 + 28),
    )
    const focus = active[0] ?? 0
    const x = (i: number) => 200 + step * (i - (values.length - 1) / 2)
    return (
      <g transform={bars ? '' : 'rotate(-4 200 86)'}>
        {bars && (
          <path
            d={`M${x(0) - step / 2 - 5} 136H${x(values.length - 1) + step / 2 + 5}`}
            stroke={line}
            strokeWidth="2.4"
          />
        )}
        {values.map((value, i) => {
          const chosen = i === focus || active.includes(i)
          const h = bars ? 28 + (70 * (Number(value) || 0)) / max : 46
          const y = bars ? 132 - h / 2 : chosen ? 73 : 87
          const width = step - 8
          return (
            <g key={i} transform={`translate(${x(i)},${y})`}>
              <rect
                x={-width / 2}
                y={-h / 2 + 4}
                width={width}
                height={h}
                rx="8"
                fill={chosen ? line : light}
                stroke={line}
                strokeWidth="2.2"
              />
              <rect
                x={-width / 2}
                y={-h / 2}
                width={width}
                height={h}
                rx="8"
                fill={chosen ? accent : bars ? light : '#fffdf9'}
                stroke={line}
                strokeWidth="2.2"
              />
              {label(value, width - 8, bars ? 16 : 21, chosen)}
            </g>
          )
        })}
        {!bars && pointer(x(focus), 43)}
        {!bars &&
          (badge ? (
            <text x="200" y="144" fill={line} fontSize="16" fontFamily="ui-monospace,monospace">
              {badge}
            </text>
          ) : (
            <path
              d={`M${x(0) - step * 0.25} 124q0 11 11 11H${x(values.length - 1) + step * 0.25 - 11}q11 0 11 -11`}
              stroke={line}
              fill="none"
              strokeWidth="2.5"
              strokeDasharray="4 6"
            />
          ))}
      </g>
    )
  }
  return (
    <svg
      className="algorithm-artwork lesson-cover"
      viewBox="0 0 400 174"
      aria-hidden="true"
      textAnchor="middle"
      fontFamily="ui-rounded,Arial,sans-serif"
      fontWeight="700"
      strokeLinecap="round"
    >
      <defs>
        <pattern id={id} patternUnits="userSpaceOnUse" width="15" height="15">
          <circle cx="2" cy="2" r=".85" fill={line} opacity=".17" />
        </pattern>
        <marker
          id={id + 'arrow'}
          viewBox="0 0 10 10"
          markerWidth="4"
          markerHeight="4"
          refX="8.5"
          refY="5"
          orient="auto"
        >
          <path
            d="M0 0L10 5L0 10Z"
            fill={item.kind === 'network' && item.colors ? 'context-stroke' : line}
          />
        </marker>
      </defs>
      <rect width="400" height="174" fill={paper} />
      <rect width="400" height="174" fill={'url(#' + id + ')'} />
      {sparkle(364, 25, 7)}
      {sparkle(342, 34, 3.5)}
      {sparkle(29, 145, 5)}
      {diagram()}
    </svg>
  )
}
