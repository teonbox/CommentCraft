import { platformAPI } from '../../api'

const state = {
  platforms: []
}

const getters = {
  platforms: state => state.platforms,
  getPlatformById: state => id => state.platforms.find(p => p.id === id)
}

const mutations = {
  SET_PLATFORMS(state, platforms) {
    state.platforms = platforms
  }
}

const actions = {
  async fetchPlatforms({ commit }) {
    const platforms = await platformAPI.listPlatforms()
    commit('SET_PLATFORMS', platforms)
    return platforms
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}
