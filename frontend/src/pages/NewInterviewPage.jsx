
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../services/api'

export default function NewInterviewPage() {
  const navigate = useNavigate()

  const [options, setOptions] = useState(null)
  const [form, setForm] = useState({
    job_role: '',
    difficulty: '',
    topic: '',
    num_questions: 5,
    interview_type: 'Technical',
  })

  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadOptions = async () => {
      try {
        const response = await api.get('/api/interviews/options')
        setOptions(response.data)

        setForm((previous) => ({
          ...previous,
          job_role: response.data.job_roles[0],
          difficulty: response.data.difficulties[0],
          topic: response.data.topics[0],
          num_questions: response.data.question_counts[0],
          interview_type: response.data.interview_types[0],
        }))
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          'Unable to load interview options.'
        )
      } finally {
        setLoading(false)
      }
    }

    loadOptions()
  }, [])

  const handleChange = (event) => {
    const { name, value } = event.target

    setForm((previous) => ({
      ...previous,
      [name]: name === 'num_questions' ? Number(value) : value,
    }))
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setCreating(true)
    setError('')

    try {
      const response = await api.post('/api/interviews/', form)

      navigate(`/interview/${response.data.id}`)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        'Unable to create interview. Please try again.'
      )
    } finally {
      setCreating(false)
    }
  }

  if (loading) {
    return (
      <div className="dashboard-loading">
        <p>Loading interview options...</p>
      </div>
    )
  }

  if (!options) {
    return (
      <div className="card">
        <p className="form-error">{error}</p>
      </div>
    )
  }

  return (
    <div className="analytics-dashboard">
      <div className="page-header">
        <div>
          <h1>Start a New Interview</h1>
          <p>Configure your mock interview and prepare for success.</p>
        </div>
      </div>

      <div className="card dashboard-section">
        <h2 className="card-title">Interview Configuration</h2>
        <p>Select your preferences before starting.</p>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="job_role">Job Role</label>
            <select
              id="job_role"
              name="job_role"
              value={form.job_role}
              onChange={handleChange}
              required
            >
              {options.job_roles.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="difficulty">Difficulty</label>
            <select
              id="difficulty"
              name="difficulty"
              value={form.difficulty}
              onChange={handleChange}
              required
            >
              {options.difficulties.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="topic">Interview Topic</label>
            <select
              id="topic"
              name="topic"
              value={form.topic}
              onChange={handleChange}
              required
            >
              {options.topics.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="num_questions">Number of Questions</label>
            <select
              id="num_questions"
              name="num_questions"
              value={form.num_questions}
              onChange={handleChange}
              required
            >
              {options.question_counts.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="interview_type">Interview Type</label>
            <select
              id="interview_type"
              name="interview_type"
              value={form.interview_type}
              onChange={handleChange}
              required
            >
              {options.interview_types.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          {error && <p className="form-error">{error}</p>}

          <button
            type="submit"
            className="btn btn-primary"
            disabled={creating}
          >
            {creating ? 'Creating...' : 'Create Interview'}
          </button>
        </form>
      </div>
    </div>
  )
}
