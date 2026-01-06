import { createStore } from 'vuex'
import auth from './modules/auth'
import sessions from './modules/sessions'
import platforms from './modules/platforms'

export default createStore({
  modules: {
    auth,
    sessions,
    platforms
  }
})
