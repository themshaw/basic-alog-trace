import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import ErrorBoundary from './components/ErrorBoundary'
import './styles.css'
try {
  const preferences = JSON.parse(localStorage.getItem('algotrace-preferences') || '{}')
  if (preferences?.reducedMotion) document.documentElement.dataset.motion = 'reduced'
  if (preferences?.largeText) document.documentElement.dataset.text = 'large'
} catch {
  /* A damaged browser preference must not prevent local learning. */
}
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <App />
    </ErrorBoundary>
  </React.StrictMode>,
)
