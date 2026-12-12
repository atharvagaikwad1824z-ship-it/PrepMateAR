import Icon from '../components/Icon'
import Logo from '../components/Logo'
import ThemeToggle from '../components/ThemeToggle'

const POINTS = [
  'Questions matched to your role and level',
  'Scored on a clear four-part rubric',
  'Track weak topics and progress over time',
]

export default function AuthLayout({ title, subtitle, footer, children }) {
  return (
    <div className="auth-page">
      <aside className="auth-aside">
        <Logo />
        <div>
          <h2>Practise interviews the smart way.</h2>
          <ul>
            {POINTS.map((point) => (
              <li key={point}>
                <Icon name="check" size={18} />
                <span>{point}</span>
              </li>
            ))}
          </ul>
        </div>
        <p className="auth-aside-foot">MCA Semester III Research Project</p>
      </aside>

      <main className="auth-main">
        <div className="auth-topbar">
          <span className="auth-mobile-logo">
            <Logo />
          </span>
          <ThemeToggle />
        </div>

        <div className="auth-card">
          <h1>{title}</h1>
          <p className="muted">{subtitle}</p>
          {children}
          <p className="auth-footer">{footer}</p>
        </div>
      </main>
    </div>
  )
}