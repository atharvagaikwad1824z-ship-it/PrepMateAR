import api from './api'

export async function registerUser({ email, password, fullName }) {
  const { data } = await api.post('/api/auth/register', {
    email,
    password,
    full_name: fullName,
  })
  return data
}

export async function loginUser({ email, password }) {
  // The backend login endpoint expects form data (OAuth2 standard).
  // The field is called "username" but it holds the email address.
  const body = new URLSearchParams({ username: email, password })
  const { data } = await api.post('/api/auth/login', body, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
  return data
}

export async function fetchCurrentUser() {
  const { data } = await api.get('/api/auth/me')
  return data
}