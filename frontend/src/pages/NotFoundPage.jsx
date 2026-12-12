import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="fullpage-center">
      <div className="not-found">
        <p className="not-found-code">404</p>
        <h1>Page not found</h1>
        <p className="muted">The page you are looking for does not exist.</p>
        <Link to="/" className="btn btn-primary btn-md">
          Go to home
        </Link>
      </div>
    </div>
  )
}