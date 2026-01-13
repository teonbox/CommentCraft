<template>
  <div class="session-list">
    <el-container>
      <el-header class="header">
        <h1>CommentCraft</h1>
        <p class="subtitle">AI-Powered Comment Generator</p>
      </el-header>
      
      <el-main>
        <div class="actions">
          <el-button type="primary" size="large" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            Create New Session
          </el-button>
          <el-button size="large" @click="goToGuide">
            <el-icon><QuestionFilled /></el-icon>
            Usage Guide
          </el-button>
        </div>
        
        <el-card v-if="loading" class="loading-card">
          <el-skeleton :rows="3" animated />
        </el-card>
        
        <div v-else-if="sessions.length === 0" class="empty-state">
          <el-empty description="No sessions yet. Create one to get started!" />
        </div>
        
        <div v-else class="session-grid">
          <el-card
            v-for="session in sessions"
            :key="session.session_id"
            class="session-card"
            shadow="hover"
            @click="openSession(session.session_id)"
          >
            <div class="session-content">
              <div class="session-header">
                <h3>{{ session.title }}</h3>
                <el-tag>{{ session.platform }}</el-tag>
              </div>
              <div class="session-meta">
                <div class="meta-item">
                  <el-icon><Calendar /></el-icon>
                  <span>{{ formatDate(session.created_at) }}</span>
                </div>
                <div class="meta-item">
                  <el-icon><Clock /></el-icon>
                  <span>{{ formatDate(session.last_modified) }}</span>
                </div>
              </div>
            </div>
            <div class="session-actions" @click.stop>
              <el-button
                type="danger"
                size="small"
                :icon="Delete"
                circle
                @click="confirmDelete(session.session_id)"
              />
            </div>
          </el-card>
        </div>
      </el-main>
    </el-container>
    
    <!-- Create Session Dialog -->
    <el-dialog
      v-model="showCreateDialog"
      title="Create New Session"
      width="90%"
      :style="{ maxWidth: '500px' }"
    >
      <el-form :model="createForm" label-position="top">
        <el-form-item label="Select Platform">
          <el-select
            v-model="createForm.platform"
            placeholder="Choose a platform"
            size="large"
            style="width: 100%"
          >
            <el-option label="大众点评 (Dianping)" value="大众点评" />
            <el-option label="携程旅游 (Ctrip Travel)" value="携程旅游" />
            <el-option label="京东淘宝 (JD/Taobao)" value="京东淘宝" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">Cancel</el-button>
        <el-button type="primary" @click="createSession" :disabled="!createForm.platform">
          Create
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, QuestionFilled, Calendar, Clock, Delete } from '@element-plus/icons-vue'
import api from '@/api'

export default {
  name: 'SessionList',
  components: {
    Plus,
    QuestionFilled,
    Calendar,
    Clock,
    Delete
  },
  setup() {
    const router = useRouter()
    const store = useStore()
    const loading = ref(false)
    const sessions = ref([])
    const showCreateDialog = ref(false)
    const createForm = ref({
      platform: ''
    })
    
    const loadSessions = async () => {
      loading.value = true
      try {
        const response = await api.listSessions()
        sessions.value = response.data.sessions
        store.dispatch('setSessions', response.data.sessions)
      } catch (error) {
        ElMessage.error('Failed to load sessions: ' + (error.response?.data?.detail || error.message))
      } finally {
        loading.value = false
      }
    }
    
    const createSession = async () => {
      try {
        const response = await api.createSession(createForm.value.platform)
        ElMessage.success('Session created successfully')
        showCreateDialog.value = false
        createForm.value.platform = ''
        router.push(`/session/${response.data.session_id}`)
      } catch (error) {
        ElMessage.error('Failed to create session: ' + (error.response?.data?.detail || error.message))
      }
    }
    
    const openSession = (sessionId) => {
      router.push(`/session/${sessionId}`)
    }
    
    const confirmDelete = async (sessionId) => {
      try {
        await ElMessageBox.confirm(
          'This will permanently delete the session and all its data. Continue?',
          'Warning',
          {
            confirmButtonText: 'Delete',
            cancelButtonText: 'Cancel',
            type: 'warning'
          }
        )
        
        await api.deleteSession(sessionId)
        ElMessage.success('Session deleted successfully')
        loadSessions()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('Failed to delete session: ' + (error.response?.data?.detail || error.message))
        }
      }
    }
    
    const goToGuide = () => {
      router.push('/guide')
    }
    
    const formatDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleString()
    }
    
    onMounted(() => {
      loadSessions()
    })
    
    return {
      loading,
      sessions,
      showCreateDialog,
      createForm,
      createSession,
      openSession,
      confirmDelete,
      goToGuide,
      formatDate,
      Delete
    }
  }
}
</script>

<style scoped>
.session-list {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header {
  background: white;
  text-align: center;
  padding: 30px 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.header h1 {
  color: #667eea;
  font-size: 32px;
  margin-bottom: 8px;
}

.subtitle {
  color: #909399;
  font-size: 14px;
}

.el-main {
  padding: 30px 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.actions {
  display: flex;
  gap: 15px;
  margin-bottom: 30px;
  flex-wrap: wrap;
}

.loading-card {
  margin-top: 20px;
}

.empty-state {
  margin-top: 50px;
}

.session-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.session-card {
  cursor: pointer;
  transition: transform 0.2s;
  position: relative;
}

.session-card:hover {
  transform: translateY(-5px);
}

.session-content {
  padding-right: 50px;
}

.session-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
  gap: 10px;
}

.session-header h3 {
  font-size: 18px;
  color: #303133;
  margin: 0;
  flex: 1;
  word-break: break-word;
}

.session-meta {
  display: flex;
  flex-direction: column;
  gap: 8px;
  color: #909399;
  font-size: 13px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
}

.session-actions {
  position: absolute;
  top: 20px;
  right: 20px;
}

@media (max-width: 768px) {
  .header h1 {
    font-size: 24px;
  }
  
  .session-grid {
    grid-template-columns: 1fr;
  }
  
  .actions {
    flex-direction: column;
  }
  
  .actions .el-button {
    width: 100%;
  }
}
</style>
