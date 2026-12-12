import { useState, useEffect, useRef } from 'react'
import {
  Download,
  Upload,
  ShieldCheck,
  Check,
  AlertCircle,
  Monitor,
  Database,
  RefreshCw,
} from 'lucide-react'
import { api, request } from '../api'
import { useApp } from '../state'
function readPreferences() {
  try {
    const value = JSON.parse(localStorage.getItem('algotrace-preferences') || '{}')
    return value && typeof value === 'object' ? value : {}
  } catch {
    return {}
  }
}
export default function Settings() {
  const { restore, toast } = useApp()
  const [health, setHealth] = useState<{ ok: boolean; docker: boolean; version: string } | null>(
      null,
    ),
    [healthError, setHealthError] = useState(''),
    [busy, setBusy] = useState(false)
  const [preferences, setPreferences] = useState<{ reducedMotion?: boolean; largeText?: boolean }>(
    readPreferences,
  )
  const [backup, setBackup] = useState<{ name: string; data: unknown } | null>(null)
  const fileRef = useRef<HTMLInputElement>(null)
  const check = async () => {
    try {
      setHealth(await api.health())
      setHealthError('')
    } catch (e) {
      setHealthError((e as Error).message)
    }
  }
  useEffect(() => {
    void check()
  }, [])
  function update(key: 'reducedMotion' | 'largeText', value: boolean) {
    const next = { ...preferences, [key]: value }
    setPreferences(next)
    try {
      localStorage.setItem('algotrace-preferences', JSON.stringify(next))
    } catch {
      toast('浏览器暂时不能保存偏好，此次调整仍然生效')
    }
    document.documentElement.dataset.motion = next.reducedMotion ? 'reduced' : 'normal'
    document.documentElement.dataset.text = next.largeText ? 'large' : 'normal'
  }
  async function exportData() {
    setBusy(true)
    try {
      const data = await request<unknown>('/backup')
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob),
        link = document.createElement('a')
      link.href = url
      link.download = `算法有迹-学习备份-${new Date().toISOString().slice(0, 10)}.json`
      link.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
      toast('备份已导出，请保存在可靠的位置')
    } catch (e) {
      toast((e as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="page settings-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">YOUR SPACE, YOUR PACE</span>
          <h1>设置与数据</h1>
          <p>学习数据保存在本机。你可以备份，也可以带到另一台电脑。</p>
        </div>
      </div>
      <section className="settings-section">
        <h2>
          <Monitor size={19} /> 阅读与动画
        </h2>
        <label className="setting-row">
          <div>
            <strong>减少动态效果</strong>
            <p>保留算法步骤，减少过渡移动。也会尊重系统的减少动态效果设置。</p>
          </div>
          <input
            type="checkbox"
            role="switch"
            checked={!!preferences.reducedMotion}
            onChange={(e) => update('reducedMotion', e.target.checked)}
          />
        </label>
        <label className="setting-row">
          <div>
            <strong>更大的讲解文字</strong>
            <p>放大课程正文，让阅读更轻松。</p>
          </div>
          <input
            type="checkbox"
            role="switch"
            checked={!!preferences.largeText}
            onChange={(e) => update('largeText', e.target.checked)}
          />
        </label>
      </section>
      <section className="settings-section">
        <h2>
          <Database size={19} /> 学习数据
        </h2>
        <div className="setting-row">
          <div>
            <strong>导出完整备份</strong>
            <p>包含学习进度、代码草稿、笔记、收藏和提交记录。</p>
          </div>
          <button className="button" disabled={busy} onClick={() => void exportData()}>
            <Download size={16} /> 导出备份
          </button>
        </div>
        <div className="setting-row">
          <div>
            <strong>从备份恢复</strong>
            <p>先校验备份格式，再确认恢复。恢复会替换当前学习数据。</p>
          </div>
          <button className="button" disabled={busy} onClick={() => fileRef.current?.click()}>
            <Upload size={16} /> 选择备份
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="application/json,.json"
            hidden
            onChange={async (e) => {
              const f = e.target.files?.[0]
              if (!f) return
              try {
                if (f.size > 32 * 1024 * 1024) throw new Error('备份超过 32 MB 的导入限制')
                setBackup({ name: f.name, data: JSON.parse(await f.text()) })
              } catch (err) {
                toast((err as Error).message)
              }
              e.target.value = ''
            }}
          />
        </div>
      </section>
      <section className="settings-section">
        <h2>
          <ShieldCheck size={19} /> 本地运行环境
        </h2>
        <div className="health-grid">
          <div>
            <span>课程与数据服务</span>
            <strong className={health?.ok ? 'healthy' : 'unhealthy'}>
              {health?.ok ? <Check size={15} /> : <AlertCircle size={15} />}{' '}
              {health?.ok ? '已连接' : '未连接'}
            </strong>
          </div>
          <div>
            <span>Go 隔离判题环境</span>
            <strong className={health?.docker ? 'healthy' : 'unhealthy'}>
              {health?.docker ? <Check size={15} /> : <AlertCircle size={15} />}{' '}
              {health?.docker ? '可用' : '尚未就绪'}
            </strong>
          </div>
        </div>
        {healthError && <p className="inline-error">{healthError}</p>}
        {health && !health.docker && (
          <p className="subtle-copy">
            请启动 OrbStack 或 Docker，再运行项目的环境准备脚本。课程内容仍可阅读。
          </p>
        )}
        <div className="environment-footer">
          <span>算法有迹 {health?.version || '1.0.0'} · 本地个人版</span>
          <button className="text-link" onClick={() => void check()}>
            <RefreshCw size={13} /> 重新检查
          </button>
        </div>
      </section>
      <p className="privacy-note">
        核心学习流程不需要联网，也不调用 AI 服务。首次安装依赖和准备 Go
        镜像需要网络；之后课程、动画与判题均在本机运行。
      </p>
      {backup && (
        <div className="modal-backdrop">
          <section
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="restore-heading"
          >
            <AlertCircle size={30} />
            <h2 id="restore-heading">恢复这份学习记录？</h2>
            <p>{backup.name}</p>
            <p>当前的进度、笔记、草稿和提交记录会被备份内容替换。建议先导出当前数据。</p>
            <div className="modal-actions">
              <button className="button" onClick={() => setBackup(null)} disabled={busy}>
                取消
              </button>
              <button
                className="button danger"
                disabled={busy}
                onClick={async () => {
                  setBusy(true)
                  try {
                    await restore(backup.data)
                    setBackup(null)
                    toast('学习记录已恢复')
                  } catch (e) {
                    toast((e as Error).message)
                  } finally {
                    setBusy(false)
                  }
                }}
              >
                {busy ? '正在校验与恢复…' : '确认恢复'}
              </button>
            </div>
          </section>
        </div>
      )}
    </div>
  )
}
