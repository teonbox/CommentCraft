import { createRouter, createWebHistory } from 'vue-router'
import SessionList from '@/views/SessionList.vue'
import SessionDetail from '@/views/SessionDetail.vue'
import UsageGuide from '@/views/UsageGuide.vue'

const routes = [
  {
    path: '/',
    name: 'SessionList',
    component: SessionList
  },
  {
    path: '/session/:id',
    name: 'SessionDetail',
    component: SessionDetail
  },
  {
    path: '/guide',
    name: 'UsageGuide',
    component: UsageGuide
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
