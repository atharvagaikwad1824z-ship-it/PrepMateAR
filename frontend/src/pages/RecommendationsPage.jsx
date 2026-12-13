
import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import './DashboardPage.css'

export default function RecommendationsPage() {
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [updating, setUpdating] = useState(null)
  const [error, setError] = useState('')

  const fetchRecommendations = useCallback(async () => {
    try {
      setLoading(true)
      setError('')
      const response = await api.get('/api/recommendations/')
      setRecommendations(response.data)
    } catch (err) {
      console.error(err)
      setError('Unable to load recommendations.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchRecommendations()
  }, [fetchRecommendations])

  async function generateRecommendations() {
    try {
      setGenerating(true)
      setError('')

      await api.post('/api/recommendations/generate')
      await fetchRecommendations()
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 'Could not generate recommendations.'
      )
    } finally {
      setGenerating(false)
    }
  }

  async function updateStatus(id, status) {
    try {
      setUpdating(id)
      setError('')

      await api.patch(`/api/recommendations/${id}/status`, { status })

      setRecommendations((previous) =>
        previous.filter((item) => item.id !== id)
      )
    } catch (err) {
      console.error(err)
      setError('Could not update recommendation. Please try again.')
    } finally {
      setUpdating(null)
    }
  }

  if (loading) {
    return (
      <div className="dashboard-loading">
        <span className="spinner" />
        <p className="muted">Loading recommendations...</p>
      </div>
    )
  }

  return (
    <div className="analytics-dashboard">
      <div className="page-header">
        <div>
          <h1>Recommendations</h1>
          <p className="muted">
            Personalized suggestions to improve your interview performance.
          </p>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <section className="card dashboard-section">
        <div className="dashboard-section-header">
          <div>
            <h2 className="card-title">Your Learning Plan</h2>
            <p className="muted">
              Focus on these areas to improve your scores.
            </p>
          </div>

          <button
            className="btn btn-primary"
            onClick={generateRecommendations}
            disabled={generating}
          >
            {generating ? 'Generating...' : 'Generate Recommendations'}
          </button>
        </div>

        {recommendations.length > 0 ? (
          <div className="dashboard-list">
            {recommendations.map((item) => (
              <div className="recommendation-item" key={item.id}>
                <div className="recommendation-heading">
                  <strong>{item.title}</strong>
                  <span className="badge">
                    Priority {item.priority}
                  </span>
                </div>

                <p className="muted">{item.description}</p>

                <p className="recommendation-meta">
                  {item.topic}
                  {item.subtopic ? ` | ${item.subtopic}` : ''}
                  {item.recommended_difficulty
                    ? ` | ${item.recommended_difficulty}`
                    : ''}
                </p>

                <div className="recommendation-actions">
                  <button
                    className="btn btn-primary btn-sm"
                    disabled={updating === item.id}
                    onClick={() => updateStatus(item.id, 'completed')}
                  >
                    {updating === item.id ? 'Updating...' : 'Mark Completed'}
                  </button>

                  <button
                    className="btn btn-ghost btn-sm"
                    disabled={updating === item.id}
                    onClick={() => updateStatus(item.id, 'dismissed')}
                  >
                    Dismiss
                  </button>

                  <Link
                    to="/interview/new"
                    className="btn btn-secondary btn-sm"
                  >
                    Practice Now
                  </Link>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="dashboard-no-data">
            <h3>No active recommendations</h3>
            <p className="muted">
              Generate recommendations based on your interview performance.
            </p>
          </div>
        )}
      </section>
    </div>
  )
}
