import request from '../utils/request'

// Auth API
export const authAPI = {
  login(data) {
    return request.post('/auth/login', data)
  }
}

// User API
export const userAPI = {
  getCurrentUser() {
    return request.get('/users/me')
  },
  changePassword(data) {
    return request.post('/users/change-password', data)
  },
  listUsers() {
    return request.get('/users/')
  },
  searchUsers(query) {
    return request.get('/users/search', { params: { q: query } })
  },
  createUser(data) {
    return request.post('/users/', data)
  },
  updateUser(username, data) {
    return request.put(`/users/${username}`, data)
  },
  deleteUser(username) {
    return request.delete(`/users/${username}`)
  }
}

// Platform API
export const platformAPI = {
  listPlatforms() {
    return request.get('/platforms/')
  }
}

// Session API
export const sessionAPI = {
  createSession(data) {
    return request.post('/sessions/', data)
  },
  listSessions() {
    return request.get('/sessions/')
  },
  getSession(sessionId) {
    return request.get(`/sessions/${sessionId}`)
  },
  deleteSession(sessionId) {
    return request.delete(`/sessions/${sessionId}`)
  },
  uploadImages(sessionId, files) {
    const formData = new FormData()
    files.forEach(file => {
      formData.append('files', file)
    })
    return request.post(`/sessions/${sessionId}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  cleanupSessions(sessionId) {
    return request.post(`/sessions/${sessionId}/cleanup`)
  }
}

// Generate API
export const generateAPI = {
  generateTitle(data) {
    return request.post('/generate/title', data)
  },
  generateComment(data) {
    return request.post('/generate/comment', data)
  }
}

// Template API
export const templateAPI = {
  getTemplate(platform, type) {
    return request.get('/templates/', { params: { platform, type } })
  },
  updateTemplate(platform, type, data) {
    return request.put('/templates/', data, { params: { platform, type } })
  },
  getTemplateHistory(platform, type) {
    return request.get('/templates/history', { params: { platform, type } })
  },
  rollbackTemplate(templateId) {
    return request.post(`/templates/rollback/${templateId}`)
  }
}
