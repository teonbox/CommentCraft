import { sessionAPI } from '../../api'

const state = {
  sessions: [],
  currentSession: null
}

const getters = {
  sessions: state => state.sessions,
  currentSession: state => state.currentSession
}

const mutations = {
  SET_SESSIONS(state, sessions) {
    state.sessions = sessions
  },
  SET_CURRENT_SESSION(state, session) {
    state.currentSession = session
  },
  ADD_SESSION(state, session) {
    state.sessions.unshift(session)
  },
  REMOVE_SESSION(state, sessionId) {
    state.sessions = state.sessions.filter(s => s.id !== sessionId)
  },
  UPDATE_SESSION(state, session) {
    const index = state.sessions.findIndex(s => s.id === session.id)
    if (index !== -1) {
      state.sessions[index] = session
    }
  }
}

const actions = {
  async fetchSessions({ commit }) {
    const sessions = await sessionAPI.listSessions()
    commit('SET_SESSIONS', sessions)
    return sessions
  },
  async fetchSession({ commit }, sessionId) {
    const session = await sessionAPI.getSession(sessionId)
    commit('SET_CURRENT_SESSION', session)
    return session
  },
  async createSession({ commit }, platform) {
    const session = await sessionAPI.createSession({ platform })
    commit('ADD_SESSION', session)
    return session
  },
  async deleteSession({ commit }, sessionId) {
    await sessionAPI.deleteSession(sessionId)
    commit('REMOVE_SESSION', sessionId)
  },
  clearCurrentSession({ commit }) {
    commit('SET_CURRENT_SESSION', null)
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}
