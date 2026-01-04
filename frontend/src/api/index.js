import api from './request'

/**
 * Authentication APIs
 */

// Login
export const login = (data) => {
  return api.post('/auth/login', data)
}

// Logout
export const logout = () => {
  return api.post('/auth/logout')
}

// Change password
export const changePassword = (data) => {
  return api.post('/auth/change-password', data)
}

/**
 * User APIs
 */

// List users (admin only)
export const listUsers = (search) => {
  const params = search ? { search } : {}
  return api.get('/users', { params })
}

// Create user (admin only)
export const createUser = (data) => {
  return api.post('/users', data)
}

// Update user (admin only)
export const updateUser = (userId, data) => {
  return api.put(`/users/${userId}`, data)
}

// Delete user (admin only)
export const deleteUser = (userId) => {
  return api.delete(`/users/${userId}`)
}

/**
 * Session APIs
 */

// List sessions
export const listSessions = () => {
  return api.get('/sessions')
}

// Create session
export const createSession = (data) => {
  return api.post('/sessions', data)
}

// Get session
export const getSession = (sessionId) => {
  return api.get(`/sessions/${sessionId}`)
}

// Delete session
export const deleteSession = (sessionId) => {
  return api.delete(`/sessions/${sessionId}`)
}

// Cleanup expired sessions
export const cleanupSessions = () => {
  return api.post('/sessions/cleanup')
}

/**
 * Message APIs
 */

// Get session messages
export const getSessionMessages = (sessionId) => {
  return api.get(`/messages/session/${sessionId}`)
}

/**
 * Generation APIs
 */

// Generate title
export const generateTitle = (formData) => {
  return api.post('/generate/title', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// Generate comment
export const generateComment = (formData) => {
  return api.post('/generate/comment', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

// Optimize comment
export const optimizeComment = (formData) => {
  return api.post('/generate/optimize', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * Prompt APIs (admin only)
 */

// List prompts
export const listPrompts = () => {
  return api.get('/prompts')
}

// Get prompt
export const getPrompt = (platform, promptType) => {
  return api.get(`/prompts/${platform}/${promptType}`)
}

// Update prompt
export const updatePrompt = (platform, promptType, data) => {
  return api.put(`/prompts/${platform}/${promptType}`, data)
}

// Get prompt history
export const getPromptHistory = (platform, promptType) => {
  return api.get(`/prompts/${platform}/${promptType}/history`)
}

// Rollback prompt
export const rollbackPrompt = (promptId) => {
  return api.post(`/prompts/rollback/${promptId}`)
}
