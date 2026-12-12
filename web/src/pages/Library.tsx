import { useState, useEffect, useRef } from 'react'
import { Search, Bookmark, Check, Grid2X2, List } from 'lucide-react'
import { useApp, navigate } from '../state'
import { topics, topicById, difficultyNames } from '../topics'
import LessonCover, { lessonDescription } from '../components/LessonCover'
import '../styles/editorial-pages.css'
import { collections, collectionId, inCollection, selectLessons } from '../collections'
import type { CollectionId } from '../collections'
export default function Library({ route }: { route: string }) {
  const params = new URLSearchParams(route.split('?')[1] || '')
  const { problems, progress, save, toast } = useApp()
  const topicNav = useRef<HTMLElement>(null)

  const [query, setQuery] = useState(params.get('q') || ''),
    [topic, setTopic] = useState(params.get('topic') || ''),
    [difficulty, setDifficulty] = useState(params.get('difficulty') || ''),
    [status, setStatus] = useState(params.get('status') || ''),
    [view, setView] = useState<'gallery' | 'list'>(
      params.get('view') === 'list' ? 'list' : 'gallery',
    ),
    [visible, setVisible] = useState(24),
    [collection, setCollection] = useState(collectionId(params.get('collection')))
  useEffect(() => {
    const p = new URLSearchParams(route.split('?')[1] || '')
    setQuery(p.get('q') || '')
    setTopic(p.get('topic') || '')
    setCollection(collectionId(p.get('collection')))
    setDifficulty(p.get('difficulty') || '')
    setStatus(p.get('status') || '')
    setView(p.get('view') === 'list' ? 'list' : 'gallery')
  }, [route])
  useEffect(() => {
    setVisible(24)
  }, [query, topic, difficulty, status, collection])
  useEffect(() => {
    const bar = topicNav.current
    const active = bar?.querySelector<HTMLButtonElement>('button[aria-pressed=true]')
    if (!bar || !active || bar.scrollWidth <= bar.clientWidth) return
    const offset = active.getBoundingClientRect().left - bar.getBoundingClientRect().left
    if (offset < 0 || offset + active.offsetWidth > bar.clientWidth)
      bar.scrollLeft += offset + (active.offsetWidth - bar.clientWidth) / 2
  }, [topic, collection, problems.length])
  const selectedCollection = collections.find((c) => c.id === collection)
  const selectedTopic = topics.find((t) => t.id === topic)
  const libraryRoute = (id: CollectionId = collection) => {
    const next = new URLSearchParams()
    if (id) next.set('collection', id)
    if (topic) next.set('topic', topic)
    if (query) next.set('q', query)
    if (difficulty) next.set('difficulty', difficulty)
    if (status) next.set('status', status)
    if (view === 'list') next.set('view', view)
    return '/library' + (next.size ? '?' + next.toString() : '')
  }
  const currentRoute = libraryRoute()
  const { pool, filtered } = selectLessons(
    problems,
    progress,
    new URLSearchParams(currentRoute.split('?')[1]),
  )
  function rememberSelection() {
    window.history.replaceState(window.history.state, '', '#' + currentRoute)
  }
  const selectCollection = (id: CollectionId) => navigate(libraryRoute(id))
  const lessonRoute = (id: string) => '/lesson/' + id + '?from=' + encodeURIComponent(currentRoute)
  const bookmark = (id: string, title: string) => (
    <button
      className={'icon-button editorial-bookmark ' + (progress[id]?.bookmarked ? 'active' : '')}
      aria-label={(progress[id]?.bookmarked ? '取消收藏' : '收藏') + title}
      aria-pressed={Boolean(progress[id]?.bookmarked)}
      onClick={() =>
        void save(id, { bookmarked: !progress[id]?.bookmarked }).catch((e) => toast(e.message))
      }
    >
      <Bookmark size={18} fill={progress[id]?.bookmarked ? 'currentColor' : 'none'} />
    </button>
  )
  return (
    <div className="page illustrated-library">
      <header className="library-masthead">
        <div>
          <h1>算法图解</h1>
          <p>从一张图开始，读懂背后的思路。</p>
        </div>
        <a href="#/path">
          不知道从哪开始？
          <br />
          <strong>跟着学习路线读</strong>
        </a>
      </header>
      <div className="collection-picker" aria-label="学习题单">
        <button
          className={!collection ? 'active' : ''}
          aria-pressed={!collection}
          onClick={() => selectCollection('')}
        >
          全部课程 <span>{problems.length}</span>
        </button>
        {collections.map((c) => (
          <button
            key={c.id}
            className={collection === c.id ? 'active' : ''}
            aria-pressed={collection === c.id}
            onClick={() => selectCollection(c.id)}
          >
            {c.name} <span>{problems.filter((p) => inCollection(p, c.id)).length}</span>
          </button>
        ))}
      </div>
      {selectedCollection && (
        <p className="collection-description">{selectedCollection.description}</p>
      )}
      <nav ref={topicNav} className="library-topic-nav" aria-label="算法专题">
        <button
          className={!topic ? 'active' : ''}
          aria-pressed={!topic}
          onClick={() => setTopic('')}
        >
          全部 <small>{pool.length}</small>
        </button>
        {topics.map((t) => (
          <button
            key={t.id}
            className={topic === t.id ? 'active' : ''}
            aria-pressed={topic === t.id}
            onClick={() => setTopic(t.id)}
          >
            {t.name}
            <small>{pool.filter((p) => p.topic === t.id).length}</small>
          </button>
        ))}
      </nav>
      <div className="library-tools">
        <label className="editorial-search">
          <Search size={18} />
          <input
            aria-label="在题库中搜索"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="题目、算法或 LeetCode 编号"
          />
          {query && (
            <button onClick={() => setQuery('')} aria-label="清空搜索">
              ×
            </button>
          )}
        </label>
        <div className="library-selects">
          <select
            aria-label="筛选难度"
            value={difficulty}
            onChange={(e) => setDifficulty(e.target.value)}
          >
            <option value="">全部难度</option>
            <option value="easy">入门</option>
            <option value="medium">进阶</option>
            <option value="hard">挑战</option>
          </select>
          <select
            aria-label="筛选学习状态"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            <option value="">全部状态</option>
            <option value="unsolved">待练习</option>
            <option value="solved">已通过</option>
            <option value="bookmarked">已收藏</option>
          </select>
        </div>
        <div className="library-view-toggle" aria-label="显示方式">
          <button
            aria-label="图解视图"
            aria-pressed={view === 'gallery'}
            className={view === 'gallery' ? 'active' : ''}
            onClick={() => setView('gallery')}
          >
            <Grid2X2 size={18} />
          </button>
          <button
            aria-label="列表视图"
            aria-pressed={view === 'list'}
            className={view === 'list' ? 'active' : ''}
            onClick={() => setView('list')}
          >
            <List size={20} />
          </button>
        </div>
      </div>
      <div className="library-results-heading">
        <div>
          <h2>{selectedTopic?.name || selectedCollection?.name || '全部图解'}</h2>
          {selectedTopic && <p>{selectedTopic.description}</p>}
        </div>
        <span>{filtered.length} 道题 · 讲解 / 动画 / Go 练习</span>
      </div>
      {view === 'gallery' ? (
        <div className="problem-gallery">
          {filtered.slice(0, visible).map((p) => (
            <article className="illustrated-problem" key={p.id}>
              <a
                className="problem-art-link"
                onClick={rememberSelection}
                href={'#' + lessonRoute(p.id)}
                aria-label={'阅读' + p.title}
              >
                <LessonCover problem={p} />
                <span className="art-hover-label">进入图解</span>
              </a>
              <div className="problem-story-meta">
                <span>
                  {topicById[p.topic]?.name} · #{p.number}
                </span>
                {bookmark(p.id, p.title)}
              </div>
              <h3>
                <a onClick={rememberSelection} href={'#' + lessonRoute(p.id)}>
                  {p.title}
                </a>
              </h3>
              <p>{lessonDescription(p)}</p>
              <div className="problem-story-footer">
                <span className={'editorial-difficulty ' + p.difficulty}>
                  {difficultyNames[p.difficulty]}
                </span>
                <span>{p.minutes} 分钟</span>
                <span className={progress[p.id]?.solvedAt ? 'editorial-solved' : ''}>
                  {progress[p.id]?.solvedAt ? (
                    <>
                      <Check size={13} />
                      已通过
                    </>
                  ) : progress[p.id]?.read ? (
                    '已阅读'
                  ) : (
                    '待学习'
                  )}
                </span>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <div className="editorial-problem-list">
          <div className="editorial-list-head">
            <span>题目</span>
            <span>专题</span>
            <span>难度</span>
            <span>状态</span>
            <span>收藏</span>
          </div>
          {filtered.slice(0, visible).map((p) => (
            <div className="editorial-list-row" key={p.id}>
              <button
                onClick={() => {
                  rememberSelection()
                  navigate(lessonRoute(p.id))
                }}
              >
                <small>#{p.number}</small>
                <div>
                  <strong>{p.title}</strong>
                  <span>{p.englishTitle}</span>
                </div>
              </button>
              <span>{topicById[p.topic]?.name}</span>
              <span className={'editorial-difficulty ' + p.difficulty}>
                {difficultyNames[p.difficulty]}
              </span>
              <span className={progress[p.id]?.solvedAt ? 'editorial-solved' : ''}>
                {progress[p.id]?.solvedAt ? '已通过' : progress[p.id]?.read ? '已阅读' : '待学习'}
              </span>
              {bookmark(p.id, p.title)}
            </div>
          ))}
        </div>
      )}
      {!filtered.length && (
        <div className="empty-panel">
          <Search size={26} />
          <h3>暂时没有找到这道题</h3>
          <p>换一个关键词，或清除筛选条件试试。</p>
          <button
            className="button"
            onClick={() => {
              setQuery('')
              setTopic('')
              setDifficulty('')
              setStatus('')
              setCollection('')
              navigate('/library')
            }}
          >
            清除筛选
          </button>
        </div>
      )}
      {visible < filtered.length && (
        <div className="library-load-more">
          <span>
            已显示 {Math.min(visible, filtered.length)} / {filtered.length} 道
          </span>
          <button onClick={() => setVisible((v) => v + 24)}>继续浏览</button>
        </div>
      )}
    </div>
  )
}
