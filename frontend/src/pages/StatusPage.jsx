import { useCallback, useEffect, useState } from 'react'
import { getHealth } from '../services/api'

export default function StatusPage() {
  const [state, setState] = useState({ loading: true, data: null, error: null })

  const checkBackend = useCallback(async () => {
    setState({ loading: true, data: null, error: null })
    try {
      const data = await getHealth()
      setState({ loading: false, data, error: null })
    } catch (err) {
      setState({
        loading: false,
        data: null,
        error: err.message || 'Unable to reach the backend',
      })
    }
  }, [])

  useEffect(() => {
    checkBackend()
  }, [checkBackend])

  const { loading, data, error } = state

  return (
    <main className="page">
      <section className="card">
        <p className="badge">Phase 1 · Setup</p>
        <h1 className="logo">
          Prep<span>Mate</span>
        </h1>
        <p className="subtitle">Intelligent Mock Interview and Performance Evaluation System</p>

        <div className="status-box">
          <h2>Backend Connection</h2>

          {loading && <p className="status status-loading">Checking backend…</p>}

          {error && (
            <p className="status status-error">
              ✗ Backend not reachable: {error}
            </p>
          )}

          {data && (
            <>
              <p className="status status-ok">✓ Connected to {data.service}</p>
              <ul className="details">
                <li><strong>Status:</strong> {data.status}</li>
                <li><strong>Version:</strong> {data.version}</li>
                <li><strong>Environment:</strong> {data.environment}</li>
                <li><strong>Server time:</strong> {new Date(data.timestamp).toLocaleString()}</li>
              </ul>
            </>
          )}

          <button className="btn" onClick={checkBackend} disabled={loading}>
            {loading ? 'Checking…' : 'Re-check connection'}
          </button>
        </div>
      </section>
    </main>
  )
}