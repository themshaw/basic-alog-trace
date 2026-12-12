import { useState, useEffect } from 'react'
import { Play, Pause, RotateCcw, StepForward } from 'lucide-react'
const values = [2, 4, 7, 9, 12, 16, 21]
const frames = [
  { left: 0, right: 6, mid: -1, text: '目标是 12。我们从这 7 个有序数字开始。' },
  { left: 0, right: 6, mid: 3, text: '中间是 9，小于 12。答案只可能在右半边。' },
  { left: 4, right: 6, mid: 5, text: '中间是 16，大于 12。这次保留左半边。' },
  { left: 4, right: 4, mid: 4, text: '找到 12！只比较了 3 次。' },
]
export function BinaryPreview() {
  const [index, setIndex] = useState(0),
    [playing, setPlaying] = useState(false)
  useEffect(() => {
    if (!playing) return
    const timer = setTimeout(() => {
      if (index < frames.length - 1) setIndex(index + 1)
      else setPlaying(false)
    }, 1800)
    return () => clearTimeout(timer)
  }, [index, playing])
  const frame = frames[index]
  return (
    <div className="binary-preview">
      <div className="preview-top">
        <span className="eyebrow">一个小小的发现</span>
        <span className="preview-target">
          寻找 <b>12</b>
        </span>
      </div>
      <div className="binary-cells">
        {values.map((n, i) => (
          <div
            className={
              'binary-item ' +
              (i < frame.left || i > frame.right ? 'excluded' : '') +
              (i === frame.mid ? ' selected' : '') +
              (index === 3 && i === 4 ? ' found' : '')
            }
            key={n}
          >
            <span className="cell-index">{i}</span>
            <div className="binary-cell">{n}</div>
            {i === frame.mid && (
              <span className="pointer-label">{index === 3 ? '找到了' : 'mid'}</span>
            )}
          </div>
        ))}
      </div>
      <div className="preview-description" aria-live="polite">
        <span className="step-dot">{index + 1}</span>
        {frame.text}
      </div>
      <div className="preview-footer">
        <div className="preview-controls">
          <button
            aria-label={playing ? '暂停预览' : '播放预览'}
            onClick={() => {
              if (index === 3) setIndex(0)
              setPlaying(!playing)
            }}
          >
            {playing ? <Pause size={15} /> : <Play size={15} />}
          </button>
          <button
            aria-label="预览下一步"
            disabled={index === 3}
            onClick={() => {
              setPlaying(false)
              setIndex(Math.min(3, index + 1))
            }}
          >
            <StepForward size={16} />
          </button>
          <button
            aria-label="重置预览"
            onClick={() => {
              setPlaying(false)
              setIndex(0)
            }}
          >
            <RotateCcw size={14} />
          </button>
        </div>
        <div className="preview-dots">
          {frames.map((_, i) => (
            <button
              key={i}
              className={i === index ? 'active' : ''}
              aria-label={`预览第 ${i + 1} 步`}
              onClick={() => {
                setPlaying(false)
                setIndex(i)
              }}
            />
          ))}
        </div>
        <span>二分查找</span>
      </div>
    </div>
  )
}
