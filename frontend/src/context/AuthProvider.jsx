import { useCallback, useEffect, useMemo, useState } from 'react'
import { AuthContext } from './auth-context'
import { AUTH_EXPIRED_EVENT, tokenStorage } from '../services/api'
import * as authService from '../services/authService'

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  // If a token is saved, we must ask the server whether it is still valid
  // before deciding what to show. Until then, "loading" is true.
  const [loading, setLoading] = useState(() => Boolean(tokenStorage.get()))

  // Restore the session when the app starts (for example after a page refresh)
  useEffect(() => {
    if (!tokenStorage.get()) return undefined

    let cancelled = false
    authService
      .fetchCurrentUser()
      .then((currentUser) => {
        if (!cancelled) setUser(currentUser)
      })
      .catch(() => {
        // A 401 is handled by the Axios interceptor, which clears the token.
        // For other errors (e.g. server down) the user simply stays logged out.
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => {
      cancelled = true
    }
  }, [])

  // Log out if any request later discovers the token has expired
  useEffect(() => {
    const handleExpired = () => setUser(null)
    window.addEventListener(AUTH_EXPIRED_EVENT, handleExpired)
    return () => window.removeEventListener(AUTH_EXPIRED_EVENT, handleExpired)
  }, [])

  const login = useCallback(async (credentials) => {
    const data = await authService.loginUser(credentials)
    tokenStorage.set(data.access_token)
    setUser(data.user)
    return data.user
  }, [])

  const register = useCallback(async (details) => {
    const data = await authService.registerUser(details)
    tokenStorage.set(data.access_token)
    setUser(data.user)
    return data.user
  }, [])

  // JWTs are stateless, so logging out just means forgetting the token
  const logout = useCallback(() => {
    tokenStorage.clear()
    setUser(null)
  }, [])

  const value = useMemo(
    () => ({ user, loading, isAuthenticated: Boolean(user), login, register, logout }),
    [user, loading, login, register, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}