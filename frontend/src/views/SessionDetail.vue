<template>
  <div class="session-detail">
    <el-page-header @back="$router.push('/')" :title="session?.title || '会话详情'" />
    <div class="chat-container">
      <div class="messages">
        <div v-for="(msg, idx) in session?.messages" :key="idx" :class="['message', msg.role]">
          <div class="message-content">{{ msg.content }}</div>
          <div class="message-time">{{ formatTime(msg.timestamp) }}</div>
          <el-button v-if="msg.role === 'assistant'" size="small" @click="copyText(msg.content)">复制</el-button>
        </div>
      </div>
      <div class="input-area">
        <el-upload v-if="!hasMessages" :auto-upload="false" :on-change="handleFileChange" multiple accept="image/*" drag>
          <el-icon class="el-icon--upload"><upload-filled /></el-icon>
          <div class="el-upload__text">拖拽图片或点击上传</div>
        </el-upload>
        <el-input v-model="inputText" type="textarea" :rows="4" placeholder="输入描述..." />
        <div class="buttons">
          <el-button v-if="!session?.title || session?.title.includes('等待')" type="warning" @click="generateTitle" :loading="titleLoading">生成标题</el-button>
          <el-button type="primary" @click="generateComment" :loading="loading">生成评论</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'

export default {
  setup() {
    const route = useRoute()
    const session = ref(null)
    const inputText = ref('')
    const loading = ref(false)
    const titleLoading = ref(false)
    const uploadedFiles = ref([])

    const hasMessages = computed(() => session.value?.messages?.length > 0)

    const loadSession = async () => {
      try {
        const res = await api.getSession(route.params.id)
        session.value = res.data
      } catch (error) {
        ElMessage.error('加载会话失败')
      }
    }

    const handleFileChange = (file) => {
      uploadedFiles.value.push(file.raw)
    }

    const uploadImages = async () => {
      for (const file of uploadedFiles.value) {
        try {
          await api.uploadImage(route.params.id, file)
        } catch (error) {
          ElMessage.warning(`图片上传失败: ${file.name}`)
        }
      }
      uploadedFiles.value = []
    }

    const generateTitle = async () => {
      if (!inputText.value && !uploadedFiles.value.length) {
        ElMessage.error('请输入描述或上传图片')
        return
      }
      titleLoading.value = true
      try {
        await uploadImages()
        const res = await api.generateTitle({ session_id: route.params.id })
        session.value.title = res.data.content
        ElMessage.success('标题生成成功')
        loadSession()
      } catch (error) {
        ElMessage.error('标题生成失败')
      } finally {
        titleLoading.value = false
      }
    }

    const generateComment = async () => {
      if (!inputText.value) {
        ElMessage.error('请输入描述')
        return
      }
      loading.value = true
      try {
        await uploadImages()
        await api.generateComment({ session_id: route.params.id, description: inputText.value })
        inputText.value = ''
        await loadSession()
        ElMessage.success('评论生成成功')
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '生成失败')
      } finally {
        loading.value = false
      }
    }

    const copyText = async (text) => {
      try {
        await navigator.clipboard.writeText(text)
        ElMessage.success('复制成功')
      } catch {
        ElMessage.error('复制失败')
      }
    }

    const formatTime = (time) => new Date(time).toLocaleString('zh-CN')

    onMounted(loadSession)

    return {
      session, inputText, loading, titleLoading, hasMessages,
      handleFileChange, generateTitle, generateComment, copyText, formatTime
    }
  }
}
</script>

<style scoped>
.session-detail { padding: 20px; min-height: 100vh; background: #f5f5f5; }
.chat-container { max-width: 800px; margin: 20px auto; }
.messages { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; min-height: 400px; }
.message { margin-bottom: 20px; }
.message.user { text-align: right; }
.message.assistant { text-align: left; }
.message-content { display: inline-block; padding: 10px 15px; border-radius: 8px; max-width: 80%; }
.message.user .message-content { background: #409eff; color: white; }
.message.assistant .message-content { background: #f0f0f0; color: #333; }
.message-time { font-size: 12px; color: #999; margin-top: 5px; }
.input-area { background: white; padding: 20px; border-radius: 8px; }
.buttons { margin-top: 10px; display: flex; gap: 10px; }
</style>
