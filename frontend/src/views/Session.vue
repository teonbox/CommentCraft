<template>
  <div class="session-container">
    <el-container>
      <el-header class="session-header">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <div class="header-title">
          <span>{{ session?.title }}</span>
          <el-button size="small" :icon="Refresh" @click="regenerateTitle" :loading="generatingTitle">
            重新生成标题
          </el-button>
        </div>
        <el-tag>{{ getPlatformName(session?.platform) }}</el-tag>
      </el-header>
      
      <el-main class="session-main">
        <div class="chat-container">
          <!-- Messages -->
          <div class="messages">
            <div
              v-for="(message, index) in session?.messages"
              :key="index"
              :class="['message', message.role]"
            >
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div class="message-time">{{ formatTime(message.timestamp) }}</div>
                <el-button
                  v-if="message.role === 'assistant'"
                  size="small"
                  :icon="CopyDocument"
                  @click="copyText(message.content)"
                >
                  复制
                </el-button>
              </div>
            </div>
            
            <div v-if="generating" class="message assistant">
              <div class="message-content">
                <el-icon class="is-loading"><loading /></el-icon>
                <span>AI正在生成评论...</span>
              </div>
            </div>
          </div>
          
          <!-- Input Area -->
          <div class="input-area">
            <!-- Image Upload (only for first message) -->
            <div v-if="session?.messages?.length === 0" class="upload-section">
              <el-upload
                ref="uploadRef"
                v-model:file-list="fileList"
                :auto-upload="false"
                :on-change="handleFileChange"
                :on-remove="handleFileRemove"
                list-type="picture-card"
                accept="image/*"
                :limit="20"
                multiple
              >
                <el-icon><plus /></el-icon>
              </el-upload>
              <div class="upload-tip">
                支持拖拽上传，最多20张，单张不超过5MB
              </div>
            </div>
            
            <!-- Text Input -->
            <div class="text-input-section">
              <el-input
                v-model="inputText"
                type="textarea"
                :rows="4"
                :placeholder="getPlaceholder()"
                @keydown.enter.ctrl="handleSend"
              />
              
              <div class="input-actions">
                <el-select
                  v-if="session?.messages?.length === 0"
                  v-model="commentType"
                  placeholder="评价类型"
                  style="width: 120px"
                >
                  <el-option label="正面评价" value="positive" />
                  <el-option label="负面评价" value="negative" />
                </el-select>
                
                <el-button
                  type="primary"
                  :loading="generating || uploading"
                  @click="handleSend"
                >
                  {{ session?.messages?.length === 0 ? '生成评论' : '发送' }}
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Plus, CopyDocument, Refresh, Loading } from '@element-plus/icons-vue'
import { sessionApi } from '@/api'

const route = useRoute()
const router = useRouter()

const session = ref(null)
const inputText = ref('')
const commentType = ref('positive')
const fileList = ref([])
const generating = ref(false)
const uploading = ref(false)
const generatingTitle = ref(false)
const uploadRef = ref(null)

const sessionId = parseInt(route.params.id)

const loadSession = async () => {
  try {
    session.value = await sessionApi.getSession(sessionId)
  } catch (error) {
    console.error('Failed to load session:', error)
    ElMessage.error('Session加载失败')
    router.push('/')
  }
}

const handleFileChange = (file) => {
  // Validate file size
  if (file.size > 5 * 1024 * 1024) {
    ElMessage.warning(`文件 ${file.name} 超过5MB限制`)
    const index = fileList.value.findIndex(f => f.uid === file.uid)
    if (index > -1) {
      fileList.value.splice(index, 1)
    }
  }
}

const handleFileRemove = (file) => {
  const index = fileList.value.findIndex(f => f.uid === file.uid)
  if (index > -1) {
    fileList.value.splice(index, 1)
  }
}

const uploadImages = async () => {
  if (fileList.value.length === 0) return true
  
  uploading.value = true
  try {
    const files = fileList.value.map(f => f.raw)
    const result = await sessionApi.uploadImages(sessionId, files)
    
    if (result.failed && result.failed.length > 0) {
      ElMessage.warning(`${result.failed.length}张图片上传失败`)
    }
    
    return result.uploaded.length > 0 || result.failed.length === 0
  } catch (error) {
    console.error('Failed to upload images:', error)
    ElMessage.error('图片上传失败')
    return false
  } finally {
    uploading.value = false
  }
}

const handleSend = async () => {
  if (!inputText.value.trim()) {
    ElMessage.warning('请输入描述内容')
    return
  }
  
  generating.value = true
  
  try {
    // First message: upload images if any
    if (session.value.messages.length === 0 && fileList.value.length > 0) {
      const uploadSuccess = await uploadImages()
      if (!uploadSuccess) {
        generating.value = false
        return
      }
    }
    
    // Generate comment
    const result = await sessionApi.generateComment(
      sessionId,
      inputText.value,
      commentType.value
    )
    
    // Clear input
    inputText.value = ''
    
    // For first message, also generate title if not already done
    if (session.value.messages.length === 0) {
      fileList.value = []
      // Try to generate title
      try {
        await generateTitle()
      } catch (error) {
        console.error('Failed to generate title:', error)
      }
    }
    
    // Reload session to show new messages
    await loadSession()
    
    ElMessage.success('评论生成成功')
  } catch (error) {
    console.error('Failed to generate comment:', error)
    ElMessage.error('评论生成失败，请重试')
  } finally {
    generating.value = false
  }
}

const generateTitle = async () => {
  try {
    const result = await sessionApi.generateTitle(sessionId)
    if (session.value) {
      session.value.title = result.title
    }
  } catch (error) {
    throw error
  }
}

const regenerateTitle = async () => {
  if (session.value.messages.length === 0) {
    ElMessage.warning('请先生成评论后再重新生成标题')
    return
  }
  
  generatingTitle.value = true
  try {
    const result = await sessionApi.generateTitle(sessionId)
    session.value.title = result.title
    ElMessage.success('标题已更新')
  } catch (error) {
    console.error('Failed to regenerate title:', error)
    ElMessage.error('标题生成失败')
  } finally {
    generatingTitle.value = false
  }
}

const copyText = async (text) => {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage({
      message: '已复制',
      type: 'success',
      duration: 1000
    })
  } catch (error) {
    console.error('Failed to copy:', error)
    ElMessage.error('复制失败')
  }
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

const getPlaceholder = () => {
  if (session.value?.messages?.length === 0) {
    return '请描述您想要生成的评论内容...\n例如：今天在这家餐厅吃了烤鸭，味道很不错...'
  } else {
    return '请提供反馈以优化评论...\n例如：能否更突出一下环境氛围...'
  }
}

const formatTime = (timeStr) => {
  return new Date(timeStr).toLocaleString('zh-CN')
}

const goBack = () => {
  router.push('/')
}

onMounted(() => {
  loadSession()
})
</script>

<style scoped>
.session-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.session-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,.08);
  padding: 0 20px;
  gap: 20px;
}

.header-title {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  font-size: 16px;
  overflow: hidden;
}

.header-title span {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-main {
  padding: 0;
}

.chat-container {
  max-width: 900px;
  margin: 0 auto;
  height: calc(100vh - 60px);
  display: flex;
  flex-direction: column;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.message {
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
  box-shadow: 0 2px 4px rgba(0,0,0,.08);
}

.message-text {
  white-space: pre-wrap;
  word-break: break-word;
  margin-bottom: 8px;
}

.message-time {
  font-size: 12px;
  opacity: 0.7;
  margin-top: 4px;
}

.input-area {
  background: white;
  border-top: 1px solid #dcdfe6;
  padding: 20px;
}

.upload-section {
  margin-bottom: 15px;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
}

.text-input-section {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

@media (max-width: 768px) {
  .message-content {
    max-width: 85%;
  }
  
  .header-title span {
    font-size: 14px;
  }
}
</style>
