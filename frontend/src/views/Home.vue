<template>
  <div class="home-container">
    <el-container>
      <el-header class="app-header">
        <div class="header-left">
          <h2>CommentCraft</h2>
        </div>
        <div class="header-right">
          <span class="username">{{ currentUser?.username }}</span>
          <el-dropdown @command="handleCommand">
            <el-button type="primary" size="small">
              操作 <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="guide">使用指南</el-dropdown-item>
                <el-dropdown-item command="changePassword">修改密码</el-dropdown-item>
                <el-dropdown-item command="cleanup">清理过期Session</el-dropdown-item>
                <el-dropdown-item v-if="isAdmin" divided command="admin">
                  管理功能
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <el-main>
        <div class="main-content">
          <div class="toolbar">
            <el-button type="primary" size="large" @click="showCreateDialog = true">
              <el-icon><plus /></el-icon> 创建新Session
            </el-button>
          </div>
          
          <div v-if="loading" class="loading">
            <el-icon class="is-loading"><loading /></el-icon>
            <span>加载中...</span>
          </div>
          
          <div v-else-if="sessions.length === 0" class="empty">
            <el-empty description="暂无Session，点击上方按钮创建">
              <el-button type="primary" @click="showCreateDialog = true">创建新Session</el-button>
            </el-empty>
          </div>
          
          <div v-else class="sessions-grid">
            <el-card
              v-for="session in sessions"
              :key="session.id"
              class="session-card"
              shadow="hover"
              @click="openSession(session.id)"
            >
              <template #header>
                <div class="card-header">
                  <span class="session-title">{{ session.title }}</span>
                  <el-button
                    type="danger"
                    size="small"
                    :icon="Delete"
                    circle
                    @click.stop="deleteSession(session.id)"
                  />
                </div>
              </template>
              <div class="session-info">
                <div class="info-item">
                  <el-tag>{{ getPlatformName(session.platform) }}</el-tag>
                </div>
                <div class="info-item">
                  <span class="label">创建时间：</span>
                  <span>{{ formatTime(session.created_at) }}</span>
                </div>
                <div class="info-item">
                  <span class="label">更新时间：</span>
                  <span>{{ formatTime(session.updated_at) }}</span>
                </div>
              </div>
            </el-card>
          </div>
        </div>
      </el-main>
    </el-container>
    
    <!-- Create Session Dialog -->
    <el-dialog
      v-model="showCreateDialog"
      title="创建新Session"
      width="90%"
      :style="{ maxWidth: '500px' }"
    >
      <el-form :model="createForm" label-position="top">
        <el-form-item label="选择平台">
          <el-select v-model="createForm.platform" placeholder="请选择平台" style="width: 100%">
            <el-option label="大众点评 - 美食" value="dianping_food" />
            <el-option label="大众点评 - 酒店民宿" value="dianping_hotel" />
            <el-option label="携程旅游" value="ctrip" />
            <el-option label="京东/淘宝" value="jd_taobao" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createSession" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
    
    <!-- Change Password Dialog -->
    <el-dialog
      v-model="showPasswordDialog"
      title="修改密码"
      width="90%"
      :style="{ maxWidth: '500px' }"
    >
      <el-form :model="passwordForm" label-position="top">
        <el-form-item label="旧密码">
          <el-input v-model="passwordForm.old_password" type="password" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="passwordForm.new_password" type="password" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showPasswordDialog = false">取消</el-button>
        <el-button type="primary" @click="changePassword">确认</el-button>
      </template>
    </el-dialog>
    
    <!-- Admin Menu Dialog -->
    <el-dialog
      v-model="showAdminDialog"
      title="管理功能"
      width="90%"
      :style="{ maxWidth: '400px' }"
    >
      <div class="admin-menu">
        <el-button type="primary" @click="goToUserManagement" style="width: 100%; margin-bottom: 10px">
          用户管理
        </el-button>
        <el-button type="primary" @click="goToPromptManagement" style="width: 100%">
          提示词管理
        </el-button>
      </div>
      <template #footer>
        <el-button @click="showAdminDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Delete, ArrowDown, Plus, Loading } from '@element-plus/icons-vue'
import { sessionApi, userApi, authApi } from '@/api'

const router = useRouter()
const store = useStore()

const loading = ref(false)
const sessions = ref([])
const showCreateDialog = ref(false)
const showPasswordDialog = ref(false)
const showAdminDialog = ref(false)
const creating = ref(false)

const createForm = reactive({
  platform: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: ''
})

const currentUser = computed(() => store.state.user)
const isAdmin = computed(() => store.getters.isAdmin)

const loadSessions = async () => {
  loading.value = true
  try {
    sessions.value = await sessionApi.listSessions()
  } catch (error) {
    console.error('Failed to load sessions:', error)
  } finally {
    loading.value = false
  }
}

const createSession = async () => {
  if (!createForm.platform) {
    ElMessage.warning('请选择平台')
    return
  }
  
  creating.value = true
  try {
    const session = await sessionApi.createSession({ platform: createForm.platform })
    ElMessage.success('Session创建成功')
    showCreateDialog.value = false
    createForm.platform = ''
    router.push(`/session/${session.id}`)
  } catch (error) {
    console.error('Failed to create session:', error)
  } finally {
    creating.value = false
  }
}

const deleteSession = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个Session吗？', '确认删除', {
      type: 'warning'
    })
    
    await sessionApi.deleteSession(id)
    ElMessage.success('Session已删除')
    loadSessions()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete session:', error)
    }
  }
}

const openSession = (id) => {
  router.push(`/session/${id}`)
}

const changePassword = async () => {
  if (!passwordForm.old_password || !passwordForm.new_password) {
    ElMessage.warning('请填写完整信息')
    return
  }
  
  try {
    await userApi.changePassword(passwordForm)
    ElMessage.success('密码修改成功')
    showPasswordDialog.value = false
    passwordForm.old_password = ''
    passwordForm.new_password = ''
  } catch (error) {
    console.error('Failed to change password:', error)
  }
}

const handleCommand = async (command) => {
  switch (command) {
    case 'logout':
      try {
        await authApi.logout()
      } catch (error) {
        // Ignore error
      }
      store.dispatch('logout')
      router.push('/login')
      ElMessage.success('已退出登录')
      break
    case 'changePassword':
      showPasswordDialog.value = true
      break
    case 'admin':
      showAdminDialog.value = true
      break
    case 'guide':
      router.push('/guide')
      break
    case 'cleanup':
      try {
        const result = await sessionApi.cleanup()
        ElMessage.success(result.message)
        loadSessions()
      } catch (error) {
        console.error('Failed to cleanup:', error)
      }
      break
  }
}

const goToUserManagement = () => {
  showAdminDialog.value = false
  router.push('/admin/users')
}

const goToPromptManagement = () => {
  showAdminDialog.value = false
  router.push('/admin/prompts')
}

const getPlatformName = (platform) => {
  const names = {
    'dianping_food': '大众点评/美食',
    'dianping_hotel': '大众点评/酒店民宿',
    'ctrip': '携程旅游',
    'jd_taobao': '京东/淘宝'
  }
  return names[platform] || platform
}

const formatTime = (timeStr) => {
  return new Date(timeStr).toLocaleString('zh-CN')
}

onMounted(() => {
  loadSessions()
})
</script>

<style scoped>
.home-container {
  min-height: 100vh;
}

.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,.08);
  padding: 0 20px;
}

.header-left h2 {
  margin: 0;
  color: #409eff;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.username {
  color: #606266;
  font-weight: 500;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.toolbar {
  margin-bottom: 20px;
}

.loading {
  text-align: center;
  padding: 40px;
  font-size: 16px;
  color: #909399;
}

.loading .el-icon {
  font-size: 24px;
  margin-right: 8px;
}

.empty {
  padding: 40px;
}

.sessions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.session-card {
  cursor: pointer;
  transition: all 0.3s;
}

.session-card:hover {
  transform: translateY(-4px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.session-title {
  font-weight: 600;
  font-size: 16px;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 14px;
  color: #606266;
}

.info-item .label {
  color: #909399;
}

.admin-menu {
  padding: 10px 0;
}

@media (max-width: 768px) {
  .sessions-grid {
    grid-template-columns: 1fr;
  }
  
  .header-right .username {
    display: none;
  }
}
</style>
