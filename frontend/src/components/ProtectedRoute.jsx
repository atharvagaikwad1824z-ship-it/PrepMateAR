import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { FullPageSpinner } from './ui/Spinner'
import { useAuth } from '../hooks/useAuth'

export default function ProtectedRoute() {
  const { isAuthenticated, loading } = useAuth()
  const location = useLocation()

  if (loading) return <FullPageSpinner />

  if (!isAuthenticated) {
    // Remember where the user wanted to go, so we can send them back after login
    return <Navigate to="/login" replace state={{ from: location }} />
  }

  return <Outlet />
}