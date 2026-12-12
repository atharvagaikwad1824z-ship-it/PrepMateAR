import { Link } from 'react-router-dom'

export default function ComingSoonPage({ title, phase, description }) {
  return (
    <div>
      <div className="page-header">
        <h1>{title}</h1>
      </div>
      <section className="card empty-state">
        <span className="badge">Coming in {phase}</span>
        <h2>This page is not built yet</h2>
        <p className="muted">{description}</p>
        <Link to="/dashboard" className="btn btn-secondary btn-md">
          Back to dashboard
        </Link>
      </section>
    </div>
  )
}