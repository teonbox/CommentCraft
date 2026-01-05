<template>
  <div class="home">
    <el-container>
      <el-header>
        <div class="header-content">
          <h2>CommentCraft</h2>
          <div class="header-right">
            <span>{{ user?.username }}</span>
            <el-dropdown v-if="isAdmin">
              <el-button>管理<el-icon class="el-icon--right"><arrow-down /></el-icon></el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="$router.push('/admin/users')">用户管理</el-dropdown-item>
                  <el-dropdown-item @click="$router.push('/admin/prompts')">提示词管理</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
            <el-button @click="$router.push('/guide')">使用指南</el-button>
            <el-button @click="handleCleanup">清理过期会话</el-button>
            <el-button @click="handleLogout">退出</el-button>
          </div>
        </div>
      </el-header>
      <el-main>
        <div class="actions">
          <el-button type="primary" @click="showCreateDialog = true" size="large">创建新会话</el-button>
        </div>
        <div class="sessions">
          <el-card v-for="session in sessions" :key="session.id" class="session-card" @click="$router.push(`/session/${session.id}`)">
            <h3>{{ session.title }}</h3>
            <p>平台: {{ platformName(session.platform) }}</p>
            <p class="time">最后更新: {{ formatTime(session.updated_at) }}</p>
          </el-card>
          <el-empty v-if="sessions.length === 0" description="暂无会话，点击上方创建新会话" />
        </div>
      </el-main>
    </el-container>
    
    <el-dialog v-model="showCreateDialog" title="创建新会话" width="400px">
      <el-form>
        <el-form-item label="选择平台">
          <el-select v-model="newPlatform" placeholder="请选择平台">
            <el-option label="大众点评" value="dianping" />
            <el-option label="携程旅游" value="ctrip" />
            <el-option label="京东淘宝" value="jd_taobao" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'

export default {
  setup() {
    const store = useStore()
    const router = useRouter()
    const showCreateDialog = ref(false)
    const newPlatform = ref('')
    const user = computed(() => store.state.user)
    const sessions = computed(() => store.state.sessions)
    const isAdmin = computed(() => store.getters.isAdmin)

    const loadData = async () => {
      try {
        await store.dispatch('fetchUser')
        await store.dispatch('fetchSessions')
      } catch (error) {
        ElMessage.error('加载数据失败')
      }
    }

    const handleCreate = async () => {
      if (!newPlatform.value) {
        ElMessage.error('请选择平台')
        return
      }
      try {
        const res = await api.createSession({ platform: newPlatform.value })
        showCreateDialog.value = false
        router.push(`/session/${res.data.id}`)
      } catch (error) {
        ElMessage.error('创建失败')
      }
    }

    const handleCleanup = async () => {
      try {
        const res = await api.cleanupSessions()
        ElMessage.success(res.data.message)
        loadData()
      } catch (error) {
        ElMessage.error('清理失败')
      }
    }

    const handleLogout = async () => {
      await store.dispatch('logout')
      router.push('/login')
    }

    const platformName = (platform) => {
      const map = { dianping: '大众点评', ctrip: '携程旅游', jd_taobao: '京东淘宝' }
      return map[platform] || platform
    }

    const formatTime = (time) => {
      return new Date(time).toLocaleString('zh-CN')
    }

    onMounted(loadData)

    return {
      user, sessions, isAdmin, showCreateDialog, newPlatform,
      handleCreate, handleCleanup, handleLogout, platformName, formatTime
    }
  }
}
</script>

<style scoped>
.home { min-height: 100vh; background: #f5f5f5; }
.el-header { background: white; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
.header-content { display: flex; justify-content: space-between; align-items: center; height: 100%; }
.header-right { display: flex; gap: 10px; align-items: center; }
.actions { margin-bottom: 20px; }
.sessions { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
.session-card { cursor: pointer; transition: transform 0.2s; }
.session-card:hover { transform: translateY(-5px); }
.session-card h3 { margin: 0 0 10px; color: #333; }
.session-card p { margin: 5px 0; color: #666; font-size: 14px; }
.session-card .time { color: #999; font-size: 12px; }
</style>
