import { createStore } from 'vuex'

export default createStore({
  state: {
    sessions: [],
    currentSession: null,
    loading: false
  },
  mutations: {
    SET_SESSIONS(state, sessions) {
      state.sessions = sessions
    },
    SET_CURRENT_SESSION(state, session) {
      state.currentSession = session
    },
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    ADD_MESSAGE(state, message) {
      if (state.currentSession) {
        state.currentSession.conversation.push(message)
      }
    },
    UPDATE_SESSION_TITLE(state, { sessionId, title }) {
      if (state.currentSession && state.currentSession.session_id === sessionId) {
        state.currentSession.title = title
      }
      const session = state.sessions.find(s => s.session_id === sessionId)
      if (session) {
        session.title = title
      }
    }
  },
  actions: {
    setSessions({ commit }, sessions) {
      commit('SET_SESSIONS', sessions)
    },
    setCurrentSession({ commit }, session) {
      commit('SET_CURRENT_SESSION', session)
    },
    setLoading({ commit }, loading) {
      commit('SET_LOADING', loading)
    },
    addMessage({ commit }, message) {
      commit('ADD_MESSAGE', message)
    },
    updateSessionTitle({ commit }, payload) {
      commit('UPDATE_SESSION_TITLE', payload)
    }
  },
  getters: {
    sessions: state => state.sessions,
    currentSession: state => state.currentSession,
    loading: state => state.loading
  }
})
