import { Link } from 'react-router-dom'
import Icon from '../components/Icon'
import Logo from '../components/Logo'
import ThemeToggle from '../components/ThemeToggle'
import { useAuth } from '../hooks/useAuth'

const RUBRIC = [
  { label: 'Correctness', weight: 0.4, score: 8 },
  { label: 'Relevance', weight: 0.25, score: 9 },
  { label: 'Completeness', weight: 0.2, score: 7 },
  { label: 'Clarity', weight: 0.15, score: 8 },
]
const SAMPLE_FINAL = RUBRIC.reduce((sum, item) => sum + item.score * item.weight, 0)

const FEATURES = [
  {
    icon: 'target',
    title: 'Role-based questions',
    text: 'Pick a job role, topic, difficulty and interview type, and get questions that match.',
  },
  {
    icon: 'check',
    title: 'Rubric-based evaluation',
    text: 'Every answer is scored on correctness, relevance, completeness and clarity, with written feedback.',
  },
  {
    icon: 'chart',
    title: 'Transparent scoring',
    text: 'A fixed weighted formula turns the four criteria into one score out of 10.',
  },
  {
    icon: 'star',
    title: 'Weak topic detection',
    text: 'Find the concepts you keep missing, such as subqueries or window functions.',
  },
  {
    icon: 'clock',
    title: 'Progress tracking',
    text: 'Every attempt is saved, so you can compare sessions and see how you improve.',
  },
  {
    icon: 'shield',
    title: 'Private by design',
    text: 'Your interview history is visible only to you.',
  },
]

const STEPS = [
  { title: 'Configure', text: 'Choose role, topic, difficulty and length.' },
  { title: 'Answer', text: 'Respond to one question at a time.' },
  { title: 'Get evaluated', text: 'Receive scores, feedback and missing concepts.' },
  { title: 'Improve', text: 'Follow targeted recommendations and practise again.' },
]

export default function LandingPage() {
  const { isAuthenticated } = useAuth()

  return (
    <div>
      <header className="landing-nav">
        <div className="container">
          <Logo />
          <div className="nav-actions">
            <ThemeToggle />
            {isAuthenticated ? (
              <Link to="/dashboard" className="btn btn-primary btn-md">
                Go to dashboard
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn btn-ghost btn-md">
                  Log in
                </Link>
                <Link to="/register" className="btn btn-primary btn-md">
                  Get started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <section className="hero">
        <div className="container hero-grid">
          <div>
            <span className="badge">AI-powered interview preparation</span>
            <h1>
              Practise real interviews. <span className="gradient-text">Know exactly what to fix.</span>
            </h1>
            <p className="lead">
              PrepMate runs mock interviews for your target role, evaluates every answer against a clear
              rubric, and shows which topics need more work.
            </p>
            <div className="hero-actions">
              <Link to={isAuthenticated ? '/dashboard' : '/register'} className="btn btn-primary btn-lg">
                {isAuthenticated ? 'Go to dashboard' : 'Start practising free'}
              </Link>
              {!isAuthenticated && (
                <Link to="/login" className="btn btn-secondary btn-lg">
                  I already have an account
                </Link>
              )}
            </div>
          </div>

          <div className="sample-card" aria-label="Sample evaluation (illustration)">
            <div className="sample-head">
              <span className="badge">Sample report</span>
              <span className="sample-score">
                {SAMPLE_FINAL.toFixed(2)}
                <small>/10</small>
              </span>
            </div>
            <p className="sample-question">
              “Explain the difference between INNER JOIN and LEFT JOIN with an example.”
            </p>
            {RUBRIC.map((item) => (
              <div className="rubric-row" key={item.label}>
                <div className="rubric-label">
                  <span>{item.label}</span>
                  <span className="muted">
                    {item.score}/10 · {Math.round(item.weight * 100)}%
                  </span>
                </div>
                <div className="bar">
                  <span style={{ width: `${item.score * 10}%` }} />
                </div>
              </div>
            ))}
            <p className="sample-note">Illustration only. Live evaluation is added in a later build phase.</p>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <div className="section-head">
            <h2>Everything you need to prepare</h2>
            <p className="muted">One platform for practice, evaluation, feedback and progress.</p>
          </div>
          <div className="feature-grid">
            {FEATURES.map((feature) => (
              <article className="card" key={feature.title}>
                <div className="feature-icon">
                  <Icon name={feature.icon} />
                </div>
                <h3>{feature.title}</h3>
                <p className="muted">{feature.text}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <div className="section-head">
            <h2>How it works</h2>
          </div>
          <div className="steps">
            {STEPS.map((step, index) => (
              <div className="card step" key={step.title}>
                <span className="step-number">{index + 1}</span>
                <h3>{step.title}</h3>
                <p className="muted">{step.text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <footer className="landing-footer">
        <div className="container">
          <Logo />
          <p className="muted">MCA Semester III Research Project · Late Bhausaheb Hiray S.S. Trust’s Institute of Computer Application</p>
        </div>
      </footer>
    </div>
  )
}