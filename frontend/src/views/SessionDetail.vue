<template>
  <div class="session-detail">
    <el-container>
      <el-header class="header">
        <el-button :icon="ArrowLeft" @click="goBack">Back</el-button>
        <div class="header-title">
          <h2>{{ session?.title || 'Loading...' }}</h2>
          <el-tag v-if="session">{{ session.platform }}</el-tag>
        </div>
        <el-button :icon="Refresh" @click="regenerateTitle" :loading="regeneratingTitle">
          Regenerate Title
        </el-button>
      </el-header>
      
      <el-main class="main-content">
        <el-card v-if="loading" class="loading-card">
          <el-skeleton :rows="5" animated />
        </el-card>
        
        <div v-else-if="!session" class="error-state">
          <el-result icon="error" title="Session Not Found" />
        </div>
        
        <div v-else class="conversation-container">
          <!-- Conversation History -->
          <div class="conversation-area" ref="conversationArea">
            <div
              v-for="(message, index) in session.conversation"
              :key="index"
              :class="['message', message.role === 'user' ? 'user-message' : 'assistant-message']"
            >
              <div class="message-content">
                <!-- Show images for user messages -->
                <div v-if="message.images && message.images.length > 0" class="message-images">
                  <el-image
                    v-for="(image, imgIndex) in message.images"
                    :key="imgIndex"
                    :src="`/data/${session.session_id}/${image}`"
                    fit="cover"
                    class="message-image"
                    :preview-src-list="message.images.map(img => `/data/${session.session_id}/${img}`)"
                    :initial-index="imgIndex"
                  />
                </div>
                
                <div class="message-text">{{ message.content }}</div>
                
                <div class="message-meta">
                  <span>{{ formatDate(message.timestamp) }}</span>
                </div>
                
                <!-- Copy button for assistant messages -->
                <div v-if="message.role === 'assistant'" class="message-actions">
                  <el-button
                    size="small"
                    :icon="CopyDocument"
                    @click="copyToClipboard(message.content)"
                  >
                    Copy
                  </el-button>
                </div>
              </div>
            </div>
            
            <div v-if="generating" class="message assistant-message">
              <div class="message-content">
                <el-skeleton :rows="2" animated />
              </div>
            </div>
          </div>
          
          <!-- Input Area -->
          <div class="input-area">
            <el-alert
              v-if="error"
              :title="error"
              type="error"
              :closable="true"
              @close="error = ''"
              style="margin-bottom: 15px"
            >
              <el-button size="small" @click="retryLastRequest">Retry</el-button>
            </el-alert>
            
            <!-- Image Upload (only for first message) -->
            <div v-if="isFirstMessage" class="upload-area">
              <el-upload
                ref="uploadRef"
                v-model:file-list="fileList"
                :auto-upload="false"
                :limit="20"
                list-type="picture-card"
                accept=".jpg,.jpeg,.png,.gif,.webp"
                :on-exceed="handleExceed"
                :before-upload="beforeUpload"
                drag
                multiple
              >
                <el-icon class="el-icon--upload"><upload-filled /></el-icon>
                <div class="el-upload__text">
                  Drop images here or <em>click to upload</em>
                  <div class="upload-hint">(Max 20 images, 5MB each)</div>
                </div>
              </el-upload>
            </div>
            
            <!-- Text Input -->
            <div class="text-input-area">
              <el-input
                v-model="inputMessage"
                type="textarea"
                :rows="4"
                :placeholder="isFirstMessage ? 'Describe your experience and upload images...' : 'Provide feedback to improve the comment...'"
                @keydown.enter.ctrl="sendMessage"
              />
              <el-button
                type="primary"
                size="large"
                :icon="Send"
                :loading="generating"
                :disabled="!inputMessage.trim()"
                @click="sendMessage"
                class="send-button"
              >
                {{ isFirstMessage ? 'Generate Comment' : 'Refine Comment' }}
              </el-button>
            </div>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Refresh, CopyDocument, Send, UploadFilled } from '@element-plus/icons-vue'
import api from '@/api'

export default {
  name: 'SessionDetail',
  components: {
    ArrowLeft,
    Refresh,
    CopyDocument,
    Send,
    UploadFilled
  },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const store = useStore()
    
    const loading = ref(false)
    const session = ref(null)
    const inputMessage = ref('')
    const fileList = ref([])
    const generating = ref(false)
    const regeneratingTitle = ref(false)
    const error = ref('')
    const conversationArea = ref(null)
    const uploadRef = ref(null)
    const lastRequest = ref(null)
    
    const sessionId = computed(() => parseInt(route.params.id))
    
    const isFirstMessage = computed(() => {
      return !session.value || session.value.conversation.length === 0
    })
    
    const loadSession = async () => {
      loading.value = true
      try {
        const response = await api.getSession(sessionId.value)
        session.value = response.data
        store.dispatch('setCurrentSession', response.data)
        await nextTick()
        scrollToBottom()
      } catch (err) {
        ElMessage.error('Failed to load session: ' + (err.response?.data?.detail || err.message))
      } finally {
        loading.value = false
      }
    }
    
    const sendMessage = async () => {
      if (!inputMessage.value.trim()) return
      
      generating.value = true
      error.value = ''
      
      try {
        const formData = new FormData()
        formData.append('message', inputMessage.value)
        
        // Add images only for first message
        if (isFirstMessage.value && fileList.value.length > 0) {
          fileList.value.forEach(file => {
            formData.append('images', file.raw)
          })
        }
        
        lastRequest.value = { message: inputMessage.value, files: fileList.value }
        
        const response = await api.generateComment(sessionId.value, formData)
        
        // Clear input and files
        inputMessage.value = ''
        fileList.value = []
        
        // Reload session to get updated conversation
        await loadSession()
        
        ElMessage.success('Comment generated successfully')
      } catch (err) {
        error.value = err.response?.data?.detail || err.message
        ElMessage.error('Failed to generate comment: ' + error.value)
      } finally {
        generating.value = false
      }
    }
    
    const retryLastRequest = async () => {
      if (lastRequest.value) {
        inputMessage.value = lastRequest.value.message
        fileList.value = lastRequest.value.files
        await sendMessage()
      }
    }
    
    const regenerateTitle = async () => {
      if (!session.value || session.value.conversation.length === 0) {
        ElMessage.warning('No conversation history to generate title from')
        return
      }
      
      regeneratingTitle.value = true
      try {
        const response = await api.generateTitle(sessionId.value)
        session.value.title = response.data.title
        store.dispatch('updateSessionTitle', {
          sessionId: sessionId.value,
          title: response.data.title
        })
        ElMessage.success('Title regenerated successfully')
      } catch (err) {
        ElMessage.error('Failed to regenerate title: ' + (err.response?.data?.detail || err.message))
      } finally {
        regeneratingTitle.value = false
      }
    }
    
    const copyToClipboard = async (text) => {
      try {
        await navigator.clipboard.writeText(text)
        ElMessage({
          message: 'Copied to clipboard!',
          type: 'success',
          duration: 1000
        })
      } catch (err) {
        ElMessage.error('Failed to copy to clipboard')
      }
    }
    
    const goBack = () => {
      router.push('/')
    }
    
    const formatDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleString()
    }
    
    const scrollToBottom = () => {
      if (conversationArea.value) {
        conversationArea.value.scrollTop = conversationArea.value.scrollHeight
      }
    }
    
    const handleExceed = () => {
      ElMessage.warning('Maximum 20 images allowed')
    }
    
    const beforeUpload = (file) => {
      const isValidType = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'].includes(file.type)
      const isValidSize = file.size <= 5 * 1024 * 1024
      
      if (!isValidType) {
        ElMessage.error('Only JPG, PNG, GIF, and WebP images are allowed')
        return false
      }
      if (!isValidSize) {
        ElMessage.error('Image size must be less than 5MB')
        return false
      }
      return true
    }
    
    onMounted(() => {
      loadSession()
    })
    
    return {
      loading,
      session,
      inputMessage,
      fileList,
      generating,
      regeneratingTitle,
      error,
      conversationArea,
      uploadRef,
      isFirstMessage,
      sendMessage,
      retryLastRequest,
      regenerateTitle,
      copyToClipboard,
      goBack,
      formatDate,
      handleExceed,
      beforeUpload,
      ArrowLeft
    }
  }
}
</script>

<style scoped>
.session-detail {
  min-height: 100vh;
  background: #f5f7fa;
}

.header {
  background: white;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  padding: 20px;
}

.header-title {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 15px;
  min-width: 0;
}

.header-title h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.main-content {
  padding: 0;
  height: calc(100vh - 80px);
  overflow: hidden;
}

.loading-card {
  margin: 20px;
}

.error-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.conversation-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.conversation-area {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f5f7fa;
}

.message {
  margin-bottom: 20px;
  display: flex;
}

.user-message {
  justify-content: flex-end;
}

.assistant-message {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  background: white;
  padding: 15px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: relative;
}

.user-message .message-content {
  background: #409eff;
  color: white;
}

.message-images {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 10px;
  margin-bottom: 10px;
}

.message-image {
  width: 100%;
  height: 100px;
  border-radius: 8px;
  cursor: pointer;
}

.message-text {
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.6;
}

.message-meta {
  margin-top: 8px;
  font-size: 12px;
  opacity: 0.7;
}

.message-actions {
  margin-top: 10px;
}

.input-area {
  background: white;
  border-top: 1px solid #ebeef5;
  padding: 20px;
}

.upload-area {
  margin-bottom: 15px;
}

.upload-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.text-input-area {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}

.text-input-area .el-input {
  flex: 1;
}

.send-button {
  height: auto;
}

@media (max-width: 768px) {
  .header {
    flex-wrap: wrap;
  }
  
  .header-title h2 {
    font-size: 16px;
  }
  
  .message-content {
    max-width: 85%;
  }
  
  .text-input-area {
    flex-direction: column;
  }
  
  .send-button {
    width: 100%;
  }
}
</style>
