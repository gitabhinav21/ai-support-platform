import axios from 'axios'

// Base API client pointing to our FastAPI backend
const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Automatically add JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Auth API calls
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
}

// Chat API calls
export const chatAPI = {
  sendMessage: (data) => api.post('/chat/message', data),
  getHistory: (conversationId) => api.get(`/chat/history/${conversationId}`)
}

export default api