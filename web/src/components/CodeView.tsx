import { useEffect, useRef } from 'react'
export default function CodeView({ code, line = 0 }: { code: string; line?: number }) {
  const active = useRef<HTMLDivElement | null>(null),
    container = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const a = active.current,
      c = container.current
    if (a && c) {
      const top = a.offsetTop - c.offsetTop
      if (top < c.scrollTop + 40 || top > c.scrollTop + c.clientHeight - 60)
        c.scrollTo({
          top: Math.max(0, top - c.clientHeight * 0.4),
          behavior: document.documentElement.dataset.motion === 'reduced' ? 'instant' : 'smooth',
        })
    }
  }, [line])
  return (
    <div className="code-view" ref={container} aria-label="教学 Go 代码">
      <pre>
        {code.split('\n').map((text, i) => (
          <div
            className={'code-line ' + (i + 1 === line ? 'current' : '')}
            key={i}
            ref={i + 1 === line ? active : undefined}
          >
            <span className="line-number" aria-hidden="true">
              {i + 1}
            </span>
            <code>{highlight(text)}</code>
          </div>
        ))}
      </pre>
    </div>
  )
}
function highlight(text: string) {
  const tokens = text.split(
    /(\/\/.*|"(?:[^"\\]|\\.)*"|\b(?:func|return|if|else|for|range|var|type|struct|make|append|len|nil|true|false|break|continue|switch|case|map|int|string|bool|float64)\b|\b\d+\b)/g,
  )
  return tokens.map((t, i) => (
    <span
      key={i}
      className={
        t.startsWith('//')
          ? 'syntax-comment'
          : t.startsWith('"')
            ? 'syntax-string'
            : /^\d+$/.test(t)
              ? 'syntax-number'
              : /^(func|return|if|else|for|range|var|type|struct|make|append|len|nil|true|false|break|continue|switch|case|map|int|string|bool|float64)$/.test(
                    t,
                  )
                ? 'syntax-keyword'
                : ''
      }
    >
      {t}
    </span>
  ))
}
