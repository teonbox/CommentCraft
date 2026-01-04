<template>
  <div class="prompt-management">
    <el-header class="header">
      <div class="header-content">
        <el-button type="primary" link @click="$router.back()">
          <el-icon><arrow-left /></el-icon> 返回
        </el-button>
        <h2>提示词管理</h2>
      </div>
    </el-header>

    <div class="content">
      <el-card>
        <el-form label-width="100px">
          <el-form-item label="选择平台">
            <el-select v-model="selectedPlatform" @change="handlePlatformChange">
              <el-option label="大众点评" value="dianping" />
              <el-option label="携程旅游" value="ctrip" />
              <el-option label="京东淘宝" value="jd-taobao" />
            </el-select>
          </el-form-item>

          <el-form-item label="提示词类型">
            <el-select v-model="selectedType" @change="handleTypeChange">
              <el-option label="标题生成" value="title" />
              <el-option label="评论生成" value="comment" />
            </el-select>
          </el-form-item>

          <el-form-item label="当前版本">
            <span v-if="currentPrompt">版本 {{ currentPrompt.version }}</span>
          </el-form-item>

          <el-form-item label="提示词内容">
            <el-input
              v-model="promptContent"
              type="textarea"
              :rows="12"
              placeholder="请输入提示词内容"
            />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="handleSave" :loading="saving">
              保存
            </el-button>
            <el-button @click="handleViewHistory">
              查看历史版本
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>

    <!-- History Dialog -->
    <el-dialog
      v-model="showHistoryDialog"
      title="提示词历史版本"
      width="90%"
      :style="{ maxWidth: '800px' }"
    >
      <el-table :data="history" v-loading="loadingHistory">
        <el-table-column prop="version" label="版本" width="80" />
        <el-table-column prop="created_by_username" label="创建人" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              @click="handleViewContent(row)"
            >
              查看
            </el-button>
            <el-button
              type="warning"
              link
              @click="handleRollback(row)"
            >
              回滚
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- Content Dialog -->
    <el-dialog
      v-model="showContentDialog"
      title="查看提示词内容"
      width="90%"
      :style="{ maxWidth: '700px' }"
    >
      <el-input
        :model-value="viewingContent"
        type="textarea"
        :rows="15"
        readonly
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import {
  getPrompt,
  updatePrompt,
  getPromptHistory,
  rollbackPrompt
} from '@/api'

const selectedPlatform = ref('dianping')
const selectedType = ref('title')
const currentPrompt = ref(null)
const promptContent = ref('')
const saving = ref(false)

const showHistoryDialog = ref(false)
const history = ref([])
const loadingHistory = ref(false)

const showContentDialog = ref(false)
const viewingContent = ref('')

const loadPrompt = async () => {
  try {
    currentPrompt.value = await getPrompt(selectedPlatform.value, selectedType.value)
    promptContent.value = currentPrompt.value.content
  } catch (error) {
    console.error('Error loading prompt:', error)
  }
}

const handlePlatformChange = () => {
  loadPrompt()
}

const handleTypeChange = () => {
  loadPrompt()
}

const handleSave = async () => {
  if (!promptContent.value) {
    ElMessage.warning('请输入提示词内容')
    return
  }

  try {
    await ElMessageBox.confirm(
      '确定要保存提示词吗？这将创建一个新版本。',
      '确认保存',
      {
        confirmButtonText: '保存',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    saving.value = true
    await updatePrompt(selectedPlatform.value, selectedType.value, {
      content: promptContent.value
    })
    ElMessage.success('提示词保存成功')
    await loadPrompt()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Error saving prompt:', error)
    }
  } finally {
    saving.value = false
  }
}

const handleViewHistory = async () => {
  showHistoryDialog.value = true
  loadingHistory.value = true
  try {
    const response = await getPromptHistory(selectedPlatform.value, selectedType.value)
    history.value = response.history
  } catch (error) {
    console.error('Error loading history:', error)
  } finally {
    loadingHistory.value = false
  }
}

const handleViewContent = (row) => {
  viewingContent.value = row.content
  showContentDialog.value = true
}

const handleRollback = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要回滚到版本 ${row.version} 吗？这将创建一个新版本。`,
      '确认回滚',
      {
        confirmButtonText: '回滚',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    await rollbackPrompt(row.id)
    ElMessage.success('回滚成功')
    showHistoryDialog.value = false
    await loadPrompt()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Error rolling back:', error)
    }
  }
}

onMounted(() => {
  loadPrompt()
})
</script>

<style scoped>
.prompt-management {
  min-height: 100vh;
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

.header-content h2 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.content {
  max-width: 900px;
  margin: 0 auto;
  padding: 30px 20px;
}

@media (max-width: 768px) {
  .content {
    padding: 20px 15px;
  }
}
</style>
