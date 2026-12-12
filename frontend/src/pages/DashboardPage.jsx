
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'

import Icon from '../components/Icon'
import { useAuth } from '../hooks/useAuth'
import { formatDate, formatDateTime } from '../utils/dates'
import api from '../services/api'
import './DashboardPage.css'

export default function DashboardPage() {
  const { user } = useAuth()

  const [analytics, setAnalytics] = useState(null)
  const [performances, setPerformances] = useState([])
  const [history, setHistory] = useState([])
  const [recommendations, setRecommendations] = useState([])

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [updatingRecommendation, setUpdatingRecommendation] = useState(null)

  const firstName = user?.full_name?.split(' ')[0] ?? ''

  useEffect(() => {
    let active = true

    async function loadDashboard() {
      setLoading(true)
      setError('')

      const results = await Promise.allSettled([
        api.get('/api/analytics/dashboard'),
        api.get('/api/performance/'),
        api.get('/api/performance/history'),
        api.get('/api/recommendations/'),
      ])

      if (!active) return

      if (results[0].status === 'fulfilled') {
        setAnalytics(results[0].value.data)
      } else {
        setError('Unable to load dashboard analytics. Please refresh the page.')
      }

      if (results[1].status === 'fulfilled') {
        setPerformances(results[1].value.data)
      }

      if (results[2].status === 'fulfilled') {
        setHistory(results[2].value.data)
      }

      if (results[3].status === 'fulfilled') {
        setRecommendations(results[3].value.data)
      }

      setLoading(false)
    }

    loadDashboard()

    return () => {
      active = false
    }
  }, [])

  async function updateRecommendation(id, status) {
    setUpdatingRecommendation(id)
    setError('')

    try {
      await api.patch(
        `/api/recommendations/${id}/status`,
        { status },
      )

      // Remove completed or dismissed items from the active list.
      setRecommendations((previous) =>
        previous.filter((item) => item.id !== id),
      )
    } catch {
      setError('Could not update recommendation. Please try again.')
    } finally {
      setUpdatingRecommendation(null)
    }
  }

  const summary = analytics?.summary

  const weakTopics = performances.filter((item) => {
    const level = item.strength_level?.toLowerCase() ?? ''

    return (
      level.includes('weak') ||
      level.includes('developing') ||
      level.includes('needs improvement') ||
      item.average_score < 6
    )
  })

  const scoreTrend = [...(analytics?.score_trend ?? [])].map((item) => ({
    ...item,
    date: new Date(item.recorded_at).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
    }),
  }))

  const activeRecommendations = recommendations.filter(
    (item) => item.status === 'active',
  )

  const stats = [
    {
      label: 'Interviews attempted',
      value: summary?.total_interviews ?? 0,
      description: `${summary?.completed_interviews ?? 0} completed`,
    },
    {
      label: 'Average score',
      value: `${(summary?.average_score ?? 0).toFixed(2)}/10`,
      description: 'Across completed interviews',
    },
    {
      label: 'Highest score',
      value: `${(summary?.best_score ?? 0).toFixed(2)}/10`,
      description: 'Your personal best',
    },
    {
      label: 'Weak topics',
      value: weakTopics.length,
      description: 'Topics to improve',
    },
  ]

  if (loading) {
    return (
      <div className="dashboard-loading">
        <span className="spinner" />
        <p className="muted">Loading your dashboard...</p>
      </div>
    )
  }

  return (
    <div className="analytics-dashboard">

      {/* Page header */}
      <div className="page-header">
        <h1>Welcome, {firstName}!</h1>
        <p className="muted">
          Here is an overview of your interview preparation.
        </p>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Summary cards */}
      <div className="stat-grid">
        {stats.map((stat) => (
          <div className="card stat-card" key={stat.label}>
            <p className="stat-label">{stat.label}</p>
            <p className="stat-value">{stat.value}</p>
            <p className="muted dashboard-stat-description">
              {stat.description}
            </p>
          </div>
        ))}
      </div>

      {/* First-time user */}
      {(summary?.total_interviews ?? 0) === 0 && (
        <section className="card empty-state dashboard-empty">
          <div className="empty-icon">
            <Icon name="play" size={28} />
          </div>
          <h2>Start your interview preparation</h2>
          <p className="muted">
            Complete your first mock interview to see your scores,
            topic performance, progress and personalized recommendations here.
          </p>
          <Link to="/interview/new" className="btn btn-primary btn-lg">
            Start a mock interview
          </Link>
        </section>
      )}

      {/* Score trend */}
      <section className="card dashboard-section">
        <div className="dashboard-section-header">
          <div>
            <h2 className="card-title">Performance trend</h2>
            <p className="muted">
              Your scores across completed interviews
            </p>
          </div>
        </div>

        {scoreTrend.length > 0 ? (
          <div className="dashboard-chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={scoreTrend}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="var(--border)"
                />
                <XAxis
                  dataKey="date"
                  stroke="var(--text-muted)"
                  tick={{ fontSize: 12 }}
                />
                <YAxis
                  domain={[0, 10]}
                  stroke="var(--text-muted)"
                  tick={{ fontSize: 12 }}
                />
                <Tooltip
                  contentStyle={{
                    background: 'var(--surface)',
                    border: '1px solid var(--border)',
                    borderRadius: '10px',
                    color: 'var(--text)',
                  }}
                  formatter={(value) => [
                    `${Number(value).toFixed(2)}/10`,
                    'Score',
                  ]}
                  labelFormatter={(label) => `Date: ${label}`}
                />
                <Line
                  type="monotone"
                  dataKey="overall_score"
                  name="Score"
                  stroke="#6366f1"
                  strokeWidth={3}
                  dot={{ r: 5 }}
                  activeDot={{ r: 7 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="muted dashboard-no-data">
            Your performance chart will appear after completing an interview.
          </p>
        )}
      </section>

      {/* Topic performance and recommendations */}
      <div className="dashboard-content-grid">

        {/* Topic performance */}
        <section className="card dashboard-section">
          <div className="dashboard-section-header">
            <div>
              <h2 className="card-title">Topic performance</h2>
              <p className="muted">
                Your strongest and weakest areas
              </p>
            </div>
          </div>

          {performances.length > 0 ? (
            <div className="dashboard-list">
              {performances.map((item) => (
                <div className="topic-item" key={item.id}>
                  <div className="topic-item-heading">
                    <div>
                      <strong>{item.subtopic}</strong>
                      <p className="muted">{item.topic}</p>
                    </div>
                    <span className="topic-score">
                      {Number(item.average_score).toFixed(2)}/10
                    </span>
                  </div>

                  <div className="topic-progress">
                    <div
                      className="topic-progress-fill"
                      style={{
                        width: `${Math.min(
                          100,
                          Math.max(0, item.average_score * 10),
                        )}%`,
                      }}
                    />
                  </div>

                  <div className="topic-item-footer">
                    <span className="muted">
                      {item.questions_answered}{' '}
                      {item.questions_answered === 1
                        ? 'question'
                        : 'questions'}
                    </span>
                    <span className="badge">
                      {item.strength_level}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="muted dashboard-no-data">
              Topic performance will appear after answering questions.
            </p>
          )}
        </section>

        {/* Recommendations */}
        <section className="card dashboard-section">
          <div className="dashboard-section-header">
            <div>
              <h2 className="card-title">Recommended for you</h2>
              <p className="muted">Areas to focus on next</p>
            </div>
          </div>

          {activeRecommendations.length > 0 ? (
            <div className="dashboard-list">
              {activeRecommendations.map((item) => (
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
                      disabled={updatingRecommendation === item.id}
                      onClick={() =>
                        updateRecommendation(item.id, 'completed')
                      }
                    >
                      {updatingRecommendation === item.id
                        ? 'Updating...'
                        : 'Mark completed'}
                    </button>

                    <button
                      className="btn btn-ghost btn-sm"
                      disabled={updatingRecommendation === item.id}
                      onClick={() =>
                        updateRecommendation(item.id, 'dismissed')
                      }
                    >
                      Dismiss
                    </button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="muted dashboard-no-data">
              No pending recommendations. Keep practicing!
            </p>
          )}
        </section>
      </div>

      {/* Recent interview history */}
      <section className="card dashboard-section">
        <div className="dashboard-section-header">
          <div>
            <h2 className="card-title">Recent interview history</h2>
            <p className="muted">
              Your latest completed interviews
            </p>
          </div>
        </div>

        {history.length > 0 ? (
          <div className="dashboard-table-wrapper">
            <table className="dashboard-table">
              <thead>
                <tr>
                  <th>Job role</th>
                  <th>Topic</th>
                  <th>Difficulty</th>
                  <th>Type</th>
                  <th>Questions</th>
                  <th>Score</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {history.slice(0, 5).map((item) => (
                  <tr key={item.id}>
                    <td>{item.job_role}</td>
                    <td>{item.topic}</td>
                    <td>{item.difficulty}</td>
                    <td>{item.interview_type}</td>
                    <td>{item.questions_answered}</td>
                    <td>
                      <strong>
                        {Number(item.overall_score).toFixed(2)}/10
                      </strong>
                    </td>
                    <td>{formatDate(item.recorded_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="muted dashboard-no-data">
            No completed interviews to display yet.
          </p>
        )}
      </section>

      {/* Account information */}
      <section className="card dashboard-section">
        <h2 className="card-title">Your account</h2>
        <dl className="detail-list">
          <div>
            <dt>Name</dt>
            <dd>{user?.full_name}</dd>
          </div>
          <div>
            <dt>Email</dt>
            <dd>{user?.email}</dd>
          </div>
          <div>
            <dt>Member since</dt>
            <dd>{formatDate(user?.created_at)}</dd>
          </div>
          <div>
            <dt>Last login</dt>
            <dd>{formatDateTime(user?.last_login_at)}</dd>
          </div>
        </dl>
      </section>

    </div>
  )
}
