<template>
  <router-view />
</template>

<script setup>
import { onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { userApi } from '@/api'

const store = useStore()
const router = useRouter()

onMounted(async () => {
  if (store.getters.isLoggedIn && !store.state.user) {
    try {
      const user = await userApi.getCurrentUser()
      store.dispatch('setUser', user)
    } catch (error) {
      console.error('Failed to get user info:', error)
      store.dispatch('logout')
      router.push('/login')
    }
  }
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

#app {
  min-height: 100vh;
  background-color: #f5f7fa;
}
</style>
