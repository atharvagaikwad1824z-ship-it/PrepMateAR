import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { FullPageSpinner } from './ui/Spinner'
import { useAuth } from '../hooks/useAuth'

export default function PublicOnlyRoute() {
  const { isAuthenticated, loading } = useAuth()
  const location = useLocation()

  if (loading) return <FullPageSpinner />

  if (isAuthenticated) {
    const target = location.state?.from?.pathname || '/dashboard'
    return <Navigate to={target} replace />
  }

  return <Outlet />
}