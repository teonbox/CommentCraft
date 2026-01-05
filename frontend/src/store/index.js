import { createStore } from 'vuex'
import api from '../api'

export default createStore({
  state: {
    user: null,
    token: localStorage.getItem('token') || null,
    sessions: []
  },
  mutations: {
    SET_USER(state, user) {
      state.user = user
    },
    SET_TOKEN(state, token) {
      state.token = token
      if (token) {
        localStorage.setItem('token', token)
      } else {
        localStorage.removeItem('token')
      }
    },
    SET_SESSIONS(state, sessions) {
      state.sessions = sessions
    }
  },
  actions: {
    async login({ commit }, credentials) {
      const res = await api.login(credentials)
      commit('SET_TOKEN', res.data.access_token)
      commit('SET_USER', res.data.user)
      return res.data
    },
    async logout({ commit }) {
      commit('SET_TOKEN', null)
      commit('SET_USER', null)
    },
    async fetchUser({ commit }) {
      const res = await api.getCurrentUser()
      commit('SET_USER', res.data)
    },
    async fetchSessions({ commit }) {
      const res = await api.listSessions()
      commit('SET_SESSIONS', res.data)
    }
  },
  getters: {
    isAuthenticated: state => !!state.token,
    isAdmin: state => state.user?.is_admin || false
  }
})
