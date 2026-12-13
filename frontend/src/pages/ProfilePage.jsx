
import { useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import api from '../services/api'
import './DashboardPage.css'
import './ProfilePage.css'

const JOB_ROLES = [
  'Data Analyst',
  'Software Developer',
  'Frontend Developer',
  'Backend Developer',
  'Python Developer',
  'Java Developer',
  'Full Stack Developer',
  'QA Engineer',
  'Business Analyst',
]

const EXPERIENCE_LEVELS = [
  'Student',
  'Fresher',
  '1-3 years',
  '3+ years',
]

const TOPICS = [
  'SQL',
  'Python',
  'JavaScript',
  'Java',
  'C/C++',
  'Data Structures and Algorithms',
  'DBMS',
  'Operating Systems',
  'Computer Networks',
  'Excel',
  'Statistics',
  'Power BI',
  'Data Visualization',
  'Software Testing',
]

export default function ProfilePage() {
  const { user } = useAuth()

  const [form, setForm] = useState({
    full_name: '',
    target_role: '',
    experience_level: '',
    education: '',
    bio: '',
    preferred_topics: [],
  })

  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  useEffect(() => {
    async function loadProfile() {
      try {
        const response = await api.get('/api/users/profile')
        const { user: userData, profile } = response.data

        setForm({
          full_name: userData.full_name || '',
          target_role: profile.target_role || '',
          experience_level: profile.experience_level || '',
          education: profile.education || '',
          bio: profile.bio || '',
          preferred_topics: profile.preferred_topics || [],
        })
      } catch (err) {
        console.error(err)
        setError('Unable to load your profile.')
      } finally {
        setLoading(false)
      }
    }

    loadProfile()
  }, [])

  function handleChange(event) {
    const { name, value } = event.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }))

    setSuccess('')
  }

  function handleTopicChange(topic) {
    setForm((previous) => ({
      ...previous,
      preferred_topics: previous.preferred_topics.includes(topic)
        ? previous.preferred_topics.filter((item) => item !== topic)
        : [...previous.preferred_topics, topic],
    }))

    setSuccess('')
  }

  async function handleSubmit(event) {
    event.preventDefault()

    try {
      setSaving(true)
      setError('')
      setSuccess('')

      const response = await api.put('/api/users/profile', form)

      const { user: updatedUser, profile } = response.data

      setForm({
        full_name: updatedUser.full_name || '',
        target_role: profile.target_role || '',
        experience_level: profile.experience_level || '',
        education: profile.education || '',
        bio: profile.bio || '',
        preferred_topics: profile.preferred_topics || [],
      })

      setSuccess('Profile updated successfully!')
    } catch (err) {
      console.error(err)
      setError(
        err.response?.data?.detail || 'Unable to update profile.'
      )
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="dashboard-loading">
        <span className="spinner" />
        <p className="muted">Loading your profile...</p>
      </div>
    )
  }

  return (
    <div className="analytics-dashboard">
      <div className="page-header">
        <h1>My Profile</h1>
        <p className="muted">
          Manage your personal information and interview preferences.
        </p>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      <form onSubmit={handleSubmit}>
        <section className="card dashboard-section profile-section">
          <h2 className="card-title">Personal Information</h2>

          <div className="profile-form-grid">
            <div className="profile-field">
              <label>Full Name</label>
              <input
                type="text"
                name="full_name"
                value={form.full_name}
                onChange={handleChange}
                minLength={2}
                maxLength={100}
                required
              />
            </div>

            <div className="profile-field">
              <label>Email Address</label>
              <input
                type="email"
                value={user?.email || ''}
                disabled
              />
              <small className="muted">Email cannot be changed here.</small>
            </div>
          </div>
        </section>

        <section className="card dashboard-section profile-section">
          <h2 className="card-title">Career Information</h2>

          <div className="profile-form-grid">
            <div className="profile-field">
              <label>Target Job Role</label>
              <select
                name="target_role"
                value={form.target_role}
                onChange={handleChange}
              >
                <option value="">Select target role</option>
                {JOB_ROLES.map((role) => (
                  <option key={role} value={role}>{role}</option>
                ))}
              </select>
            </div>

            <div className="profile-field">
              <label>Experience Level</label>
              <select
                name="experience_level"
                value={form.experience_level}
                onChange={handleChange}
              >
                <option value="">Select experience</option>
                {EXPERIENCE_LEVELS.map((level) => (
                  <option key={level} value={level}>{level}</option>
                ))}
              </select>
            </div>

            <div className="profile-field profile-full-width">
              <label>Education</label>
              <input
                type="text"
                name="education"
                value={form.education}
                onChange={handleChange}
                maxLength={150}
                placeholder="e.g. B.Sc. Information Technology"
              />
            </div>

            <div className="profile-field profile-full-width">
              <label>About Me</label>
              <textarea
                name="bio"
                value={form.bio}
                onChange={handleChange}
                maxLength={1000}
                rows={4}
                placeholder="Tell us about yourself..."
              />
              <small className="muted">
                {form.bio.length}/1000 characters
              </small>
            </div>
          </div>
        </section>

        <section className="card dashboard-section profile-section">
          <h2 className="card-title">Preferred Topics</h2>
          <p className="muted">
            Select the topics you want to practice.
          </p>

          <div className="profile-topics">
            {TOPICS.map((topic) => (
              <label className="profile-topic" key={topic}>
                <input
                  type="checkbox"
                  checked={form.preferred_topics.includes(topic)}
                  onChange={() => handleTopicChange(topic)}
                />
                <span>{topic}</span>
              </label>
            ))}
          </div>

          <p className="muted profile-topic-count">
            {form.preferred_topics.length}/14 topics selected
          </p>
        </section>

        <div className="profile-save">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={saving}
          >
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </div>
      </form>
    </div>
  )
}
