import { useState, useRef, useEffect } from 'react'
import type { ReactNode } from 'react'
import { Search, Settings } from 'lucide-react'
import { Brand } from './Brand'
import { navigate, useApp } from '../state'
const nav = [
  { path: '/', label: '首页' },
  { path: '/basics', label: '从零开始' },
  { path: '/path', label: '学习路线' },
  { path: '/library', label: '算法图解' },
  { path: '/review', label: '我的复习' },
]
export function Layout({ route, children }: { route: string; children: ReactNode }) {
  const [query, setQuery] = useState('')
  const { progress, error, refresh } = useApp()
  const due = Object.values(progress).filter(
    (p) => p.nextReviewAt && +new Date(p.nextReviewAt) <= Date.now(),
  ).length
  const path = route.split('?')[0]
  const lesson = path.startsWith('/lesson/')
  const active = lesson ? '/library' : path
  const search = useRef<HTMLInputElement>(null)
  useEffect(() => {
    function shortcut(e: KeyboardEvent) {
      if (
        e.key !== '/' ||
        e.ctrlKey ||
        e.altKey ||
        e.metaKey ||
        (e.target as HTMLElement).closest('input,textarea,select,[contenteditable],.monaco-editor')
      )
        return
      e.preventDefault()
      search.current?.focus()
    }
    window.addEventListener('keydown', shortcut)
    return () => window.removeEventListener('keydown', shortcut)
  }, [])
  return (
    <div className={'app-shell ' + (lesson ? 'is-workspace' : '')}>
      <header className="publication-header">
        <div className="masthead">
          <a href="#/" className="brand-link" aria-label="算法有迹首页">
            <Brand />
          </a>
          <nav className="publication-nav" aria-label="主导航">
            {nav.map(({ path, label }) => (
              <a
                key={path}
                href={'#' + path}
                className={active === path ? 'active' : ''}
                aria-current={active === path ? 'page' : undefined}
              >
                {label}
                {path === '/review' && due > 0 && <span className="nav-count">{due}</span>}
              </a>
            ))}
          </nav>
          <div className="masthead-tools">
            <form
              className="global-search"
              onSubmit={(e) => {
                e.preventDefault()
                navigate('/library?q=' + encodeURIComponent(query))
              }}
            >
              <Search size={18} />
              <input
                ref={search}
                aria-label="搜索算法或题目"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="搜索算法、题号"
              />
              <kbd>/</kbd>
            </form>
            <a href="#/settings" className="settings-link" aria-label="设置与数据">
              <Settings size={19} />
            </a>
            <a className="compact-search" href="#/library" aria-label="搜索题库">
              <Search size={20} />
            </a>
          </div>
        </div>
      </header>
      <div className="main-shell">
        <main id="main-content" tabIndex={-1}>
          {error && active !== '/' && !lesson && (
            <div className="error-banner global-error">
              <span>学习数据暂时无法加载：{error}</span>
              <button onClick={() => void refresh()}>重新连接</button>
            </div>
          )}
          {children}
        </main>
        <footer className="site-footer">
          <span>
            算法有迹 <span className="footer-dot">/</span> 图解算法，理解每一步。
          </span>
          <div>
            <a href="#/basics">学习指南</a>
            <a href="#/settings">数据与设置</a>
            <a
              href="https://github.com/themshaw/basic-alog-trace"
              target="_blank"
              rel="noopener noreferrer"
            >
              项目源码
            </a>
            <span>个人本地版</span>
          </div>
        </footer>
      </div>
    </div>
  )
}
