<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <h2>CommentCraft</h2>
        <p>智能评论生成器</p>
      </template>
      <el-form :model="form" @submit.prevent="handleLogin">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" size="large" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" size="large" @keyup.enter="handleLogin" />
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="form.remember_me">记住我（1周）</el-checkbox>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleLogin" :loading="loading" size="large" style="width: 100%">登录</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

export default {
  setup() {
    const store = useStore()
    const router = useRouter()
    const form = ref({ username: '', password: '', remember_me: false })
    const loading = ref(false)

    const handleLogin = async () => {
      if (!form.value.username || !form.value.password) {
        ElMessage.error('请输入用户名和密码')
        return
      }
      loading.value = true
      try {
        await store.dispatch('login', form.value)
        ElMessage.success('登录成功')
        router.push('/')
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '登录失败')
      } finally {
        loading.value = false
      }
    }

    return { form, loading, handleLogin }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  width: 400px;
  max-width: 90%;
}
.login-card h2 {
  margin: 0;
  color: #333;
  text-align: center;
}
.login-card p {
  margin: 5px 0 0;
  color: #666;
  text-align: center;
  font-size: 14px;
}
</style>
