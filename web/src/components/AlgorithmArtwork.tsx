import { useId } from 'react'
import type { TopicId } from '../types'
import { ExtendedArtwork } from './ExtendedArtwork'

const blue = '#299cdb',
  green = '#20ae78',
  ink = '#24323b',
  coral = '#e78168',
  pale = '#e8eef0'
const names: Record<TopicId, string> = {
  array: '用位置记录，用哈希查找',
  'two-pointers': '两个位置，向答案靠拢',
  'prefix-sum': '先累计，再相减',
  'sliding-window': '让窗口向前滑动',
  'binary-search': '一次比较，排除一半',
  'linked-list': '数据不动，改变连接',
  stack: '最后进入，最先出来',
  heap: '让最大的元素走到顶端',
  tree: '从根出发，沿着分支探索',
  graph: '沿着连接，一层层到达',
  backtracking: '做选择，尝试，再回退',
  dp: '把小问题的答案存下来',
  greedy: '选择更早结束的区间',
  bit: '按位比较，保留需要的信息',
  math: '从规律，推导计算过程',
  trie: '共同前缀，走同一条路径',
  design: '查找位置，同时维护次序',
}
const colors: Record<TopicId, string> = {
  array: '#f0f7fc',
  'two-pointers': '#eef8f3',
  'prefix-sum': '#fff8e8',
  'sliding-window': '#edf6fc',
  'binary-search': '#f0f7f5',
  'linked-list': '#f3effb',
  stack: '#fff2e9',
  heap: '#eff5fa',
  tree: '#eef8f0',
  graph: '#eef8f9',
  backtracking: '#fbf0f2',
  dp: '#fff8e7',
  greedy: '#f3f6eb',
  bit: '#eef2fc',
  math: '#fff6e8',
  trie: '#eef8f0',
  design: '#f5effb',
}
export function AlgorithmArtwork({
  topic,
  featured = false,
}: {
  topic: TopicId
  featured?: boolean
}) {
  const uid = useId().replace(/:/g, '')
  const arrow = `url(#${uid})`
  const line = (x1: number, y1: number, x2: number, y2: number, color = ink, dashed = false) => (
    <line
      x1={x1}
      y1={y1}
      x2={x2}
      y2={y2}
      stroke={color}
      strokeWidth="2.5"
      markerEnd={arrow}
      strokeDasharray={dashed ? '5 6' : undefined}
    />
  )
  const label = (x: number, y: number, text: string, size = 17, color = ink) => (
    <text x={x} y={y} fill={color} fontSize={size} textAnchor="middle">
      {text}
    </text>
  )
  const box = (x: number, y: number, text: string | number, fill = blue, w = 58, h = 56) => (
    <g>
      <rect x={x} y={y} width={w} height={h} rx="3" fill={fill} />
      {label(x + w / 2, y + h / 2 + 7, String(text), 22, fill === pale ? '#89969e' : '#fff')}
    </g>
  )
  const node = (x: number, y: number, text: string | number, fill = green, r = 23) => (
    <g>
      <circle cx={x} cy={y} r={r} fill={fill} />
      {label(x, y + 7, String(text), 21, 'white')}
    </g>
  )
  const values = [1, 3, 5, 7, 9, 11, 13]
  let drawing
  if (['bit', 'math', 'trie', 'design'].includes(topic)) {
    drawing = <ExtendedArtwork topic={topic} arrow={arrow} />
  } else if (topic === 'binary-search') {
    drawing = (
      <>
        {values.map((v, i) => (
          <g key={i}>
            {box(64 + i * 74, 91, v, i === 3 ? blue : green, 64)}
            {label(96 + i * 74, 80, String(i), 12, '#73828b')}
          </g>
        ))}
        {line(322, 176, 322, 150, blue)}
        {label(322, 201, 'mid = 7', 18, blue)}
        <path d="M70 214v10h274v-10" stroke="#99aba5" strokeWidth="2" fill="none" />
        {label(204, 251, '7 < 9，左半边不可能是答案', 17, '#6d8077')}
        {values.map((v, i) => (
          <g key={i}>{box(64 + i * 74, 275, v, i < 4 ? pale : i === 4 ? green : blue, 64, 48)}</g>
        ))}
        {featured && (
          <g>
            <rect x="418" y="19" width="154" height="33" rx="16" fill="#fff" />
            {label(495, 42, '寻找 target = 9', 16, green)}
          </g>
        )}
      </>
    )
  } else if (topic === 'sliding-window') {
    drawing = (
      <>
        <rect
          x="94"
          y="92"
          width="231"
          height="100"
          rx="7"
          fill="none"
          stroke={blue}
          strokeWidth="3"
        />
        {['a', 'b', 'c', 'a', 'b', 'c'].map((v, i) => (
          <g key={i}>{box(106 + i * 73, 113, v, i < 3 ? blue : green, 61, 58)}</g>
        ))}
        <path d="M121 221h277m-15-10 15 10-15 10" fill="none" stroke={ink} strokeWidth="2.5" />
        {label(255, 255, '移出左端，加入右端', 20)}
        {label(114, 84, 'left', 15, blue)}
        {label(283, 84, 'right', 15, blue)}
        <rect
          x="167"
          y="270"
          width="231"
          height="50"
          rx="4"
          fill="#299cdb12"
          stroke={blue}
          strokeDasharray="6 5"
        />
        {label(283, 303, '[ b   c   a ]', 22, blue)}
      </>
    )
  } else if (topic === 'two-pointers') {
    drawing = (
      <>
        {[1, 2, 4, 6, 8, 9].map((v, i) => (
          <g key={i}>{box(100 + i * 74, 137, v, i === 0 || i === 5 ? blue : green, 63)}</g>
        ))}
        {line(132, 245, 132, 201, blue)}
        {line(501, 245, 501, 201, blue)}
        {label(132, 273, 'left', 19, blue)}
        {label(501, 273, 'right', 19, blue)}
        {line(185, 237, 270, 237, green)}
        {line(450, 237, 365, 237, green)}
        {label(320, 93, '1 + 9 = 10', 26)}
      </>
    )
  } else if (topic === 'linked-list') {
    drawing = (
      <>
        {[1, 2, 3, 4].map((v, i) => (
          <g key={i}>
            {node(119 + i * 132, 139, v, i < 2 ? blue : green, 31)}
            {i < 3 && line(156 + i * 132, 139, 210 + i * 132, 139)}
          </g>
        ))}
        {label(320, 210, '改写 next 指针', 20)}
        {[1, 2, 3, 4].map((v, i) => (
          <g key={i}>
            {node(119 + i * 132, 276, v, i < 2 ? blue : green, 27)}
            {i < 3 && line(212 + i * 132, 276, 153 + i * 132, 276)}
          </g>
        ))}
        {label(117, 88, 'head', 16, blue)}
        {label(515, 327, '新的 head', 16, green)}
      </>
    )
  } else if (topic === 'tree' || topic === 'heap' || topic === 'backtracking') {
    const text =
      topic === 'heap'
        ? [9, 7, 8, 2, 5, 3, 4]
        : topic === 'backtracking'
          ? ['∅', '1', '2', '1,2', '1,3', '2,1', '2,3']
          : [4, 2, 6, 1, 3, 5, 7]
    const positions = [
      [320, 105],
      [195, 190],
      [445, 190],
      [120, 280],
      [260, 280],
      [380, 280],
      [520, 280],
    ]
    drawing = (
      <>
        {[
          [0, 1],
          [0, 2],
          [1, 3],
          [1, 4],
          [2, 5],
          [2, 6],
        ].map(([a, b]) => (
          <g key={`${a}-${b}`}>
            {line(
              positions[a][0],
              positions[a][1] + 26,
              positions[b][0],
              positions[b][1] - 30,
              a === 0 || b === 3 ? blue : '#bccbd0',
            )}
          </g>
        ))}
        {positions.map(([x, y], i) => (
          <g key={i}>
            {node(
              x,
              y,
              text[i],
              i === 0 || i === 1 || i === 3 ? blue : green,
              topic === 'backtracking' ? 30 : 25,
            )}
          </g>
        ))}
        {topic === 'backtracking' && (
          <path
            d="M80 277Q35 175 145 170"
            fill="none"
            stroke={coral}
            strokeWidth="3"
            markerEnd={arrow}
          />
        )}
      </>
    )
  } else if (topic === 'dp') {
    drawing = (
      <>
        {[1, 1, 2, 3, 5, 8].map((v, i) => (
          <g key={i}>
            {box(91 + i * 77, 184, v, i < 4 ? blue : green, 65, 55)}
            {label(124 + i * 77, 263, `dp[${i}]`, 14, '#6f7c84')}
          </g>
        ))}
        <path
          d="M355 175Q425 30 509 175M433 175Q467 110 509 175"
          fill="none"
          stroke={green}
          strokeWidth="3"
          markerEnd={arrow}
        />
        {label(320, 100, '3 + 5 = 8', 30)}
        {label(320, 317, '保存已经算过的答案', 18)}
      </>
    )
  } else if (topic === 'graph') {
    const ps = [
      [121, 185],
      [280, 105],
      [280, 270],
      [453, 105],
      [505, 250],
    ]
    drawing = (
      <>
        {[
          [0, 1],
          [0, 2],
          [1, 3],
          [1, 2],
          [2, 4],
          [3, 4],
        ].map(([a, b]) => (
          <g key={`${a}-${b}`}>
            {line(ps[a][0] + 20, ps[a][1], ps[b][0] - 30, ps[b][1], a === 0 ? blue : '#aabdc3')}
          </g>
        ))}
        {ps.map(([x, y], i) => (
          <g key={i}>{node(x, y, String.fromCharCode(65 + i), i < 3 ? blue : green, 29)}</g>
        ))}
        {label(121, 243, '起点', 16, blue)}
        <path d="M230 60v264M400 60v264" stroke="#b5cdd4" strokeDasharray="5 7" fill="none" />
      </>
    )
  } else if (topic === 'stack') {
    drawing = (
      <>
        <path d="M160 93v222h176V93" fill="none" stroke={ink} strokeWidth="3" />
        {[1, 2, 3].map((v, i) => (
          <g key={v}>{box(177, 250 - i * 64, v, i === 2 ? blue : green, 142, 55)}</g>
        ))}
        <path d="M411 230V106H345" fill="none" stroke={blue} strokeWidth="3" markerEnd={arrow} />
        <path d="M345 150h142v80" fill="none" stroke={coral} strokeWidth="3" markerEnd={arrow} />
        {label(440, 278, 'push / pop', 20)}
        {label(249, 89, '栈顶', 18, blue)}
      </>
    )
  } else if (topic === 'prefix-sum') {
    drawing = (
      <>
        {[1, 2, 3, 4, 5].map((v, i) => (
          <g key={i}>
            {box(132 + i * 77, 94, v, green, 65, 52)}
            {box(132 + i * 77, 242, [1, 3, 6, 10, 15][i], blue, 65, 52)}
            {line(164 + i * 77, 159, 164 + i * 77, 227, '#97adb8')}
          </g>
        ))}
        {label(78, 128, 'nums', 16)}
        {label(77, 275, 'sum', 16)}
        {label(320, 199, '前一项累计值 + 当前值', 20)}
      </>
    )
  } else if (topic === 'greedy') {
    drawing = (
      <>
        {[
          [104, 110, 158],
          [278, 185, 132],
          [433, 260, 104],
        ].map(([x, y, w], i) => (
          <g key={i}>
            <rect x={x} y={y} width={w} height="36" rx="3" fill={green} />
            {label(x + w / 2, y + 25, String(i + 1), 20, 'white')}
          </g>
        ))}
        <rect x="172" y="160" width="330" height="32" rx="3" fill={coral} opacity=".45" />
        <path d="M80 315h480" stroke={ink} strokeWidth="2" markerEnd={arrow} />
        {label(321, 86, '先选最早结束的', 22)}
      </>
    )
  } else {
    drawing = (
      <>
        {[2, 7, 11, 15].map((v, i) => (
          <g key={i}>
            {box(113 + i * 108, 116, v, i < 2 ? blue : green, 78, 65)}
            {label(152 + i * 108, 102, String(i), 14, '#6f7c84')}
          </g>
        ))}
        <path d="M152 196v55h107v-55" fill="none" stroke={blue} strokeWidth="3" />
        {label(205, 288, '2 + 7 = 9', 23, blue)}
        <rect x="378" y="225" width="154" height="76" fill="#fff" stroke="#c9d7de" />
        {label(455, 255, '值 → 位置', 17)}
        {label(455, 283, '2 → 0', 20, green)}
      </>
    )
  }
  return (
    <svg
      className={'algorithm-artwork' + (featured ? ' featured-artwork' : '')}
      viewBox="0 0 640 360"
      role="img"
      aria-label={names[topic]}
    >
      <title>{names[topic]}</title>
      <defs>
        <marker
          id={uid}
          viewBox="0 0 10 10"
          refX="8"
          refY="5"
          markerWidth="5"
          markerHeight="5"
          orient="auto-start-reverse"
        >
          <path d="M0 0 10 5 0 10z" fill="context-stroke" />
        </marker>
      </defs>
      <rect width="640" height="360" fill={colors[topic]} />
      <g fontFamily="'PingFang SC', sans-serif" fontWeight="500">
        <text x="30" y="38" fontSize="12" letterSpacing="2" fill="#657d85">
          {topic.replaceAll('-', ' ').toUpperCase()}
        </text>
        {drawing}
      </g>
    </svg>
  )
}
export const artworkDescriptions = names
