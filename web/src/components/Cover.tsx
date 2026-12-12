import { useId } from 'react'

// Small editorial diagrams. The lesson itself is always drawn from the execution trace.
export default function Cover({ number }: { number: number }) {
  const id = useId().replace(/:/g, '')
  const [paper, line, mid, light] =
    number === 704
      ? ['#ede9ff', '#5941b9', '#896bea', '#c9bcfb']
      : number === 206
        ? ['#dcf5ee', '#126b67', '#22ae96', '#98e3cb']
        : ['#fff0db', '#a35331', '#ec8f41', '#ffd493']
  const star = (x: number, y: number, r: number) => (
    <path
      transform={`translate(${x},${y}) scale(${r})`}
      d="M0 -1Q0 0 1 0Q0 0 0 1Q0 0 -1 0Q0 0 0 -1"
      fill={mid}
      stroke={mid}
      strokeWidth=".18"
    />
  )
  const node = (x: number, y: number, v: number, r = 17, chosen = false) => (
    <g transform={`translate(${x},${y})`} key={v}>
      <circle r={r + 1} cy="4" fill={line} />
      <circle r={r + 1} fill={chosen ? mid : '#fffdf9'} stroke={line} strokeWidth="2.2" />
      <text fontSize={r * 0.93} y={r * 0.31} fill={chosen ? 'white' : line}>
        {v}
      </text>
    </g>
  )
  return (
    <svg
      className="cover-diagram"
      viewBox="0 0 400 174"
      aria-hidden="true"
      fontFamily="ui-rounded,Arial,sans-serif"
      fontWeight="700"
      textAnchor="middle"
    >
      <defs>
        <pattern id={id} patternUnits="userSpaceOnUse" width="15" height="15">
          <circle cx="2" cy="2" r=".85" fill={line} opacity=".17" />
        </pattern>
        <marker
          id={id + 'a'}
          viewBox="0 0 10 10"
          markerWidth="4"
          markerHeight="4"
          refX="8.5"
          refY="5"
          orient="auto-start-reverse"
        >
          <path d="M0 0L10 5L0 10Z" fill={line} />
        </marker>
      </defs>
      <rect width="400" height="174" fill={paper} />
      <rect width="400" height="174" fill={`url(#${id})`} />
      {star(333, 38, 7)}
      {star(60, 132, 5)}
      {star(80, 54, 3)}
      {number === 704 ? (
        <g transform="rotate(-6 200 88)">
          {[2, 5, 8, 12, 17].map((n, i) => (
            <g transform={`translate(${68 + i * 54},${i === 2 ? 55 : 70})`} key={n}>
              <rect
                y="5"
                width="46"
                height="46"
                rx="9"
                stroke={line}
                fill={i === 2 ? line : light}
                strokeWidth="2"
              />
              <rect
                width="46"
                height="46"
                rx="9"
                stroke={line}
                strokeWidth="2"
                fill={i === 2 ? mid : '#fff'}
              />
              <text x="23" y="30" fontSize="20" fill={i === 2 ? 'white' : line}>
                {n}
              </text>
            </g>
          ))}
          <path d="M198 22v22" stroke={line} markerEnd={`url(#${id + 'a'})`} strokeWidth={3} />
          <path
            d="M70 130q0 8 9 8h133q9 0 9 -8"
            stroke={line}
            strokeWidth="2"
            fill="none"
            strokeLinecap="round"
            strokeDasharray="4 5"
          />
          <path
            d="M242 140h64m-8 -7 9 7-9 7"
            fill="none"
            stroke={line}
            strokeWidth="2.5"
            strokeLinecap="round"
          />
        </g>
      ) : number === 206 ? (
        <g>
          <path
            d="M222 69Q198 9 170 63"
            stroke={line}
            strokeWidth="2.5"
            fill="none"
            strokeDasharray="5 5"
            markerEnd={`url(#${id + 'a'})`}
          />
          {[
            [75, 102],
            [157, 91],
            [239, 80],
            [321, 69],
          ].map(([x, y], i) => node(x, y, 2 * i + 1, 24, i === 2))}
          {[0, 2].map((i) => (
            <path
              key={i}
              stroke={line}
              strokeWidth="3"
              d={`M${104 + 82 * i} ${98 - 11 * i}l24 -3`}
              {...(i === 0
                ? { markerStart: `url(#${id + 'a'})` }
                : { markerEnd: `url(#${id + 'a'})` })}
            />
          ))}
          <path
            d="M240 142v-25m-6 7 6-7 6 7"
            stroke={line}
            strokeWidth="2.5"
            fill="none"
            strokeLinecap="round"
          />
        </g>
      ) : (
        <g>
          <path
            d="M205 30L141 82L184 135M205 30L269 82"
            stroke={line}
            strokeWidth="3"
            fill="none"
          />
          <path d="M205 30L141 82L184 135" stroke={mid} strokeWidth="5" fill="none" />
          <path
            d="M313 32h7v103h-7"
            fill="none"
            stroke={line}
            strokeWidth="2.5"
            strokeLinecap="round"
          />
          <text x="337" y="90" fill={line} fontSize="20">
            3
          </text>
          {node(205, 30, 5, 18, true)}
          {node(141, 82, 2, 18, true)}
          {node(269, 82, 8, 18)}
          {node(184, 135, 3, 18, true)}
        </g>
      )}
    </svg>
  )
}
