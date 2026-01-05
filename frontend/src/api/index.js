import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/#/login'
    }
    return Promise.reject(error)
  }
)

export default {
  // Auth
  login: (data) => api.post('/auth/login', data),
  
  // Users
  getCurrentUser: () => api.get('/users/me'),
  listUsers: () => api.get('/users/'),
  createUser: (data) => api.post('/users/', data),
  updateUser: (id, data) => api.put(`/users/${id}`, data),
  deleteUser: (id) => api.delete(`/users/${id}`),
  changePassword: (data) => api.post('/users/me/change-password', data),
  
  // Sessions
  createSession: (data) => api.post('/sessions/', data),
  listSessions: () => api.get('/sessions/'),
  getSession: (id) => api.get(`/sessions/${id}`),
  deleteSession: (id) => api.delete(`/sessions/${id}`),
  uploadImage: (id, file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/sessions/${id}/images`, formData)
  },
  cleanupSessions: () => api.post('/sessions/cleanup'),
  
  // Comments
  generateTitle: (data) => api.post('/comments/generate-title', data),
  generateComment: (data) => api.post('/comments/generate', data),
  
  // Prompts
  listPrompts: () => api.get('/prompts/'),
  getPrompt: (id) => api.get(`/prompts/${id}`),
  updatePrompt: (id, data) => api.put(`/prompts/${id}`, data),
  getPromptVersions: (id) => api.get(`/prompts/${id}/versions`),
  rollbackPrompt: (id, versionId) => api.post(`/prompts/${id}/rollback/${versionId}`)
}
