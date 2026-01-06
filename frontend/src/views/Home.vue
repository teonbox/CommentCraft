<template>
  <div class="home-container">
    <el-container>
      <el-header class="app-header">
        <div class="header-left">
          <h2>CommentCraft</h2>
        </div>
        <div class="header-right">
          <el-text>{{ currentUser?.username }}</el-text>
          <el-dropdown v-if="isAdmin" style="margin-left: 20px">
            <el-button type="primary" size="small">
              管理 <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="goToUserManagement">用户管理</el-dropdown-item>
                <el-dropdown-item @click="goToTemplateManagement">提示词管理</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button type="info" size="small" @click="goToGuide" style="margin-left: 10px">
            使用指南
          </el-button>
          <el-button type="danger" size="small" @click="handleLogout" style="margin-left: 10px">
            退出登录
          </el-button>
        </div>
      </el-header>
      
      <el-main class="app-main">
        <div class="main-actions">
          <el-button type="primary" size="large" @click="showCreateDialog = true" :icon="Plus">
            创建新评论
          </el-button>
          <el-button type="warning" size="large" @click="handleCleanup" :icon="Delete">
            清理过期Session
          </el-button>
        </div>
        
        <el-divider />
        
        <div v-if="loading" class="loading-container">
          <el-icon class="is-loading" :size="40"><loading /></el-icon>
          <p>加载中...</p>
        </div>
        
        <div v-else-if="sessions.length === 0" class="empty-container">
          <el-empty description="暂无评论会话，点击上方按钮创建" />
        </div>
        
        <div v-else class="sessions-grid">
          <el-card 
            v-for="session in sessions" 
            :key="session.id" 
            class="session-card"
            @click="goToSession(session.id)"
            shadow="hover"
          >
            <template #header>
              <div class="session-card-header">
                <span class="session-title">{{ session.title }}</span>
                <el-button 
                  type="danger" 
                  :icon="Delete" 
                  circle 
                  size="small"
                  @click.stop="handleDeleteSession(session.id)"
                />
              </div>
            </template>
            <div class="session-info">
              <el-tag>{{ getPlatformName(session.platform) }}</el-tag>
              <el-text type="info" size="small" style="margin-top: 10px">
                创建: {{ formatDate(session.created_at) }}
              </el-text>
              <el-text type="info" size="small">
                更新: {{ formatDate(session.updated_at) }}
              </el-text>
            </div>
          </el-card>
        </div>
      </el-main>
    </el-container>
    
    <!-- Create Session Dialog -->
    <el-dialog v-model="showCreateDialog" title="创建新评论" width="400px">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="选择平台">
          <el-select v-model="createForm.platform" placeholder="请选择平台" style="width: 100%">
            <el-option
              v-for="platform in platforms"
              :key="platform.id"
              :label="platform.name"
              :value="platform.id"
            >
              <div>
                <div>{{ platform.name }}</div>
                <el-text type="info" size="small">{{ platform.description }}</el-text>
              </div>
            </el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateSession" :loading="creating">
          创建
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Delete, ArrowDown, Loading } from '@element-plus/icons-vue'
import { sessionAPI } from '../api'

export default {
  name: 'Home',
  components: {
    Plus,
    Delete,
    ArrowDown,
    Loading
  },
  setup() {
    const store = useStore()
    const router = useRouter()
    
    const loading = ref(false)
    const creating = ref(false)
    const showCreateDialog = ref(false)
    const createForm = ref({
      platform: ''
    })
    
    const sessions = computed(() => store.state.sessions.sessions)
    const platforms = computed(() => store.state.platforms.platforms)
    const currentUser = computed(() => store.state.auth.user)
    const isAdmin = computed(() => store.getters['auth/isAdmin'])
    
    const fetchData = async () => {
      loading.value = true
      try {
        await store.dispatch('platforms/fetchPlatforms')
        await store.dispatch('sessions/fetchSessions')
      } catch (error) {
        console.error('Failed to fetch data:', error)
      } finally {
        loading.value = false
      }
    }
    
    const handleCreateSession = async () => {
      if (!createForm.value.platform) {
        ElMessage.warning('请选择平台')
        return
      }
      
      creating.value = true
      try {
        const session = await store.dispatch('sessions/createSession', createForm.value.platform)
        ElMessage.success('创建成功')
        showCreateDialog.value = false
        createForm.value.platform = ''
        router.push(`/session/${session.id}`)
      } catch (error) {
        console.error('Failed to create session:', error)
      } finally {
        creating.value = false
      }
    }
    
    const handleDeleteSession = async (sessionId) => {
      try {
        await ElMessageBox.confirm('确定要删除这个评论会话吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        await store.dispatch('sessions/deleteSession', sessionId)
        ElMessage.success('删除成功')
      } catch (error) {
        if (error !== 'cancel') {
          console.error('Failed to delete session:', error)
        }
      }
    }
    
    const handleCleanup = async () => {
      try {
        await ElMessageBox.confirm('确定要清理过期的Session吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        // Use any session id as trigger (backend will clean user's sessions)
        const result = await sessionAPI.cleanupSessions(0)
        ElMessage.success(result.message || '清理完成')
        await fetchData()
      } catch (error) {
        if (error !== 'cancel') {
          console.error('Failed to cleanup sessions:', error)
        }
      }
    }
    
    const goToSession = (sessionId) => {
      router.push(`/session/${sessionId}`)
    }
    
    const goToGuide = () => {
      router.push('/guide')
    }
    
    const goToUserManagement = () => {
      router.push('/admin/users')
    }
    
    const goToTemplateManagement = () => {
      router.push('/admin/templates')
    }
    
    const handleLogout = async () => {
      try {
        await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        store.dispatch('auth/logout')
        router.push('/login')
      } catch (error) {
        // Cancel clicked
      }
    }
    
    const getPlatformName = (platformId) => {
      const platform = platforms.value.find(p => p.id === platformId)
      return platform ? platform.name : platformId
    }
    
    const formatDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }
    
    onMounted(() => {
      fetchData()
    })
    
    return {
      loading,
      creating,
      showCreateDialog,
      createForm,
      sessions,
      platforms,
      currentUser,
      isAdmin,
      Plus,
      Delete,
      handleCreateSession,
      handleDeleteSession,
      handleCleanup,
      goToSession,
      goToGuide,
      goToUserManagement,
      goToTemplateManagement,
      handleLogout,
      getPlatformName,
      formatDate
    }
  }
}
</script>

<style scoped>
.home-container {
  height: 100vh;
}

.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 20px;
}

.header-left h2 {
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-right .el-text {
  color: white;
}

.app-main {
  padding: 20px;
  background: #f5f5f5;
  overflow-y: auto;
}

.main-actions {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.loading-container,
.empty-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
}

.sessions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.session-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.session-card:hover {
  transform: translateY(-5px);
}

.session-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.session-title {
  font-weight: bold;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-info {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

@media (max-width: 768px) {
  .app-header {
    flex-direction: column;
    height: auto;
    padding: 10px;
    gap: 10px;
  }
  
  .sessions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
