<template>
  <div class="prompt-management-container">
    <el-container>
      <el-header class="page-header">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <h2>提示词管理</h2>
        <div></div>
      </el-header>
      
      <el-main>
        <div class="main-content">
          <el-card>
            <div class="selector">
              <el-select v-model="selectedPlatform" placeholder="选择平台" @change="loadPrompt">
                <el-option label="大众点评 - 美食" value="dianping_food" />
                <el-option label="大众点评 - 酒店民宿" value="dianping_hotel" />
                <el-option label="携程旅游" value="ctrip" />
                <el-option label="京东/淘宝" value="jd_taobao" />
              </el-select>
              
              <el-select v-model="selectedType" placeholder="选择类型" @change="loadPrompt">
                <el-option label="标题生成" value="title" />
                <el-option label="评论生成" value="comment" />
              </el-select>
            </div>
            
            <div v-if="currentPrompt" class="prompt-editor">
              <div class="editor-header">
                <h3>提示词内容</h3>
                <el-button size="small" @click="showVersions = true">
                  查看历史版本
                </el-button>
              </div>
              
              <el-input
                v-model="promptContent"
                type="textarea"
                :rows="15"
                placeholder="请输入提示词内容"
              />
              
              <div class="prompt-tips">
                <p><strong>占位符说明：</strong></p>
                <ul>
                  <li><code>{images}</code> - 图片信息（系统会自动替换为实际图片或"无图片"）</li>
                  <li><code>{description}</code> - 用户输入的描述</li>
                  <li><code>{comment_type}</code> - 评价类型（仅评论生成时使用）</li>
                </ul>
              </div>
              
              <div class="editor-footer">
                <div class="info">
                  <span>创建人：{{ currentPrompt.created_by }}</span>
                  <span>创建时间：{{ formatTime(currentPrompt.created_at) }}</span>
                </div>
                <el-button type="primary" @click="savePrompt" :loading="saving">
                  保存修改
                </el-button>
              </div>
            </div>
            
            <div v-else class="empty-state">
              <el-empty description="请选择平台和类型">
              </el-empty>
            </div>
          </el-card>
        </div>
      </el-main>
    </el-container>
    
    <!-- Version History Dialog -->
    <el-dialog
      v-model="showVersions"
      title="历史版本"
      width="90%"
      :style="{ maxWidth: '800px' }"
    >
      <el-table :data="versions" stripe>
        <el-table-column prop="id" label="版本ID" width="80" />
        <el-table-column prop="created_by" label="创建人" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="内容预览">
          <template #default="{ row }">
            <div class="content-preview">{{ row.content }}</div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" @click="rollbackToVersion(row.id)">
              回滚
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="showVersions = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { promptApi } from '@/api'

const router = useRouter()
const store = useStore()

const selectedPlatform = ref('')
const selectedType = ref('')
const currentPrompt = ref(null)
const promptContent = ref('')
const versions = ref([])
const showVersions = ref(false)
const saving = ref(false)

const loadPrompt = async () => {
  if (!selectedPlatform.value || !selectedType.value) {
    currentPrompt.value = null
    return
  }
  
  try {
    const prompt = await promptApi.getPrompt(selectedPlatform.value, selectedType.value)
    currentPrompt.value = prompt
    promptContent.value = prompt.content
  } catch (error) {
    console.error('Failed to load prompt:', error)
    ElMessage.error('加载提示词失败')
  }
}

const savePrompt = async () => {
  if (!promptContent.value.trim()) {
    ElMessage.warning('提示词内容不能为空')
    return
  }
  
  saving.value = true
  try {
    await promptApi.updatePrompt(selectedPlatform.value, selectedType.value, {
      content: promptContent.value
    })
    ElMessage.success('提示词已保存')
    loadPrompt()
  } catch (error) {
    console.error('Failed to save prompt:', error)
  } finally {
    saving.value = false
  }
}

const loadVersions = async () => {
  if (!selectedPlatform.value || !selectedType.value) return
  
  try {
    versions.value = await promptApi.getPromptVersions(selectedPlatform.value, selectedType.value)
    showVersions.value = true
  } catch (error) {
    console.error('Failed to load versions:', error)
    ElMessage.error('加载历史版本失败')
  }
}

const rollbackToVersion = async (versionId) => {
  try {
    await ElMessageBox.confirm('确定要回滚到这个版本吗？', '确认回滚', {
      type: 'warning'
    })
    
    await promptApi.rollbackPrompt(versionId)
    ElMessage.success('已回滚到选定版本')
    showVersions.value = false
    loadPrompt()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to rollback:', error)
    }
  }
}

const formatTime = (timeStr) => {
  return new Date(timeStr).toLocaleString('zh-CN')
}

const goBack = () => {
  router.push('/')
}

onMounted(() => {
  // Load versions when opening dialog
  const originalLoadVersions = loadVersions
  loadVersions = async () => {
    await originalLoadVersions()
  }
})

// Watch showVersions to load versions
const unwatchShowVersions = ref(null)
onMounted(() => {
  unwatchShowVersions.value = () => {
    if (showVersions.value) {
      loadVersions()
    }
  }
})
</script>

<style scoped>
.prompt-management-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  box-shadow: 0 2px 4px rgba(0,0,0,.08);
  padding: 0 20px;
}

.page-header h2 {
  margin: 0;
  color: #303133;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.selector {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.selector .el-select {
  flex: 1;
  min-width: 200px;
}

.prompt-editor {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.editor-header h3 {
  margin: 0;
  color: #303133;
}

.prompt-tips {
  background: #f5f7fa;
  padding: 15px;
  border-radius: 4px;
  font-size: 14px;
}

.prompt-tips p {
  margin: 0 0 8px 0;
  color: #606266;
}

.prompt-tips ul {
  margin: 0;
  padding-left: 20px;
}

.prompt-tips li {
  margin: 5px 0;
  color: #606266;
}

.prompt-tips code {
  background: #e6a23c;
  color: white;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: monospace;
}

.editor-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 15px;
  border-top: 1px solid #dcdfe6;
}

.info {
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 14px;
  color: #909399;
}

.empty-state {
  padding: 40px;
}

.content-preview {
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
  color: #606266;
}

@media (max-width: 768px) {
  .selector {
    flex-direction: column;
  }
  
  .selector .el-select {
    width: 100%;
  }
  
  .editor-footer {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>
