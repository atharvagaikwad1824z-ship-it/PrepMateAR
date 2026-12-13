
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'

export default function HistoryPage() {
  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedInterview, setSelectedInterview] = useState(null)
  const [detailsLoading, setDetailsLoading] = useState(false)
  const [detailsError, setDetailsError] = useState('')

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setLoading(true)
        setError('')

        const response = await api.get('/api/performance/history')
        setHistory(response.data)
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          'Unable to load interview history. Please try again.'
        )
      } finally {
        setLoading(false)
      }
    }

    fetchHistory()
  }, [])

  const formatDate = (value) => {
    if (!value) return 'N/A'

    return new Date(value).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
    })
  }

  const viewDetails = async (sessionId) => {
    try {
      setDetailsLoading(true)
      setDetailsError('')
      setSelectedInterview(null)

      const response = await api.get(
        `/api/interviews/${sessionId}/details`
      )

      setSelectedInterview(response.data)
    } catch (err) {
      setDetailsError(
        err.response?.data?.detail ||
        'Unable to load interview details.'
      )
    } finally {
      setDetailsLoading(false)
    }
  }

  return (
    <div className="analytics-dashboard">
      <div className="page-header">
        <div>
          <h1>Interview History</h1>
          <p>Review your previous interview attempts and performance.</p>
        </div>

        <Link to="/interview/new" className="btn btn-primary">
          New Interview
        </Link>
      </div>

      {loading ? (
        <div className="dashboard-loading">
          <p>Loading interview history...</p>
        </div>
      ) : error ? (
        <div className="card">
          <p className="form-error">{error}</p>
          <button
            className="btn btn-secondary"
            onClick={() => window.location.reload()}
          >
            Try Again
          </button>
        </div>
      ) : history.length === 0 ? (
        <div className="card dashboard-no-data">
          <h3>No interview history yet</h3>
          <p>Complete your first mock interview to see your results here.</p>
          <Link to="/interview/new" className="btn btn-primary">
            Start Interview
          </Link>
        </div>
      ) : (
        <div className="card dashboard-section">
          <div className="dashboard-section-header">
            <div>
              <h2 className="card-title">Previous Attempts</h2>
              <p>{history.length} completed interview(s)</p>
            </div>
          </div>

          <div className="dashboard-table-wrapper">
            <table className="dashboard-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Job Role</th>
                  <th>Topic</th>
                  <th>Difficulty</th>
                  <th>Type</th>
                  <th>Questions</th>
                  <th>Score</th>
                  <th>Score Change</th>
                </tr>
              </thead>

              <tbody>
                {history.map((item) => (
                  <tr key={item.id}>
                    <td>{formatDate(item.recorded_at)}</td>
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
                    <td>
                      <span
                        className={
                          item.score_change > 0
                            ? 'score-positive'
                            : item.score_change < 0
                            ? 'score-negative'
                            : ''
                        }
                      >
                        {item.score_change == null
                          ? '—'
                          : `${item.score_change > 0 ? '+' : ''}${Number(
                              item.score_change
                            ).toFixed(2)}`}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="dashboard-list" style={{ marginTop: 24 }}>
            {history.map((item) => (
              <div className="topic-item" key={`weak-${item.id}`}>
                <div className="topic-item-heading">
                  <div>
                    <strong>Interview #{item.session_id}</strong>
                    <p>{item.job_role} · {item.topic}</p>
                    <p>{formatDate(item.recorded_at)}</p>
                  </div>

                  <span className="topic-score">
                    {Number(item.overall_score).toFixed(2)}/10
                  </span>
                </div>

                <p style={{ marginTop: 10, fontSize: '0.85rem' }}>
                  {item.weak_topics?.length
                    ? `Areas to improve: ${item.weak_topics.join(', ')}`
                    : 'No weak topics recorded.'}
                </p>

                <button
                  className="btn btn-secondary"
                  style={{ marginTop: 12 }}
                  onClick={() => viewDetails(item.session_id)}
                >
                  View Details
                </button>
              </div>
            ))}
          </div>

          {detailsLoading && (
            <div className="card" style={{ marginTop: 20 }}>
              <p>Loading interview details...</p>
            </div>
          )}

          {detailsError && (
            <div className="card" style={{ marginTop: 20 }}>
              <p className="form-error">{detailsError}</p>
            </div>
          )}

          {selectedInterview && (
            <div className="card interview-review" style={{ marginTop: 24 }}>
              <div className="topic-item-heading">
                <div>
                  <h2>Interview Review</h2>
                  <p>
                    {selectedInterview.job_role} · {selectedInterview.topic}
                  </p>
                </div>

                <button
                  className="btn btn-secondary"
                  onClick={() => setSelectedInterview(null)}
                >
                  Close
                </button>
              </div>

              <h3 style={{ marginTop: 16 }}>
                Overall Score: {Number(
                  selectedInterview.overall_score ?? 0
                ).toFixed(2)}/10
              </h3>

              {selectedInterview.questions?.map((question, index) => (
                <div
                  className="topic-item"
                  key={question.id}
                  style={{ marginTop: 16 }}
                >
                  <h3>
                    Question {index + 1}: {question.question_text}
                  </h3>

                  <p>
                    <strong>Topic:</strong> {question.topic}
                  </p>

                  {question.answer?.is_skipped ? (
                    <p className="score-negative">
                      Question skipped · Score: 0/10
                    </p>
                  ) : (
                    <div>
                      <h4>Your Answer</h4>
                      <p>
                        {question.answer?.answer_text || 'No answer available.'}
                      </p>
                    </div>
                  )}

                  {question.evaluation && (
                    <div style={{ marginTop: 12 }}>
                      <h4>
                        Evaluation: {question.evaluation.final_score}/10
                      </h4>

                      <p>{question.evaluation.detailed_feedback}</p>

                      <h4>Score Breakdown</h4>
                      <p>
                        Correctness: {question.evaluation.correctness_score}/10
                        <br />
                        Relevance: {question.evaluation.relevance_score}/10
                        <br />
                        Completeness: {question.evaluation.completeness_score}/10
                        <br />
                        Clarity: {question.evaluation.clarity_score}/10
                      </p>

                      {question.evaluation.positive_aspects?.length > 0 && (
                        <>
                          <h4>Positive Aspects</h4>
                          <ul>
                            {question.evaluation.positive_aspects.map(
                              (item, i) => <li key={i}>{item}</li>
                            )}
                          </ul>
                        </>
                      )}

                      {question.evaluation.missing_concepts?.length > 0 && (
                        <>
                          <h4>Missing Concepts</h4>
                          <ul>
                            {question.evaluation.missing_concepts.map(
                              (item, i) => <li key={i}>{item}</li>
                            )}
                          </ul>
                        </>
                      )}

                      {question.evaluation.suggested_improvements?.length > 0 && (
                        <>
                          <h4>Suggested Improvements</h4>
                          <ul>
                            {question.evaluation.suggested_improvements.map(
                              (item, i) => <li key={i}>{item}</li>
                            )}
                          </ul>
                        </>
                      )}
                    </div>
                  )}

                  {!question.answer && (
                    <p>No saved answer found.</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
