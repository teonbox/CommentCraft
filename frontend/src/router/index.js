import { createRouter, createWebHashHistory } from 'vue-router'
import store from '../store'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/Home.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/session/:id',
    name: 'Session',
    component: () => import('../views/Session.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/guide',
    name: 'Guide',
    component: () => import('../views/Guide.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: () => import('../views/admin/UserManagement.vue'),
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/prompts',
    name: 'PromptManagement',
    component: () => import('../views/admin/PromptManagement.vue'),
    meta: { requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes
})

// Navigation guard
router.beforeEach((to, from, next) => {
  // Restore session if exists
  if (!store.getters.isAuthenticated) {
    store.dispatch('restoreSession')
  }
  
  // Check if route requires authentication
  if (to.meta.requiresAuth) {
    if (!store.getters.isAuthenticated) {
      next('/login')
      return
    }
    
    // Check if route requires admin role
    if (to.meta.requiresAdmin && !store.getters.isAdmin) {
      next('/')
      return
    }
  }
  
  // Redirect to home if authenticated user tries to access login
  if (to.path === '/login' && store.getters.isAuthenticated) {
    next('/')
    return
  }
  
  next()
})

export default router
