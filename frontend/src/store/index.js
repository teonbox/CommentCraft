import { createStore } from 'vuex'

export default createStore({
  state: {
    token: localStorage.getItem('token') || '',
    user: null
  },
  mutations: {
    SET_TOKEN(state, token) {
      state.token = token
      localStorage.setItem('token', token)
    },
    CLEAR_TOKEN(state) {
      state.token = ''
      state.user = null
      localStorage.removeItem('token')
    },
    SET_USER(state, user) {
      state.user = user
    }
  },
  actions: {
    async login({ commit }, { token, user }) {
      commit('SET_TOKEN', token)
      commit('SET_USER', user)
    },
    logout({ commit }) {
      commit('CLEAR_TOKEN')
    },
    setUser({ commit }, user) {
      commit('SET_USER', user)
    }
  },
  getters: {
    isLoggedIn: state => !!state.token,
    isAdmin: state => state.user?.role === 'admin',
    currentUser: state => state.user
  }
})
