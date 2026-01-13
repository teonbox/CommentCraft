import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000
})

export default {
  // Session management
  createSession(platform) {
    return api.post('/sessions/create', { platform })
  },
  
  listSessions() {
    return api.get('/sessions/list')
  },
  
  getSession(sessionId) {
    return api.get(`/sessions/${sessionId}`)
  },
  
  deleteSession(sessionId) {
    return api.delete(`/sessions/${sessionId}`)
  },
  
  generateTitle(sessionId) {
    return api.post(`/sessions/${sessionId}/generate-title`)
  },
  
  generateComment(sessionId, formData) {
    return api.post(`/sessions/${sessionId}/generate-comment`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },
  
  getGuide() {
    return api.get('/guide')
  }
}
