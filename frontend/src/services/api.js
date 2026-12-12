import axios from 'axios'

const TOKEN_KEY = 'prepmate-token'

// Wrapper around localStorage. try/catch because storage can be blocked in private mode.
export const tokenStorage = {
  get() {
    try {
      return localStorage.getItem(TOKEN_KEY)
    } catch {
      return null
    }
  },
  set(token) {
    try {
      localStorage.setItem(TOKEN_KEY, token)
    } catch {
      /* ignore */
    }
  },
  clear() {
    try {
      localStorage.removeItem(TOKEN_KEY)
    } catch {
      /* ignore */
    }
  },
}

// Fired when the server rejects our token, so AuthProvider can log the user out
export const AUTH_EXPIRED_EVENT = 'prepmate:auth-expired'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  timeout: 15000,
})

// Attach the JWT to every request
api.interceptors.request.use((config) => {
  const token = tokenStorage.get()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// If the token is rejected (expired or invalid), clear it and tell the app
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const url = error.config?.url || ''
    const isAuthForm = url.includes('/api/auth/login') || url.includes('/api/auth/register')
    if (error.response?.status === 401 && !isAuthForm && tokenStorage.get()) {
      tokenStorage.clear()
      window.dispatchEvent(new Event(AUTH_EXPIRED_EVENT))
    }
    return Promise.reject(error)
  },
)

export const getHealth = async () => {
  const response = await api.get('/api/health')
  return response.data
}

export default api