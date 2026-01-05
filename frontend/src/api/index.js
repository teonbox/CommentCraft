import api from './request'

export const authApi = {
  login(data) {
    return api.post('/auth/login', data)
  },
  logout() {
    return api.post('/auth/logout')
  }
}

export const userApi = {
  getCurrentUser() {
    return api.get('/users/me')
  },
  changePassword(data) {
    return api.post('/users/change-password', data)
  },
  listUsers() {
    return api.get('/users/list')
  },
  searchUsers(query) {
    return api.get('/users/search', { params: { query } })
  },
  createUser(data) {
    return api.post('/users/create', data)
  },
  updateUser(userId, data) {
    return api.put(`/users/${userId}`, data)
  },
  deleteUser(userId) {
    return api.delete(`/users/${userId}`)
  }
}

export const sessionApi = {
  createSession(data) {
    return api.post('/sessions/create', data)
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
  uploadImages(sessionId, files) {
    const formData = new FormData()
    files.forEach(file => {
      formData.append('files', file)
    })
    return api.post(`/sessions/upload-images/${sessionId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },
  generateTitle(sessionId) {
    return api.post('/sessions/generate-title', { session_id: sessionId })
  },
  generateComment(sessionId, description, commentType = 'positive') {
    return api.post('/sessions/generate-comment', {
      session_id: sessionId,
      description,
      comment_type: commentType
    })
  },
  cleanup() {
    return api.post('/sessions/cleanup')
  }
}

export const promptApi = {
  listPrompts() {
    return api.get('/prompts/list')
  },
  getPrompt(platform, promptType) {
    return api.get(`/prompts/${platform}/${promptType}`)
  },
  updatePrompt(platform, promptType, data) {
    return api.put(`/prompts/${platform}/${promptType}`, data)
  },
  getPromptVersions(platform, promptType) {
    return api.get(`/prompts/${platform}/${promptType}/versions`)
  },
  rollbackPrompt(versionId) {
    return api.post(`/prompts/rollback/${versionId}`)
  }
}
