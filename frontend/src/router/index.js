import { createRouter, createWebHashHistory } from 'vue-router'
import store from '../store'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue') },
  { path: '/', name: 'Home', component: () => import('../views/Home.vue'), meta: { requiresAuth: true } },
  { path: '/session/:id', name: 'Session', component: () => import('../views/SessionDetail.vue'), meta: { requiresAuth: true } },
  { path: '/admin/users', name: 'UserManagement', component: () => import('../views/UserManagement.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/admin/prompts', name: 'PromptManagement', component: () => import('../views/PromptManagement.vue'), meta: { requiresAuth: true, requiresAdmin: true } },
  { path: '/guide', name: 'Guide', component: () => import('../views/Guide.vue'), meta: { requiresAuth: true } }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth && !store.getters.isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresAdmin && !store.getters.isAdmin) {
    next('/')
  } else {
    next()
  }
})

export default router
