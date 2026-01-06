<template>
  <div class="session-container">
    <el-container>
      <el-header class="session-header">
        <div class="header-left">
          <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
          <h3>{{ session?.title || '加载中...' }}</h3>
          <el-tag v-if="session">{{ getPlatformName(session.platform) }}</el-tag>
        </div>
        <div class="header-right">
          <el-button 
            type="primary" 
            size="small" 
            @click="handleRegenerateTitle"
            :loading="regeneratingTitle"
          >
            重新生成标题
          </el-button>
        </div>
      </el-header>
      
      <el-main class="session-main">
        <div class="messages-container" ref="messagesContainer">
          <div v-if="!session || session.messages.length === 0" class="empty-messages">
            <el-empty description="开始对话吧！上传图片并输入描述来生成评论">
              <template #image>
                <el-icon :size="80"><chat-dot-round /></el-icon>
              </template>
            </el-empty>
          </div>
          
          <div v-else class="messages-list">
            <div 
              v-for="(message, index) in session.messages" 
              :key="index"
              :class="['message-item', message.role === 'user' ? 'user-message' : 'assistant-message']"
            >
              <div class="message-avatar">
                <el-avatar v-if="message.role === 'user'">
                  <el-icon><user /></el-icon>
                </el-avatar>
                <el-avatar v-else type="info">
                  <el-icon><robot /></el-icon>
                </el-avatar>
              </div>
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div v-if="message.role === 'assistant'" class="message-actions">
                  <el-button type="primary" size="small" :icon="DocumentCopy" @click="copyToClipboard(message.content)">
                    复制
                  </el-button>
                </div>
                <div class="message-time">
                  {{ formatTime(message.timestamp) }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-main>
      
      <el-footer class="session-footer">
        <div class="input-container">
          <div v-if="uploadedFiles.length > 0" class="uploaded-files">
            <el-tag 
              v-for="(file, index) in uploadedFiles" 
              :key="index"
              closable
              @close="removeFile(index)"
            >
              {{ file.name }}
            </el-tag>
          </div>
          
          <div class="input-actions">
            <el-upload
              ref="uploadRef"
              :auto-upload="false"
              :show-file-list="false"
              :on-change="handleFileChange"
              :accept="'image/*'"
              multiple
              :limit="20"
            >
              <el-button :icon="Picture" :disabled="generating">上传图片</el-button>
            </el-upload>
            
            <el-input
              v-model="inputText"
              type="textarea"
              :rows="3"
              placeholder="输入描述文字..."
              :disabled="generating"
              @keydown.enter.ctrl="handleGenerate"
            />
            
            <el-button 
              type="primary" 
              :icon="Promotion"
              :loading="generating"
              @click="handleGenerate"
              :disabled="!inputText.trim()"
            >
              {{ session && session.messages.length === 0 ? '生成评论' : '继续优化' }}
            </el-button>
          </div>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { useStore } from 'vuex'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  ArrowLeft, Picture, Promotion, DocumentCopy, 
  ChatDotRound, User, Robot 
} from '@element-plus/icons-vue'
import { sessionAPI, generateAPI } from '../api'

export default {
  name: 'Session',
  components: {
    ArrowLeft,
    Picture,
    Promotion,
    DocumentCopy,
    ChatDotRound,
    User,
    Robot
  },
  setup() {
    const store = useStore()
    const router = useRouter()
    const route = useRoute()
    
    const session = ref(null)
    const inputText = ref('')
    const uploadedFiles = ref([])
    const uploadedPaths = ref([])
    const generating = ref(false)
    const regeneratingTitle = ref(false)
    const messagesContainer = ref(null)
    const uploadRef = ref(null)
    
    const sessionId = computed(() => parseInt(route.params.id))
    const platforms = computed(() => store.state.platforms.platforms)
    
    const fetchSession = async () => {
      try {
        const data = await sessionAPI.getSession(sessionId.value)
        session.value = data
      } catch (error) {
        console.error('Failed to fetch session:', error)
        ElMessage.error('加载会话失败')
        router.push('/')
      }
    }
    
    const handleFileChange = (file) => {
      if (uploadedFiles.value.length >= 20) {
        ElMessage.warning('最多上传20张图片')
        return
      }
      uploadedFiles.value.push(file)
    }
    
    const removeFile = (index) => {
      uploadedFiles.value.splice(index, 1)
    }
    
    const uploadFiles = async () => {
      if (uploadedFiles.value.length === 0) {
        return []
      }
      
      try {
        const files = uploadedFiles.value.map(f => f.raw)
        const response = await sessionAPI.uploadImages(sessionId.value, files)
        return response.files || []
      } catch (error) {
        console.error('Failed to upload files:', error)
        throw error
      }
    }
    
    const handleGenerate = async () => {
      if (!inputText.value.trim()) {
        ElMessage.warning('请输入描述文字')
        return
      }
      
      generating.value = true
      
      try {
        // Upload files if any
        let imagePaths = []
        if (uploadedFiles.value.length > 0) {
          imagePaths = await uploadFiles()
          uploadedFiles.value = []
        }
        
        // Generate title if not generated yet
        if (!session.value.title_generated) {
          try {
            const titleResponse = await generateAPI.generateTitle({
              session_id: sessionId.value,
              text: inputText.value,
              image_paths: imagePaths.length > 0 ? imagePaths : null
            })
            session.value.title = titleResponse.content
            session.value.title_generated = true
          } catch (error) {
            console.error('Failed to generate title:', error)
            // Continue with default title
          }
        }
        
        // Generate comment
        const response = await generateAPI.generateComment({
          session_id: sessionId.value,
          text: inputText.value,
          image_paths: imagePaths.length > 0 ? imagePaths : null
        })
        
        // Reload session to get updated messages
        await fetchSession()
        
        // Clear input
        inputText.value = ''
        uploadedPaths.value = []
        
        // Scroll to bottom
        await nextTick()
        scrollToBottom()
        
        ElMessage.success('生成成功')
      } catch (error) {
        console.error('Failed to generate:', error)
        ElMessage.error('生成失败，请重试')
      } finally {
        generating.value = false
      }
    }
    
    const handleRegenerateTitle = async () => {
      if (!session.value) return
      
      regeneratingTitle.value = true
      try {
        // Use the first user message if available
        let text = '重新生成标题'
        let imagePaths = null
        
        if (session.value.messages.length > 0) {
          const firstUserMsg = session.value.messages.find(m => m.role === 'user')
          if (firstUserMsg) {
            text = firstUserMsg.content
            imagePaths = firstUserMsg.images
          }
        }
        
        const response = await generateAPI.generateTitle({
          session_id: sessionId.value,
          text: text,
          image_paths: imagePaths
        })
        
        session.value.title = response.content
        ElMessage.success('标题已重新生成')
      } catch (error) {
        console.error('Failed to regenerate title:', error)
        ElMessage.error('重新生成标题失败')
      } finally {
        regeneratingTitle.value = false
      }
    }
    
    const copyToClipboard = async (text) => {
      try {
        await navigator.clipboard.writeText(text)
        ElMessage.success('已复制到剪贴板')
        setTimeout(() => {
          // Auto dismiss handled by element-plus
        }, 1000)
      } catch (error) {
        console.error('Failed to copy:', error)
        ElMessage.error('复制失败')
      }
    }
    
    const scrollToBottom = () => {
      if (messagesContainer.value) {
        messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
      }
    }
    
    const goBack = () => {
      router.push('/')
    }
    
    const getPlatformName = (platformId) => {
      const platform = platforms.value.find(p => p.id === platformId)
      return platform ? platform.name : platformId
    }
    
    const formatTime = (timestamp) => {
      const date = new Date(timestamp)
      return date.toLocaleString('zh-CN')
    }
    
    onMounted(async () => {
      await store.dispatch('platforms/fetchPlatforms')
      await fetchSession()
      scrollToBottom()
    })
    
    watch(() => session.value?.messages, () => {
      nextTick(() => {
        scrollToBottom()
      })
    }, { deep: true })
    
    return {
      session,
      inputText,
      uploadedFiles,
      generating,
      regeneratingTitle,
      messagesContainer,
      uploadRef,
      sessionId,
      platforms,
      ArrowLeft,
      Picture,
      Promotion,
      DocumentCopy,
      handleFileChange,
      removeFile,
      handleGenerate,
      handleRegenerateTitle,
      copyToClipboard,
      goBack,
      getPlatformName,
      formatTime
    }
  }
}
</script>

<style scoped>
.session-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.session-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.header-left h3 {
  margin: 0;
  max-width: 400px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-main {
  flex: 1;
  padding: 0;
  overflow: hidden;
  background: #f5f5f5;
}

.messages-container {
  height: 100%;
  overflow-y: auto;
  padding: 20px;
}

.empty-messages {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.messages-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message-item {
  display: flex;
  gap: 10px;
  max-width: 80%;
}

.user-message {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.assistant-message {
  align-self: flex-start;
}

.message-avatar {
  flex-shrink: 0;
}

.message-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.message-text {
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.1);
  white-space: pre-wrap;
  word-break: break-word;
}

.user-message .message-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.message-actions {
  display: flex;
  gap: 5px;
}

.message-time {
  font-size: 12px;
  color: #999;
}

.session-footer {
  padding: 20px;
  background: white;
  border-top: 1px solid #eee;
  height: auto;
}

.input-container {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.uploaded-files {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.input-actions {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}

.input-actions .el-input {
  flex: 1;
}

@media (max-width: 768px) {
  .session-header {
    flex-direction: column;
    height: auto;
    padding: 10px;
    gap: 10px;
  }
  
  .header-left {
    width: 100%;
    justify-content: space-between;
  }
  
  .header-left h3 {
    font-size: 14px;
    max-width: 150px;
  }
  
  .message-item {
    max-width: 90%;
  }
  
  .input-actions {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
