import type { TopicId } from '../types'
const blue = '#299cdb',
  green = '#20ae78',
  ink = '#24323b'
export function ExtendedArtwork({ topic, arrow }: { topic: TopicId; arrow: string }) {
  const text = (x: number, y: number, s: string, color = ink, size = 20) => (
    <text x={x} y={y} textAnchor="middle" fontSize={size} fill={color}>
      {s}
    </text>
  )
  const box = (x: number, y: number, s: string, color = green) => (
    <g>
      <rect x={x} y={y} width="66" height="48" rx="3" fill={color} />
      {text(x + 33, y + 32, s, 'white', 23)}
    </g>
  )
  const link = (x1: number, y1: number, x2: number, y2: number) => (
    <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={blue} strokeWidth="2.5" markerEnd={arrow} />
  )
  if (topic === 'bit')
    return (
      <>
        {text(110, 111, 'a = 5')}
        {text(110, 181, 'b = 3')}
        {text(110, 273, 'a XOR b')}
        {[0, 1, 0, 1].map((v, i) => (
          <g key={i}>
            {box(196 + i * 80, 78, String(v))}
            {box(196 + i * 80, 148, String([0, 0, 1, 1][i]), blue)}
            {box(196 + i * 80, 240, String([0, 1, 1, 0][i]), i === 1 || i === 2 ? blue : green)}
          </g>
        ))}
        <path d="M190 219h320" stroke="#9aaabc" strokeWidth="2" />
        {text(357, 329, '相同为 0，不同为 1', ink, 18)}
      </>
    )
  if (topic === 'math')
    return (
      <>
        {text(320, 89, '辗转相除：把问题变小', ink, 25)}
        {text(320, 151, '48 = 18 × 2 + 12')}
        {link(320, 164, 320, 188)}
        {text(320, 215, '18 = 12 × 1 + 6')}
        {link(320, 228, 320, 251)}
        {text(320, 278, '12 = 6 × 2 + 0', green, 24)}
        {text(320, 327, '最大公约数 = 6', green, 18)}
      </>
    )
  if (topic === 'trie')
    return (
      <>
        {[
          [320, 85, 215, 147],
          [320, 85, 425, 147],
          [215, 147, 155, 218],
          [215, 147, 275, 218],
          [425, 147, 425, 218],
          [155, 218, 155, 291],
          [275, 218, 275, 291],
        ].map(([a, b, c, d], i) => (
          <g key={i}>{link(a, b, c, d)}</g>
        ))}
        {[
          [320, 75, '∅'],
          [215, 143, 'c'],
          [425, 143, 'd'],
          [155, 214, 'a'],
          [275, 214, 'o'],
          [425, 214, 'o'],
          [155, 285, 't'],
          [275, 285, 'w'],
        ].map(([x, y, s], i) => (
          <g key={i}>
            <circle cx={x} cy={y} r="22" fill={i > 5 ? green : blue} />
            {text(Number(x), Number(y) + 7, String(s), 'white')}
          </g>
        ))}
        {text(155, 334, 'cat', green, 16)}
        {text(275, 334, 'cow', green, 16)}
        {text(425, 271, 'do', green, 16)}
      </>
    )
  return (
    <>
      {text(320, 84, 'LRU：最近使用的，移到最前面', ink, 23)}
      {[7, 2, 9, 4].map((v, i) => (
        <g key={i}>
          {box(113 + i * 105, 132, String(v), i === 0 ? blue : green)}
          {i < 3 && link(183 + i * 105, 156, 211 + i * 105, 156)}
        </g>
      ))}
      {text(145, 207, '最近使用', blue, 17)}
      {text(462, 207, '最久未用', ink, 17)}
      <rect x="170" y="247" width="300" height="58" rx="4" fill="white" stroke="#cfbde4" />
      {text(320, 282, '哈希表：键 → 链表节点', ink, 20)}
      {link(320, 244, 256, 183)}
    </>
  )
}
