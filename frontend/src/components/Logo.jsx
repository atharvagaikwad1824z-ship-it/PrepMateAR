import { Link } from 'react-router-dom'

export default function Logo({ to = '/' }) {
  return (
    <Link to={to} className="logo-link" aria-label="PrepMate home">
      <span className="logo-mark">P</span>
      <span className="logo-text">
        Prep<span>Mate</span>
      </span>
    </Link>
  )
}