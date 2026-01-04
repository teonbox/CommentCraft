<template>
  <div class="session-container">
    <el-header class="header">
      <div class="header-content">
        <el-button type="primary" link @click="$router.back()">
          <el-icon><arrow-left /></el-icon> 返回
        </el-button>
        <h2 class="session-title-text">{{ session?.title || '加载中...' }}</h2>
        <el-tag v-if="session" :type="getPlatformType(session.platform)">
          {{ getPlatformName(session.platform) }}
        </el-tag>
      </div>
    </el-header>

    <div class="session-main">
      <!-- Messages List -->
      <div class="messages-container" ref="messagesRef">
        <div v-if="loadingMessages" class="loading">
          <el-skeleton :rows="3" animated />
        </div>
        
        <div v-else class="messages-list">
          <div
            v-for="message in messages"
            :key="message.id"
            :class="['message', message.role]"
          >
            <div class="message-content">
              <div class="message-text">{{ message.content }}</div>
              <div v-if="message.images && message.images.length > 0" class="message-images">
                <el-image
                  v-for="(img, idx) in message.images"
                  :key="idx"
                  :src="`/${img}`"
                  :preview-src-list="message.images.map(i => `/${i}`)"
                  class="message-image"
                  fit="cover"
                />
              </div>
              <button
                v-if="message.role === 'assistant'"
                class="copy-btn"
                @click="handleCopy(message.content)"
              >
                <el-icon><document-copy /></el-icon> 复制
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <div class="input-container">
        <div class="input-actions">
          <el-upload
            ref="uploadRef"
            multiple
            :auto-upload="false"
            :on-change="handleFileChange"
            :show-file-list="false"
            accept="image/*"
          >
            <el-button type="primary" plain>
              <el-icon><picture /></el-icon> 上传图片
            </el-button>
          </el-upload>
          
          <span v-if="uploadedFiles.length > 0" class="file-count">
            已选择 {{ uploadedFiles.length }} 张图片
          </span>
        </div>

        <el-input
          v-model="inputText"
          type="textarea"
          :rows="4"
          placeholder="请输入描述..."
          :disabled="generating"
        />

        <div class="action-buttons">
          <el-button
            v-if="!session?.title"
            type="primary"
            :loading="generating"
            @click="handleGenerateTitle"
          >
            生成标题
          </el-button>
          <el-button
            v-if="session?.title"
            type="info"
            plain
            :loading="generating"
            @click="handleRegenerateTitle"
          >
            重新生成标题
          </el-button>
          <el-button
            type="success"
            :loading="generating"
            :disabled="!inputText"
            @click="handleGenerateComment"
          >
            {{ messages.length === 0 ? '生成评论' : '优化评论' }}
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  Picture,
  DocumentCopy
} from '@element-plus/icons-vue'
import {
  getSession,
  getSessionMessages,
  generateTitle,
  generateComment,
  optimizeComment
} from '@/api'

const route = useRoute()
const router = useRouter()

const session = ref(null)
const messages = ref([])
const loadingMessages = ref(false)
const generating = ref(false)
const inputText = ref('')
const uploadedFiles = ref([])
const uploadRef = ref(null)
const messagesRef = ref(null)

const loadSession = async () => {
  try {
    const sessionId = parseInt(route.params.id)
    session.value = await getSession(sessionId)
  } catch (error) {
    console.error('Error loading session:', error)
    ElMessage.error('加载会话失败')
    router.back()
  }
}

const loadMessages = async () => {
  loadingMessages.value = true
  try {
    const sessionId = parseInt(route.params.id)
    const response = await getSessionMessages(sessionId)
    messages.value = response.messages || []
    await nextTick()
    scrollToBottom()
  } catch (error) {
    console.error('Error loading messages:', error)
  } finally {
    loadingMessages.value = false
  }
}

const handleFileChange = (file, fileList) => {
  uploadedFiles.value = fileList
}

const handleGenerateTitle = async () => {
  if (!inputText.value) {
    ElMessage.warning('请输入描述')
    return
  }

  generating.value = true
  try {
    const formData = new FormData()
    formData.append('session_id', route.params.id)
    formData.append('description', inputText.value)
    
    uploadedFiles.value.forEach(file => {
      formData.append('images', file.raw)
    })

    const response = await generateTitle(formData)
    session.value.title = response.title
    ElMessage.success('标题生成成功')
    
    await loadMessages()
    inputText.value = ''
    uploadedFiles.value = []
  } catch (error) {
    console.error('Error generating title:', error)
  } finally {
    generating.value = false
  }
}

const handleRegenerateTitle = async () => {
  if (!inputText.value) {
    ElMessage.warning('请输入描述')
    return
  }
  await handleGenerateTitle()
}

const handleGenerateComment = async () => {
  if (!inputText.value) {
    ElMessage.warning('请输入描述或反馈')
    return
  }

  generating.value = true
  try {
    const formData = new FormData()
    formData.append('session_id', route.params.id)
    
    if (messages.value.length === 0) {
      // First generation
      formData.append('description', inputText.value)
      uploadedFiles.value.forEach(file => {
        formData.append('images', file.raw)
      })
      await generateComment(formData)
    } else {
      // Optimization
      formData.append('feedback', inputText.value)
      await optimizeComment(formData)
    }

    ElMessage.success('评论生成成功')
    await loadMessages()
    inputText.value = ''
    uploadedFiles.value = []
  } catch (error) {
    console.error('Error generating comment:', error)
  } finally {
    generating.value = false
  }
}

const handleCopy = async (text) => {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage.success({ message: '复制成功', duration: 1000 })
  } catch (error) {
    console.error('Copy error:', error)
    ElMessage.error('复制失败')
  }
}

const scrollToBottom = () => {
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight
  }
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

onMounted(() => {
  loadSession()
  loadMessages()
})
</script>

<style scoped>
.session-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #f5f7fa;
}

.header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  padding: 0 20px;
  height: 60px;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 15px;
  height: 100%;
}

.session-title-text {
  flex: 1;
  margin: 0;
  font-size: 18px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.messages-list {
  max-width: 800px;
  margin: 0 auto;
}

.message {
  margin-bottom: 20px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 8px;
  position: relative;
}

.message.user .message-content {
  background: #409eff;
  color: white;
}

.message.assistant .message-content {
  background: white;
  color: #303133;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.message-text {
  white-space: pre-wrap;
  word-break: break-word;
}

.message-images {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 8px;
  margin-top: 10px;
}

.message-image {
  width: 100%;
  height: 100px;
  border-radius: 4px;
}

.copy-btn {
  margin-top: 8px;
  padding: 4px 8px;
  background: #f5f7fa;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.copy-btn:hover {
  background: #e4e7ed;
}

.input-container {
  background: white;
  padding: 20px;
  border-top: 1px solid #dcdfe6;
}

.input-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.file-count {
  color: #909399;
  font-size: 14px;
}

.action-buttons {
  display: flex;
  gap: 10px;
  margin-top: 10px;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .header {
    padding: 0 15px;
  }
  
  .session-title-text {
    font-size: 16px;
  }
  
  .message-content {
    max-width: 85%;
  }
  
  .action-buttons {
    flex-wrap: wrap;
  }
  
  .action-buttons .el-button {
    flex: 1;
  }
}
</style>
