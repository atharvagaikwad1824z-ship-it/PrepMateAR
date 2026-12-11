import axios from 'axios'

// One shared Axios instance. Later phases will add the JWT token here.
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})

export const getHealth = async () => {
  const response = await api.get('/api/health')
  return response.data
}

export default api