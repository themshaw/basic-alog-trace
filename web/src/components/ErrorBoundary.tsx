import { Component } from 'react'
import type { ReactNode, ErrorInfo } from 'react'
export default class ErrorBoundary extends Component<
  { children: ReactNode },
  { error: Error | null }
> {
  state: { error: Error | null } = { error: null }
  static getDerivedStateFromError(error: Error) {
    return { error }
  }
  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('Learning interface error', error, info.componentStack)
  }
  render() {
    if (!this.state.error) return this.props.children
    return (
      <main className="page">
        <section className="empty-panel spacious">
          <h1>页面遇到了一点问题</h1>
          <p>学习记录仍保存在本机。重新打开页面后，可以接着学习。</p>
          <button className="button primary" onClick={() => window.location.reload()}>
            重新打开页面
          </button>
          <details>
            <summary>查看错误详情</summary>
            <pre>{this.state.error.message}</pre>
          </details>
        </section>
      </main>
    )
  }
}
