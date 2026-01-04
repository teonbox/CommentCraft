<template>
  <div class="home-container">
    <!-- Top Navigation Bar -->
    <el-header class="header">
      <div class="header-content">
        <h1 class="logo">CommentCraft</h1>
        <div class="header-actions">
          <span class="username">{{ currentUser.username }}</span>
          
          <el-dropdown v-if="isAdmin" trigger="click" @command="handleCommand">
            <el-button type="primary" link>
              管理 <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="users">
                  <el-icon><user /></el-icon> 用户管理
                </el-dropdown-item>
                <el-dropdown-item command="prompts">
                  <el-icon><edit /></el-icon> 提示词管理
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          
          <el-button type="primary" link @click="handleLogout">
            <el-icon><switch-button /></el-icon> 退出
          </el-button>
        </div>
      </div>
    </el-header>
    
    <!-- Main Content -->
    <div class="main-content">
      <div class="content-header">
        <h2>我的会话</h2>
        <div class="actions">
          <el-button type="info" plain @click="handleCleanup">
            <el-icon><delete /></el-icon> 清理过期会话
          </el-button>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><plus /></el-icon> 新建会话
          </el-button>
          <el-button type="success" plain @click="$router.push('/guide')">
            <el-icon><document /></el-icon> 使用指南
          </el-button>
        </div>
      </div>
      
      <!-- Session List -->
      <div v-if="loading" class="loading">
        <el-skeleton :rows="3" animated />
      </div>
      
      <div v-else-if="sessions.length === 0" class="empty">
        <el-empty description="暂无会话，点击新建会话开始使用" />
      </div>
      
      <div v-else class="session-list">
        <el-card
          v-for="session in sessions"
          :key="session.id"
          class="session-card"
          shadow="hover"
          @click="handleSessionClick(session.id)"
        >
          <div class="session-header">
            <el-tag :type="getPlatformType(session.platform)">
              {{ getPlatformName(session.platform) }}
            </el-tag>
            <el-button
              type="danger"
              link
              @click.stop="handleDeleteSession(session.id)"
            >
              <el-icon><delete /></el-icon>
            </el-button>
          </div>
          
          <h3 class="session-title">
            {{ session.title || '未命名会话' }}
          </h3>
          
          <div class="session-footer">
            <span class="time">
              <el-icon><clock /></el-icon>
              {{ formatTime(session.updated_at) }}
            </span>
          </div>
        </el-card>
      </div>
    </div>
    
    <!-- Create Session Dialog -->
    <el-dialog
      v-model="showCreateDialog"
      title="创建新会话"
      width="90%"
      :style="{ maxWidth: '500px' }"
    >
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="选择平台">
          <el-select v-model="createForm.platform" placeholder="请选择评论平台" style="width: 100%">
            <el-option label="大众点评" value="dianping" />
            <el-option label="携程旅游" value="ctrip" />
            <el-option label="京东淘宝" value="jd-taobao" />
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

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowDown,
  User,
  Edit,
  SwitchButton,
  Plus,
  Delete,
  Clock,
  Document
} from '@element-plus/icons-vue'
import {
  listSessions,
  createSession,
  deleteSession,
  cleanupSessions,
  logout as apiLogout
} from '@/api'

const router = useRouter()
const store = useStore()

const currentUser = computed(() => store.getters.currentUser)
const isAdmin = computed(() => store.getters.isAdmin)

const sessions = ref([])
const loading = ref(false)
const showCreateDialog = ref(false)
const creating = ref(false)

const createForm = ref({
  platform: 'dianping'
})

const loadSessions = async () => {
  loading.value = true
  try {
    const response = await listSessions()
    sessions.value = response.sessions || []
    store.dispatch('setSessions', sessions.value)
  } catch (error) {
    console.error('Error loading sessions:', error)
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
    const response = await createSession(createForm.value)
    ElMessage.success('会话创建成功')
    showCreateDialog.value = false
    
    // Add to sessions list
    sessions.value.unshift(response)
    store.dispatch('addSession', response)
    
    // Navigate to session
    router.push(`/session/${response.id}`)
  } catch (error) {
    console.error('Error creating session:', error)
  } finally {
    creating.value = false
  }
}

const handleSessionClick = (sessionId) => {
  router.push(`/session/${sessionId}`)
}

const handleDeleteSession = async (sessionId) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个会话吗？删除后无法恢复。',
      '确认删除',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await deleteSession(sessionId)
    ElMessage.success('会话已删除')
    
    // Remove from list
    sessions.value = sessions.value.filter(s => s.id !== sessionId)
    store.dispatch('removeSession', sessionId)
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Error deleting session:', error)
    }
  }
}

const handleCleanup = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清理过期会话吗？',
      '确认清理',
      {
        confirmButtonText: '清理',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await cleanupSessions()
    ElMessage.success(response.message)
    
    // Reload sessions
    await loadSessions()
    
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Error cleaning up sessions:', error)
    }
  }
}

const handleCommand = (command) => {
  if (command === 'users') {
    router.push('/admin/users')
  } else if (command === 'prompts') {
    router.push('/admin/prompts')
  }
}

const handleLogout = async () => {
  try {
    await apiLogout()
  } catch (error) {
    console.error('Logout error:', error)
  }
  
  store.dispatch('logout')
  ElMessage.success('已退出登录')
  router.push('/login')
}

const getPlatformName = (platform) => {
  const names = {
    'dianping': '大众点评',
    'ctrip': '携程旅游',
    'jd-taobao': '京东淘宝'
  }
  return names[platform] || platform
}

const getPlatformType = (platform) => {
  const types = {
    'dianping': 'warning',
    'ctrip': 'success',
    'jd-taobao': 'danger'
  }
  return types[platform] || 'info'
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  
  const time = new Date(timeStr)
  const now = new Date()
  const diff = now - time
  
  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)
  
  if (days > 0) return `${days}天前`
  if (hours > 0) return `${hours}小时前`
  if (minutes > 0) return `${minutes}分钟前`
  return '刚刚'
}

onMounted(() => {
  loadSessions()
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  padding: 0 20px;
  height: 60px;
  line-height: 60px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: 1200px;
  margin: 0 auto;
}

.logo {
  font-size: 24px;
  font-weight: 700;
  color: #409eff;
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 20px;
}

.username {
  color: #606266;
  font-size: 14px;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 30px 20px;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.content-header h2 {
  font-size: 24px;
  color: #303133;
  margin: 0;
}

.actions {
  display: flex;
  gap: 10px;
}

.loading,
.empty {
  padding: 40px 20px;
}

.session-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.session-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.session-card:hover {
  transform: translateY(-4px);
}

.session-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.session-title {
  font-size: 18px;
  color: #303133;
  margin: 12px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.session-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
  color: #909399;
  font-size: 13px;
}

.time {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* Mobile styles */
@media (max-width: 768px) {
  .header {
    padding: 0 15px;
    height: 56px;
    line-height: 56px;
  }
  
  .logo {
    font-size: 20px;
  }
  
  .header-actions {
    gap: 10px;
  }
  
  .username {
    display: none;
  }
  
  .main-content {
    padding: 20px 15px;
  }
  
  .content-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 15px;
  }
  
  .content-header h2 {
    font-size: 20px;
  }
  
  .actions {
    width: 100%;
    flex-wrap: wrap;
  }
  
  .actions .el-button {
    flex: 1;
    min-width: calc(50% - 5px);
  }
  
  .session-list {
    grid-template-columns: 1fr;
    gap: 15px;
  }
}
</style>
