
import { useEffect, useState } from 'react'
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from 'recharts'

import api from '../services/api'
import { formatDate } from '../utils/dates'
import './DashboardPage.css'

export default function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null)
  const [performances, setPerformances] = useState([])
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadAnalytics() {
      try {
        setLoading(true)
        setError('')

        const results = await Promise.all([
          api.get('/api/analytics/dashboard'),
          api.get('/api/performance/'),
          api.get('/api/performance/history'),
        ])

        setAnalytics(results[0].data)
        setPerformances(results[1].data)
        setHistory(results[2].data)
      } catch (err) {
        console.error('Analytics error:', err)
        setError('Unable to load analytics. Please refresh the page.')
      } finally {
        setLoading(false)
      }
    }

    loadAnalytics()
  }, [])

  if (loading) {
    return (
      <div className="dashboard-loading">
        <span className="spinner" />
        <p className="muted">Loading analytics...</p>
      </div>
    )
  }

  const summary = analytics?.summary || {}

  const scoreTrend = (analytics?.score_trend || []).map((item) => ({
    ...item,
    date: new Date(item.recorded_at).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
    }),
  }))

  const stats = [
    {
      label: 'Total Interviews',
      value: summary.total_interviews ?? 0,
    },
    {
      label: 'Completed Interviews',
      value: summary.completed_interviews ?? 0,
    },
    {
      label: 'Average Score',
      value: `${Number(summary.average_score ?? 0).toFixed(2)}/10`,
    },
    {
      label: 'Best Score',
      value: `${Number(summary.best_score ?? 0).toFixed(2)}/10`,
    },
  ]

  return (
    <div className="analytics-dashboard">
      <div className="page-header">
        <h1>Analytics</h1>
        <p className="muted">
          Track your interview performance and monitor your progress.
        </p>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="stat-grid">
        {stats.map((stat) => (
          <div className="card stat-card" key={stat.label}>
            <p className="stat-label">{stat.label}</p>
            <p className="stat-value">{stat.value}</p>
          </div>
        ))}
      </div>

      <section className="card dashboard-section">
        <div className="dashboard-section-header">
          <div>
            <h2 className="card-title">Performance Trend</h2>
            <p className="muted">Your scores across completed interviews</p>
          </div>
        </div>

        {scoreTrend.length > 0 ? (
          <div className="dashboard-chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={scoreTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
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
                  formatter={(value) => [
                    `${Number(value).toFixed(2)}/10`,
                    'Score',
                  ]}
                />
                <Line
                  type="monotone"
                  dataKey="overall_score"
                  stroke="#6366f1"
                  strokeWidth={3}
                  dot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <p className="muted dashboard-no-data">
            Complete interviews to see your performance trend.
          </p>
        )}
      </section>

      <div className="dashboard-content-grid">
        <section className="card dashboard-section">
          <h2 className="card-title">Topic Performance</h2>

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
                          Math.max(0, Number(item.average_score) * 10)
                        )}%`,
                      }}
                    />
                  </div>

                  <div className="topic-item-footer">
                    <span className="muted">
                      {item.questions_answered} questions answered
                    </span>
                    <span className="badge">{item.strength_level}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="muted dashboard-no-data">
              No topic performance data available yet.
            </p>
          )}
        </section>

        <section className="card dashboard-section">
          <h2 className="card-title">Performance Summary</h2>

          <div className="dashboard-list">
            <div className="topic-item">
              <strong>Strong Topics</strong>
              <p className="muted">
                {performances.filter(
                  (item) => Number(item.average_score) >= 7
                ).length} topics performing well.
              </p>
            </div>

            <div className="topic-item">
              <strong>Topics to Improve</strong>
              <p className="muted">
                {performances.filter(
                  (item) => Number(item.average_score) < 6
                ).length} topics need more practice.
              </p>
            </div>

            <div className="topic-item">
              <strong>Questions Answered</strong>
              <p className="muted">
                {performances.reduce(
                  (total, item) =>
                    total + Number(item.questions_answered || 0),
                  0
                )} questions across tracked topics.
              </p>
            </div>
          </div>
        </section>
      </div>

      <section className="card dashboard-section">
        <h2 className="card-title">Interview Performance History</h2>

        {history.length > 0 ? (
          <div className="dashboard-table-wrapper">
            <table className="dashboard-table">
              <thead>
                <tr>
                  <th>Job Role</th>
                  <th>Topic</th>
                  <th>Difficulty</th>
                  <th>Questions</th>
                  <th>Score</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={item.id}>
                    <td>{item.job_role}</td>
                    <td>{item.topic}</td>
                    <td>{item.difficulty}</td>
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
            No interview history available yet.
          </p>
        )}
      </section>
    </div>
  )
}
