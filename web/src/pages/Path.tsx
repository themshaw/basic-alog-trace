import { topicInsight } from '../learning/principles'
import { ArrowUpRight, Check, BookOpen } from 'lucide-react'
import { useApp } from '../state'
import { topics } from '../topics'
const phases = [
  {
    title: '先建立直觉',
    subtitle: '从数据的排列、查找与移动开始',
    ids: ['array', 'two-pointers', 'prefix-sum', 'binary-search'],
  },
  {
    title: '让结构帮你思考',
    subtitle: '理解如何保留信息、组织连接与选择顺序',
    ids: ['sliding-window', 'linked-list', 'stack', 'heap'],
  },
  {
    title: '走进分支与连接',
    subtitle: '学习系统地探索，不遗漏，也不重复',
    ids: ['tree', 'trie', 'graph', 'backtracking'],
  },
  { title: '找到更好的选择', subtitle: '用已经知道的答案，推导新的答案', ids: ['dp', 'greedy'] },
  {
    title: '理解底层与工程组合',
    subtitle: '从数的表示到有约束的数据结构',
    ids: ['bit', 'math', 'design'],
  },
]
export default function Path() {
  const { problems, progress } = useApp()
  return (
    <div className="page path-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">5 个阶段 · 17 个专题</span>
          <h1>学习路线</h1>
          <p>从一个数组出发，逐步学会组织数据、探索分支和推导最优解。</p>
        </div>
      </div>
      <a href="#/basics" className="beginner-banner">
        <span className="beginner-icon">
          <BookOpen size={24} />
        </span>
        <div>
          <span className="eyebrow">开始之前 · 给完全的新手</span>
          <h3>算法是什么？代码为什么会“变快”？</h3>
          <p>用 10 个小章节，补齐学习前的直觉。不需要任何算法基础。</p>
        </div>
        <span className="button subtle">
          进入基础课 <ArrowUpRight size={14} />
        </span>
      </a>
      <div className="reading-collections">
        <a href="#/library?collection=starter">
          <strong>零基础起步 · 30题</strong>
          <span>先掌握下标、边界和基本结构</span>
        </a>
        <a href="#/library?collection=interview">
          <strong>面试核心 · 120题</strong>
          <span>按经典模式串联复习</span>
        </a>
      </div>
      <div className="learning-path">
        {phases.map((phase, i) => (
          <section className="path-phase" key={phase.title}>
            <div className="phase-marker">{String(i + 1).padStart(2, '0')}</div>
            <div className="phase-content">
              <div className="phase-heading">
                <h2>{phase.title}</h2>
                <p>{phase.subtitle}</p>
              </div>
              <div className="path-topics">
                {phase.ids.map((id) => {
                  const t = topics.find((x) => x.id === id)!
                  const list = problems.filter((p) => p.topic === id)
                  const complete = list.filter((p) => progress[p.id]?.solvedAt).length
                  return (
                    <a href={'#/library?topic=' + id} className="path-topic" key={id}>
                      <div className="path-topic-top">
                        <span className="path-topic-icon" style={{ color: t.color }}>
                          {complete === list.length && list.length > 0 ? (
                            <Check size={20} />
                          ) : (
                            <span>{String(topics.indexOf(t) + 1).padStart(2, '0')}</span>
                          )}
                        </span>
                        <span>
                          {complete}/{list.length} 已通过
                        </span>
                      </div>
                      <h3>{t.name}</h3>
                      <p>{topicInsight(t.id)}</p>
                      <div className="progress-track">
                        <span
                          style={{
                            width: (list.length ? (complete / list.length) * 100 : 0) + '%',
                          }}
                        />
                      </div>
                    </a>
                  )
                })}
              </div>
            </div>
          </section>
        ))}
      </div>
      <div className="path-note">路线是一份引导。你随时可以回头、跳转，或多停留一会儿。</div>
    </div>
  )
}
