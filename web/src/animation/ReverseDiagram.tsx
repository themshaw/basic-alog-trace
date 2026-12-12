import { useLayoutEffect, useRef, useState } from 'react'
import { ArrowRight, Check, MousePointer2, X } from 'lucide-react'
import type { TraceFrame } from '../types'
import { reverseGeometry, reverseModel } from './reverse-model'
import './reverse-diagram.css'

type Props = {
  frame: TraceFrame
  previous?: TraceFrame
  input: Record<string, unknown>
  reduced?: boolean
}

const phases = [
  ['save', '暂存'],
  ['turn', '改向'],
  ['move', '推进'],
] as const

function Arrow({
  from,
  to,
  color,
  changed,
}: {
  from: number
  to: number
  color: string
  changed: boolean
}) {
  const length = Math.abs(to - from)
  const tip = Math.min(8, length * 0.56)
  return (
    <g transform={`translate(${from},12) scale(${from < to ? 1 : -1},1)`} color={color}>
      <g className={changed ? 'rev-draw' : ''}>
        <path
          d={`M0 0 H${length - 1}`}
          stroke="currentColor"
          strokeWidth={changed ? 3 : 2.4}
          strokeLinecap="round"
        />
        <path
          d={`M${length - tip} ${-tip * 0.7} L${length} 0 L${length - tip} ${tip * 0.7}`}
          fill="none"
          stroke="currentColor"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </g>
    </g>
  )
}

export default function ReverseDiagram({ frame, previous, input, reduced }: Props) {
  const rail = useRef<HTMLDivElement>(null)
  const [viewport, setViewport] = useState(0)
  const [selected, setSelected] = useState<{ frame: TraceFrame; id: string } | null>(null)
  const model = reverseModel(frame, previous)
  const { entries, phase, current, prev, next, reversed } = model
  const slots = new Map(entries.map(({ id }, i) => [id, i]))
  const { width, box, x, compact } = reverseGeometry(
    viewport,
    entries.map((n) => n.value),
  )
  const position = (id: string | null, fallback = entries.length) =>
    x(id ? (slots.get(id) ?? fallback) : fallback)
  const focusX = position(current ?? prev)
  const inspected =
    selected?.frame === frame ? entries.find((n) => n.id === selected.id) : undefined
  const edgeGap = compact ? 3 : 6
  const amount = entries.length
  const count = amount || (Array.isArray(input.head) ? input.head.length : 0)

  useLayoutEffect(() => {
    const element = rail.current
    if (!element) return
    const measure = () => setViewport(element.clientWidth)
    measure()
    const observer = new ResizeObserver(measure)
    observer.observe(element)
    return () => observer.disconnect()
  }, [])
  useLayoutEffect(() => {
    if (!rail.current || !viewport || width <= viewport) return
    const noMotion =
      reduced ||
      document.documentElement.dataset.motion === 'reduced' ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    rail.current.scrollTo({
      left: Math.max(0, focusX - viewport / 2),
      behavior: noMotion ? 'instant' : 'smooth',
    })
  }, [focusX, viewport, width, reduced])
  const pointer = (name: 'prev' | 'current' | 'next', id: string | null) => (
    <div
      key={name + width}
      className={'rev-pointer rev-' + name}
      data-nil={!id}
      style={{ left: position(id, name === 'prev' ? -1 : amount) }}
      aria-hidden="true"
    >
      <span>{name}</span>
    </div>
  )
  return (
    <div
      className="rev-frame"
      data-reduced={reduced}
      data-compact={compact}
      role="group"
      aria-label="反转链表演示"
    >
      <span className="sr-only">
        prev 指向 {prev ?? 'nil'}，current 指向 {current ?? 'nil'}
        {model.pointerNext && '，next 指向 ' + (next ?? 'nil')}
      </span>
      <div className="rev-head">
        <div className="rev-phases">
          {phases.map(([id, text], i) => (
            <div
              key={id}
              data-current={id === phase}
              aria-current={id === phase ? 'step' : undefined}
            >
              {i > 0 && <ArrowRight size={13} aria-hidden="true" />}
              <span>
                <b>{i + 1}</b>
                {text}
              </span>
            </div>
          ))}
        </div>
        <span className="rev-count">
          {phase === 'finish' && <Check size={15} />}已反转 <b>{reversed}</b> / {count}
        </span>
      </div>
      <div
        ref={rail}
        className="rev-rail"
        tabIndex={width > viewport && amount ? 0 : undefined}
        aria-label={width > viewport && amount ? '横向滚动查看其余节点' : undefined}
      >
        {!amount ? (
          <div className="rev-empty">
            <span>prev &nbsp;·&nbsp; current</span>
            <b>nil</b>
          </div>
        ) : (
          <div className="rev-track" style={{ width }}>
            <svg className="rev-links" width={width} height="24" aria-hidden="true">
              {entries.map((node, i) => {
                const dest = node.to ? slots.get(node.to) : node.reversed ? -1 : amount
                if (dest === undefined) return null
                const dir = dest > i ? 1 : -1
                const from = x(i) + dir * (box / 2 + edgeGap)
                const to = x(dest) - dir * ((node.to ? box / 2 : compact ? 16 : 22) + edgeGap)
                const changed = current === node.id && phase === 'turn' && amount > 1
                const color =
                  inspected?.id === node.id
                    ? '#b15b0c'
                    : node.reversed
                      ? '#0b947c'
                      : current === node.id
                        ? phase === 'save'
                          ? '#db791e'
                          : '#6847df'
                        : '#89869f'
                return (
                  <Arrow
                    key={node.id + '→' + dest}
                    from={from}
                    to={to}
                    color={color}
                    changed={changed}
                  />
                )
              })}
            </svg>
            <div
              className="rev-nil"
              data-target={inspected?.to === null && inspected.reversed}
              style={{ left: x(-1) }}
            >
              nil
            </div>
            <div
              className="rev-nil"
              data-target={inspected?.to === null && !inspected.reversed}
              style={{ left: x(amount) }}
            >
              nil
            </div>
            {entries.map(({ id, value, to, reversed }, i) => {
              const role =
                id === current
                  ? 'active'
                  : reversed
                    ? 'done'
                    : model.pointerNext && id === next
                      ? 'saved'
                      : 'untouched'
              const font = Math.max(
                11,
                Math.min(compact ? 20 : 28, (box - 8) / (value.length * 0.64)),
              )
              return (
                <button
                  key={id}
                  className="rev-node"
                  type="button"
                  data-kind={role}
                  aria-label={`节点 ${id}，值 ${value}，Next 指向 ${to ?? 'nil'}`}
                  aria-pressed={inspected?.id === id}
                  data-target={inspected?.to === id}
                  style={{ left: x(i), width: box }}
                  onClick={() => setSelected(inspected?.id === id ? null : { frame, id })}
                >
                  <strong style={{ fontSize: font }}>{value}</strong>
                  <small>{id}</small>
                </button>
              )
            })}
            {pointer('prev', prev)}
            {pointer('current', current)}
            {model.pointerNext && pointer('next', next)}
          </div>
        )}
      </div>
      <div className="rev-note">
        {inspected ? (
          <button
            type="button"
            onClick={() => setSelected(null)}
            aria-label={`关闭节点 ${inspected.id} 的详情`}
          >
            <b>{inspected.id}</b>（值 {inspected.value}）的 Next 指向 <b>{inspected.to ?? 'nil'}</b>
            <X size={14} />
          </button>
        ) : (
          <span>
            {phase === 'ready' && amount > 0 && <MousePointer2 size={14} aria-hidden="true" />}
            {model.summary}
          </span>
        )}
      </div>
    </div>
  )
}
