import { useEffect, useRef, useState } from 'react'
import { CircleHelp, Clock3, LockKeyhole, Moon, RefreshCw, Sun, X } from 'lucide-react'
import Shield from './Shield'

const popup = window.location.protocol === 'chrome-extension:'
const endpoint = popup ? 'http://127.0.0.1:8000/api/status' : '/api/status'

const labels = {
  pending: ['Checking…', 'Looking for an active VPN tunnel.'],
  connected: ['Connected', 'VPN activity detected on this device.'],
  disconnected: ['Not connected', 'No active VPN tunnel detected.'],
  error: ['Unavailable', 'Check that the local server is running, then try again.'],
}

function readTheme() {
  try {
    return localStorage.getItem('theme') === 'light' ? 'light' : 'dark'
  } catch {
    return 'dark'
  }
}

function Header({ theme, setTheme }) {
  const dialog = useRef(null)
  const next = theme === 'dark' ? 'light' : 'dark'
  const toggle = () => {
    setTheme(next)
    try {
      localStorage.setItem('theme', next)
    } catch {
      // This session can still switch themes without persistent storage.
    }
  }

  return (
    <header>
      <div className="topbar">
        <div className="brand"><img src="./favicon.svg" alt="" width="33" height="36" />VPN Detector</div>
        <div className="actions">
          <button className="help" onClick={() => dialog.current.showModal()} aria-haspopup="dialog">
            <CircleHelp size={18} /><span>How it works</span>
          </button>
          <button className="theme" onClick={toggle} aria-label={`Switch to ${next} mode`}>
            {theme === 'dark' ? <Sun size={20} /> : <Moon size={19} />}
          </button>
        </div>
      </div>
      <dialog ref={dialog} aria-labelledby="help-title">
        <button className="close" aria-label="Close" onClick={() => dialog.current.close()}><X size={20} /></button>
        <h2 id="help-title">How it works</h2>
        <p>VPN Detector checks the computer running the local server. It looks for a connected VPN profile or an active tunnel using network interfaces and routes.</p>
        <p>Split tunnels and mesh networks can count as connected. Router VPNs and browser proxies may be invisible to this check.</p>
        <p>The check runs on this computer. Only the result reaches this page. IP addresses and device details stay out of the response.</p>
      </dialog>
    </header>
  )
}

export default function App() {
  const [theme, setTheme] = useState(readTheme)
  const [attempt, setAttempt] = useState(0)
  const [result, setResult] = useState({ state: 'pending' })

  useEffect(() => {
    const controller = new AbortController()
    let active = true
    const timeout = setTimeout(() => controller.abort(), 10000)
    async function check() {
      try {
        const response = await fetch(endpoint, { signal: controller.signal, cache: 'no-store', credentials: 'omit', redirect: 'error', referrerPolicy: 'no-referrer' })
        if (!response.ok) throw new Error()
        const { status } = await response.json()
        if (status !== 'Connected' && status !== 'Not connected') throw new Error()
        if (active) setResult({ state: status === 'Connected' ? 'connected' : 'disconnected', time: new Date() })
      } catch {
        if (active) setResult({ state: 'error', time: new Date() })
      } finally {
        clearTimeout(timeout)
      }
    }
    // Skip a development StrictMode mount that has already been cleaned up.
    queueMicrotask(() => { if (active) check() })
    return () => {
      active = false
      clearTimeout(timeout)
      controller.abort()
    }
  }, [attempt])

  const { state, time } = result
  const [title, description] = labels[state]
  const pending = state === 'pending'
  function refresh() {
    setResult({ state: 'pending' })
    setAttempt(n => n + 1)
  }

  return (
    <div className="page" data-theme={theme} data-popup={popup}>
      <Header theme={theme} setTheme={setTheme} />
      <main>
        <article className="monitor" data-status={state}>
          <div className="body">
            <Shield state={state} />
            <div className="copy">
              <div className="eyebrow"><span />VPN status</div>
              <div role="status" aria-atomic="true">
                <h1>{title}</h1>
                <p>{description}</p>
              </div>
              <button className="check" onClick={refresh} disabled={pending}>
                <RefreshCw size={18} strokeWidth={2.3} />
                {pending ? 'Checking…' : state === 'error' ? 'Try again' : 'Check again'}
              </button>
            </div>
          </div>
          <footer>
            <span><Clock3 size={16} />{pending ? 'Checking now' : state === 'error' ? 'Last attempt' : 'Last checked'}
              {time && <time dateTime={time.toISOString()} title={time.toLocaleString()}>{time.toLocaleTimeString()}</time>}
            </span>
            <span><LockKeyhole size={16} />Local check</span>
          </footer>
        </article>
      </main>
    </div>
  )
}
