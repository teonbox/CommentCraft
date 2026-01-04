import { createStore } from 'vuex'

export default createStore({
  state: {
    // User authentication
    user: null,
    token: null,
    isAuthenticated: false,
    
    // Current session
    currentSession: null,
    
    // Session list
    sessions: [],
    
    // Loading states
    loading: false,
    
    // Error states
    error: null
  },
  
  mutations: {
    // Authentication mutations
    SET_USER(state, user) {
      state.user = user
      state.isAuthenticated = !!user
    },
    
    SET_TOKEN(state, token) {
      state.token = token
      if (token) {
        localStorage.setItem('token', token)
      } else {
        localStorage.removeItem('token')
      }
    },
    
    // Session mutations
    SET_CURRENT_SESSION(state, session) {
      state.currentSession = session
    },
    
    SET_SESSIONS(state, sessions) {
      state.sessions = sessions
    },
    
    ADD_SESSION(state, session) {
      state.sessions.unshift(session)
    },
    
    UPDATE_SESSION(state, session) {
      const index = state.sessions.findIndex(s => s.id === session.id)
      if (index !== -1) {
        state.sessions.splice(index, 1, session)
      }
    },
    
    REMOVE_SESSION(state, sessionId) {
      state.sessions = state.sessions.filter(s => s.id !== sessionId)
    },
    
    // Loading mutations
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    
    // Error mutations
    SET_ERROR(state, error) {
      state.error = error
    },
    
    CLEAR_ERROR(state) {
      state.error = null
    }
  },
  
  actions: {
    // Login action
    login({ commit }, { user, token }) {
      commit('SET_USER', user)
      commit('SET_TOKEN', token)
      localStorage.setItem('user', JSON.stringify(user))
    },
    
    // Logout action
    logout({ commit }) {
      commit('SET_USER', null)
      commit('SET_TOKEN', null)
      commit('SET_CURRENT_SESSION', null)
      commit('SET_SESSIONS', [])
      localStorage.removeItem('user')
      localStorage.removeItem('token')
    },
    
    // Restore session from localStorage
    restoreSession({ commit }) {
      const token = localStorage.getItem('token')
      const user = localStorage.getItem('user')
      
      if (token && user) {
        try {
          commit('SET_TOKEN', token)
          commit('SET_USER', JSON.parse(user))
          return true
        } catch (error) {
          console.error('Error restoring session:', error)
          localStorage.removeItem('token')
          localStorage.removeItem('user')
          return false
        }
      }
      return false
    },
    
    // Set current session
    setCurrentSession({ commit }, session) {
      commit('SET_CURRENT_SESSION', session)
    },
    
    // Set sessions
    setSessions({ commit }, sessions) {
      commit('SET_SESSIONS', sessions)
    },
    
    // Add session
    addSession({ commit }, session) {
      commit('ADD_SESSION', session)
    },
    
    // Update session
    updateSession({ commit }, session) {
      commit('UPDATE_SESSION', session)
    },
    
    // Remove session
    removeSession({ commit }, sessionId) {
      commit('REMOVE_SESSION', sessionId)
    },
    
    // Set loading
    setLoading({ commit }, loading) {
      commit('SET_LOADING', loading)
    },
    
    // Set error
    setError({ commit }, error) {
      commit('SET_ERROR', error)
    },
    
    // Clear error
    clearError({ commit }) {
      commit('CLEAR_ERROR')
    }
  },
  
  getters: {
    // Check if user is authenticated
    isAuthenticated: state => state.isAuthenticated,
    
    // Check if user is admin
    isAdmin: state => state.user && state.user.role === 'admin',
    
    // Get current user
    currentUser: state => state.user,
    
    // Get current session
    currentSession: state => state.currentSession,
    
    // Get sessions
    sessions: state => state.sessions,
    
    // Get loading state
    isLoading: state => state.loading,
    
    // Get error
    error: state => state.error
  }
})
