import { useRoute, Provider } from './state'
import { Layout } from './components/Layout'
import { Home } from './pages/Home'
import { lazy, Suspense, useEffect } from 'react'
const Library = lazy(() => import('./pages/Library'))
const Path = lazy(() => import('./pages/Path'))
const Workspace = lazy(() => import('./pages/Workspace'))
const Review = lazy(() => import('./pages/Review'))
const Settings = lazy(() => import('./pages/Settings'))
const Basics = lazy(() => import('./pages/Basics'))
function Routes() {
  const route = useRoute()
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }, [route])
  let content
  if (route.startsWith('/lesson/'))
    content = (
      <Workspace
        key={route.split('?')[0]}
        id={decodeURIComponent(route.split('/')[2].split('?')[0])}
        route={route}
      />
    )
  else if (route.startsWith('/library')) content = <Library route={route} />
  else if (route === '/path') content = <Path />
  else if (route === '/review') content = <Review route={route} key={route} />
  else if (route === '/settings') content = <Settings />
  else if (route === '/basics') content = <Basics />
  else content = <Home />
  return (
    <Layout route={route}>
      <Suspense
        fallback={
          <div className="page loading-state">
            <span className="loading-orbit" />
            正在打开学习空间…
          </div>
        }
      >
        {content}
      </Suspense>
    </Layout>
  )
}
export default function App() {
  return (
    <Provider>
      <a
        className="skip-link"
        href="#main-content"
        onClick={(e) => {
          e.preventDefault()
          const main = document.getElementById('main-content')
          main?.focus()
          main?.scrollIntoView()
        }}
      >
        跳到主要内容
      </a>
      <Routes />
    </Provider>
  )
}
