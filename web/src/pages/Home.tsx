import {
  ArrowRight,
  ArrowUpRight,
  Bookmark,
  BookOpen,
  ChevronLeft,
  ChevronRight,
  CircleCheck,
  Clock3,
  Compass,
  Footprints,
  Map,
  Play,
  RotateCcw,
} from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../state'
import { topics, topicById, difficultyNames } from '../topics'
import LessonCover from '../components/LessonCover'
import Cover from '../components/Cover'
import { routes } from '../collections'

const picks = [
  { number: 704, line: '为什么只看中间，就能排除一半？' },
  { number: 206, line: '调转一个箭头，怎样保住后半段？' },
  { number: 104, line: '怎样用两棵小树，量出整棵树的高度？' },
  { number: 3, line: '遇到重复字符，左边界该跳到哪里？' },
  { number: 42, line: '一格能装多少水，由哪一侧决定？' },
  { number: 70, line: '从最后一步倒推，上一脚可能踩在哪儿？' },
  { number: 1, line: '找两个数，为什么只需要查一个？' },
  { number: 20, line: '哪一个左括号应该最先被配对？' },
  { number: 200, line: '从一块陆地出发，怎样找到整座岛？' },
]

export function Home() {
  const { problems, progress, loading, error, refresh, save, toast } = useApp()
  const [group, setGroup] = useState(0)
  const records = Object.values(progress)
  const recent = records
    .filter((p) => p.lastViewedAt)
    .sort((a, b) => Date.parse(b.lastViewedAt!) - Date.parse(a.lastViewedAt!))[0]
  const current = problems.find((p) => p.id === recent?.problemId)
  const first = problems.find((p) => p.number === 704)
  const destination = current || first
  const due = records.filter(
    (p) => p.nextReviewAt && Date.parse(p.nextReviewAt) <= Date.now(),
  ).length
  return (
    <div className="page trail-home">
      {error && (
        <div className="error-banner">
          <span>本地课程暂时无法连接 · {error}</span>
          <button onClick={() => void refresh()}>重试</button>
        </div>
      )}
      <section aria-labelledby="trail-title" className="trail-hero">
        <img className="trail-view" alt="" fetchPriority="high" src="/foothills.png" />
        <div className="trail-intro">
          <div className="trail-tag">
            <Compass size={17} /> 算法探索手册
          </div>
          <h1 id="trail-title">
            看见算法的
            <span>
              每一步
              <svg viewBox="0 0 156 13" aria-hidden="true">
                <path
                  d="M3 10Q74 -1 153 6Q99 6 70 11"
                  fill="none"
                  stroke="#f59b48"
                  strokeWidth="4"
                  strokeLinecap="round"
                />
              </svg>
            </span>
          </h1>
          <p>从一幅动态图开始，读懂思路，亲手写出解法。</p>
          <div className="trail-actions">
            <a
              href={destination ? '#/lesson/' + destination.id : '#/basics'}
              className="button primary"
            >
              <Play size={15} fill="currentColor" />
              {current ? '继续学习' : '开始第一课'}
            </a>
            <a href="#/path">
              <Map size={17} />
              学习路线
              <ArrowRight size={15} />
            </a>
          </div>
        </div>
      </section>
      <div className="trail-status">
        <a className="trail-resume" href={destination ? '#/lesson/' + destination.id : '#/basics'}>
          <span className="trail-steps">
            <Footprints size={19} />
          </span>
          <span>{current ? '上次学到' : '推荐起点'}</span>
          <strong>{destination?.title || '从零开始'}</strong>
          <ChevronRight size={16} />
        </a>
        <div className="trail-stats">
          <a href="#/review?tab=all">
            <BookOpen size={17} />
            已阅读 <b>{records.filter((p) => p.read).length}</b>
          </a>
          <a href="#/library?status=solved">
            <CircleCheck size={17} />
            已通过 <b>{records.filter((p) => p.solvedAt).length}</b>
          </a>
          <a href="#/review">
            <RotateCcw size={16} />
            待复习 <b>{due}</b>
          </a>
        </div>
      </div>
      <section aria-labelledby="picks-title">
        <div className="trail-section">
          <h2 id="picks-title">精选图解</h2>
          <div className="pick-controls">
            <button aria-label="上一组图解" onClick={() => setGroup((group + 2) % 3)}>
              <ChevronLeft size={17} />
            </button>
            <button aria-label="下一组图解" onClick={() => setGroup((group + 1) % 3)}>
              <ChevronRight size={17} />
            </button>
            <a href="#/library">
              全部 {problems.length} 道 <ArrowRight size={15} />
            </a>
          </div>
        </div>
        {loading ? (
          <div className="empty-panel">正在读取本地课程…</div>
        ) : (
          <div className="pick-grid" key={group}>
            {picks.slice(group * 3, group * 3 + 3).map(({ number, line }) => {
              const p = problems.find((p) => p.number === number)
              if (!p) return null
              const saved = progress[p.id]?.bookmarked
              return (
                <article className="pick" key={number}>
                  <a className="pick-main" href={'#/lesson/' + p.id}>
                    <div className="pick-art">
                      {group === 0 ? <Cover number={number} /> : <LessonCover problem={p} />}
                      <span className="pick-label">{topicById[p.topic].name}</span>
                      <span className="pick-open">
                        <ArrowUpRight size={17} />
                      </span>
                    </div>
                    <div className="pick-text">
                      <h3>{p.title}</h3>
                      <p>{line}</p>
                      <div>
                        <span className={'level ' + p.difficulty}>
                          {difficultyNames[p.difficulty]}
                        </span>
                        <i />
                        <Clock3 size={14} />
                        {p.minutes} 分钟
                        <i />#{p.number}
                      </div>
                    </div>
                  </a>
                  <button
                    className="pick-save"
                    aria-label={(saved ? '取消收藏' : '收藏') + p.title}
                    aria-pressed={!!saved}
                    onClick={() =>
                      void save(p.id, { bookmarked: !saved }).catch((e) => toast(e.message))
                    }
                  >
                    <Bookmark size={18} fill={saved ? 'currentColor' : 'none'} />
                  </button>
                </article>
              )
            })}
          </div>
        )}
      </section>
      <section aria-labelledby="route-title">
        <div className="trail-section">
          <h2 id="route-title">选一条学习路线</h2>
          <a href="#/path">
            查看路线 <ArrowRight size={15} />
          </a>
        </div>
        <div className="trail-routes">
          {routes.map((c, i) => {
            const count = problems.filter(
              (p) =>
                (c.numbers as readonly number[]).includes(p.number) && progress[p.id]?.solvedAt,
            ).length
            return (
              <a key={c.id} href={'#/library?collection=' + c.id}>
                <small>
                  0{i + 1} / {c.numbers.length} 题
                </small>
                <h3>
                  {c.name}
                  <ArrowUpRight size={20} />
                </h3>
                <p>{c.description}</p>
                <div>
                  <progress max={c.numbers.length} value={count} />
                  {count} / {c.numbers.length} 已通过
                </div>
              </a>
            )
          })}
        </div>
      </section>
      <section aria-labelledby="topic-title">
        <div className="trail-section">
          <h2 id="topic-title">按专题探索</h2>
          <a href="#/basics">
            从零开始 <ArrowRight size={15} />
          </a>
        </div>
        <div className="trail-topics">
          {topics.map((t, i) => (
            <a key={t.id} href={'#/library?topic=' + t.id}>
              <span>{String(i + 1).padStart(2, '0')}</span>
              {t.name}
              <small>{problems.filter((p) => p.topic === t.id).length} 题</small>
            </a>
          ))}
        </div>
      </section>
    </div>
  )
}
