import { useId } from 'react'
import type { Challenge } from './principles'
import './case-diagram.css'

type DiagramProps = { kind: NonNullable<Challenge['diagram']>; success?: boolean }
const ink = '#5f567c'
const accent = '#6847df'
const green = '#087963'
const rust = '#ad4f1b'

export function CaseDiagram({ kind, success }: DiagramProps) {
  const link = kind === 'sublist'
  const caption = link
    ? success === undefined
      ? '原来的连接，准备反转 B 和 C'
      : success
        ? 'B 接回 D，四个节点都能走到'
        : 'B 接回 A，走进环里，再也到不了 D'
    : success === undefined
      ? '中点命中，目标是最左边的 4'
      : success
        ? '暂存 2，查左侧，找到更早的下标 1'
        : '直接返回 2，会错过下标 1'
  return (
    <figure className="case-diagram">
      <svg viewBox="0 0 352 104" aria-hidden="true">
        {link ? <Sublist success={success} /> : <FirstMatch success={success} />}
      </svg>
      <figcaption>{caption}</figcaption>
    </figure>
  )
}

function Sublist({ success }: { success?: boolean }) {
  const arrow = useId()
  const flipped = success !== undefined
  return (
    <>
      <defs>
        <marker
          id={arrow}
          orient="auto"
          refX="6"
          refY="4"
          markerWidth="8"
          markerHeight="8"
          markerUnits="userSpaceOnUse"
        >
          <path d="M0 0 7 4 0 8Z" fill={ink} />
        </marker>
      </defs>
      <rect
        x="97"
        y="22"
        width="158"
        height="60"
        rx="12"
        stroke="#b3a3f0"
        strokeDasharray="4 3"
        fill="#f1eeff"
      />
      <g fill="none" strokeWidth="2" strokeLinecap="round" markerEnd={'url(#' + arrow + ')'}>
        {flipped ? (
          <>
            <path
              className="redirect-link"
              pathLength="1"
              d="M41 29 Q41 9 63 9 H199 Q221 9 221 29"
              stroke={accent}
            />
            <path className="redirect-link" pathLength="1" d="M198 52 H154" stroke={accent} />
            <path
              key={String(success)}
              className="redirect-link"
              pathLength="1"
              d={success ? 'M131 75 Q131 95 153 95 H289 Q311 95 311 75' : 'M108 52 H64'}
              stroke={success ? green : rust}
            />
          </>
        ) : (
          <>
            <path d="M64 52 H108" stroke={ink} />
            <path d="M154 52 H198" stroke={ink} />
            <path d="M244 52 H288" stroke={ink} />
          </>
        )}
      </g>
      {['A', 'B', 'C', 'D'].map((letter, i) => {
        const movable = i === 1 || i === 2
        const lost = success === false && i === 3
        return (
          <g key={letter} transform={'translate(' + (41 + 90 * i) + ', 52)'}>
            <circle
              r="20"
              stroke={movable ? accent : '#bcb5d2'}
              strokeDasharray={lost ? '3 3' : undefined}
              fill={movable ? accent : '#fff'}
            />
            <text
              y="6"
              textAnchor="middle"
              fontWeight="650"
              fontSize="17"
              fill={movable ? 'white' : lost ? '#817b99' : ink}
            >
              {letter}
            </text>
          </g>
        )
      })}
    </>
  )
}

function FirstMatch({ success }: { success?: boolean }) {
  const answered = success !== undefined
  return (
    <>
      {answered && <rect x="10" y="22" width="132" height="57" rx="12" fill="#dcf4ec" />}
      {[1, 4, 4, 4, 9].map((value, index) => {
        const mid = index === 2
        const first = answered && index === 1
        const fill = first ? green : mid ? (success === false ? rust : accent) : '#fff'
        return (
          <g key={index} transform={'translate(' + (44 + index * 66) + ',50)'}>
            <text textAnchor="middle" y="-32" fontSize="13" fill={ink}>
              {index}
            </text>
            <rect
              x="-26"
              y="-23"
              width="52"
              height="46"
              rx="8"
              stroke={first || mid ? fill : '#d9d3ee'}
              fill={fill}
            />
            <text
              textAnchor="middle"
              y="6"
              fontWeight="650"
              fontSize="18"
              fill={first || mid ? 'white' : ink}
            >
              {value}
            </text>
          </g>
        )
      })}
      <g
        className="case-node"
        style={{ transform: 'translate(' + (answered ? 110 : 176) + 'px, 79px)' }}
        fill={answered ? green : accent}
      >
        <path d="M-5 7 0 0 5 7Z" />
        <text y="23" textAnchor="middle" fontSize="13" fontWeight="600">
          {answered ? '首个 4' : '中点'}
        </text>
      </g>
    </>
  )
}
