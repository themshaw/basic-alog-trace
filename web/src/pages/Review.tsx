import { useState } from 'react'
import { ArrowUpRight, Bookmark, Check, NotebookPen, RotateCcw, Clock3 } from 'lucide-react'
import { useApp, navigate } from '../state'
import { topicById, masteryNames, friendlyDate } from '../topics'
export default function Review({ route }: { route: string }) {
  const { problems, progress, submissionCount, save, toast } = useApp()
  const [tab, setTab] = useState(
    new URLSearchParams(route.split('?')[1]).get('tab') === 'all' ? 'all' : 'due',
  )
  const now = Date.now()
  const due = problems.filter(
    (p) => progress[p.id]?.nextReviewAt && +new Date(progress[p.id].nextReviewAt!) <= now,
  )
  const visible = problems.filter((p) => {
    const x = progress[p.id]
    if (!x) return false
    return tab === 'due'
      ? x.nextReviewAt && +new Date(x.nextReviewAt) <= now
      : tab === 'bookmarks'
        ? x.bookmarked
        : tab === 'notes'
          ? x.note
          : !!x.lastViewedAt || !!x.solvedAt
  })
  const [selected, setSelected] = useState<string | null>(null)
  return (
    <div className="page review-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">MAKE IT YOUR OWN</span>
          <h1>我的复习</h1>
          <p>合上题解，先用自己的话讲清思路，再动手写一遍。</p>
        </div>
        <span className="count-chip">
          <RotateCcw size={16} />
          {due.length} 道待复习
        </span>
      </div>
      <div className="review-summary">
        <div>
          <span>已通过</span>
          <strong>{problems.filter((p) => progress[p.id]?.solvedAt).length}</strong>
        </div>
        <div>
          <span>能够独立解决</span>
          <strong>{problems.filter((p) => progress[p.id]?.mastery === 'mastered').length}</strong>
        </div>
        <div>
          <span>保存的笔记</span>
          <strong>{problems.filter((p) => progress[p.id]?.note).length}</strong>
        </div>
        <div>
          <span>真实提交</span>
          <strong>{submissionCount}</strong>
        </div>
      </div>
      <div className="page-tabs">
        {[
          { id: 'due', name: '待复习', icon: Clock3 },
          { id: 'bookmarks', name: '我的收藏', icon: Bookmark },
          { id: 'notes', name: '学习笔记', icon: NotebookPen },
          { id: 'all', name: '学习足迹', icon: Check },
        ].map(({ id, name, icon: Icon }) => (
          <button key={id} className={tab === id ? 'active' : ''} onClick={() => setTab(id)}>
            <Icon size={16} />
            {name}
          </button>
        ))}
      </div>
      {!visible.length ? (
        <div className="empty-panel spacious">
          <RotateCcw size={32} strokeWidth={1.3} />
          <h3>{tab === 'due' ? '今天没有到期的复习' : '这里会慢慢留下你的学习足迹'}</h3>
          <p>
            {tab === 'due'
              ? '在题目中记录理解程度后，系统会安排下一次回顾。'
              : '打开一道题，收藏它、写一句笔记，或完成一次练习。'}
          </p>
          <a href="#/library" className="button primary">
            探索一道题
          </a>
        </div>
      ) : (
        <div className="review-list">
          {visible.map((p) => {
            const x = progress[p.id]
            return (
              <article key={p.id} className="review-card">
                <div className="review-card-main">
                  <div>
                    <span className="muted-label">
                      {topicById[p.topic]?.name} · #{p.number}
                    </span>
                    <h3>
                      <button onClick={() => navigate('/lesson/' + p.id)}>{p.title}</button>
                    </h3>
                    <div className="review-card-meta">
                      <span className="badge">{masteryNames[x.mastery]}</span>
                      <span>
                        {x.nextReviewAt ? `${friendlyDate(x.nextReviewAt)} 复习` : '尚未安排复习'}
                      </span>
                      <span>已回顾 {x.reviewCount || 0} 次</span>
                    </div>
                  </div>
                  <button className="button small" onClick={() => navigate('/lesson/' + p.id)}>
                    重新探索 <ArrowUpRight size={14} />
                  </button>
                </div>
                {x.note && (
                  <div className="saved-note">
                    <NotebookPen size={15} />
                    <p>{x.note}</p>
                  </div>
                )}
                {tab === 'due' && (
                  <div className="review-rating">
                    <span>现在能独立想出解法吗？</span>
                    {[
                      ['again', '还不太会'],
                      ['hard', '有点吃力'],
                      ['good', '基本会了'],
                      ['easy', '很有把握'],
                    ].map(([rating, label]) => (
                      <button
                        key={rating}
                        disabled={selected === p.id}
                        onClick={async () => {
                          setSelected(p.id)
                          try {
                            await save(p.id, { reviewRating: rating })
                            toast('已安排下一次复习')
                          } catch (e) {
                            toast((e as Error).message)
                          } finally {
                            setSelected(null)
                          }
                        }}
                      >
                        {label}
                      </button>
                    ))}
                  </div>
                )}
              </article>
            )
          })}
        </div>
      )}
    </div>
  )
}
