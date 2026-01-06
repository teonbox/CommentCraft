<template>
  <div class="template-management-container">
    <el-container>
      <el-header class="page-header">
        <div class="header-left">
          <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
          <h2>提示词管理</h2>
        </div>
      </el-header>
      
      <el-main class="page-main">
        <div class="selector">
          <el-select v-model="selectedPlatform" placeholder="选择平台" @change="handlePlatformChange">
            <el-option
              v-for="platform in platforms"
              :key="platform.id"
              :label="platform.name"
              :value="platform.id"
            />
          </el-select>
          
          <el-select v-model="selectedType" placeholder="选择类型" @change="handleTypeChange">
            <el-option label="标题生成" value="title" />
            <el-option label="评论生成" value="comment" />
          </el-select>
        </div>
        
        <el-card v-if="currentTemplate" class="template-editor">
          <template #header>
            <div class="card-header">
              <span>当前提示词</span>
              <div>
                <el-button type="primary" :icon="Edit" @click="showEditDialog = true">
                  编辑
                </el-button>
                <el-button type="info" :icon="Clock" @click="showHistoryDialog = true">
                  版本历史
                </el-button>
              </div>
            </div>
          </template>
          
          <div class="template-content">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="平台">
                {{ getPlatformName(currentTemplate.platform) }}
              </el-descriptions-item>
              <el-descriptions-item label="类型">
                {{ currentTemplate.type === 'title' ? '标题生成' : '评论生成' }}
              </el-descriptions-item>
              <el-descriptions-item label="创建者">
                {{ currentTemplate.created_by }}
              </el-descriptions-item>
              <el-descriptions-item label="创建时间">
                {{ formatDate(currentTemplate.created_at) }}
              </el-descriptions-item>
            </el-descriptions>
            
            <el-divider />
            
            <div class="content-display">
              <h4>提示词内容：</h4>
              <pre>{{ currentTemplate.content }}</pre>
            </div>
          </div>
        </el-card>
        
        <el-empty v-else description="请选择平台和类型" />
      </el-main>
    </el-container>
    
    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑提示词" width="800px">
      <el-input
        v-model="editContent"
        type="textarea"
        :rows="15"
        placeholder="输入提示词内容"
      />
      <el-alert
        title="提示"
        type="info"
        :closable="false"
        style="margin-top: 10px"
      >
        使用 {text} 作为用户输入的占位符，使用 {images} 作为图片的占位符
      </el-alert>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate" :loading="updating">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- History Dialog -->
    <el-dialog v-model="showHistoryDialog" title="版本历史" width="900px">
      <el-table :data="history" stripe max-height="500">
        <el-table-column prop="id" label="版本ID" width="80" />
        <el-table-column prop="created_by" label="创建者" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="content" label="内容预览">
          <template #default="{ row }">
            {{ row.content.substring(0, 50) }}{{ row.content.length > 50 ? '...' : '' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleViewVersion(row)">查看</el-button>
            <el-button size="small" type="warning" @click="handleRollback(row)">回滚</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
    
    <!-- View Version Dialog -->
    <el-dialog v-model="showVersionDialog" title="查看版本" width="800px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="版本ID">{{ viewVersion?.id }}</el-descriptions-item>
        <el-descriptions-item label="创建者">{{ viewVersion?.created_by }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDate(viewVersion?.created_at) }}
        </el-descriptions-item>
      </el-descriptions>
      <el-divider />
      <div class="content-display">
        <h4>内容：</h4>
        <pre>{{ viewVersion?.content }}</pre>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Edit, Clock } from '@element-plus/icons-vue'
import { templateAPI } from '../../api'

export default {
  name: 'TemplateManagement',
  components: {
    ArrowLeft,
    Edit,
    Clock
  },
  setup() {
    const store = useStore()
    const router = useRouter()
    
    const selectedPlatform = ref('')
    const selectedType = ref('')
    const currentTemplate = ref(null)
    const history = ref([])
    const editContent = ref('')
    const viewVersion = ref(null)
    
    const showEditDialog = ref(false)
    const showHistoryDialog = ref(false)
    const showVersionDialog = ref(false)
    const updating = ref(false)
    
    const platforms = computed(() => store.state.platforms.platforms)
    
    const fetchTemplate = async () => {
      if (!selectedPlatform.value || !selectedType.value) {
        return
      }
      
      try {
        const template = await templateAPI.getTemplate(selectedPlatform.value, selectedType.value)
        currentTemplate.value = template
      } catch (error) {
        console.error('Failed to fetch template:', error)
        currentTemplate.value = null
      }
    }
    
    const fetchHistory = async () => {
      if (!selectedPlatform.value || !selectedType.value) {
        return
      }
      
      try {
        history.value = await templateAPI.getTemplateHistory(selectedPlatform.value, selectedType.value)
      } catch (error) {
        console.error('Failed to fetch history:', error)
      }
    }
    
    const handlePlatformChange = () => {
      if (selectedType.value) {
        fetchTemplate()
      }
    }
    
    const handleTypeChange = () => {
      if (selectedPlatform.value) {
        fetchTemplate()
      }
    }
    
    const handleUpdate = async () => {
      if (!editContent.value.trim()) {
        ElMessage.warning('请输入提示词内容')
        return
      }
      
      updating.value = true
      try {
        await templateAPI.updateTemplate(
          selectedPlatform.value,
          selectedType.value,
          { content: editContent.value }
        )
        ElMessage.success('更新成功')
        showEditDialog.value = false
        await fetchTemplate()
      } catch (error) {
        console.error('Failed to update template:', error)
      } finally {
        updating.value = false
      }
    }
    
    const handleViewVersion = (version) => {
      viewVersion.value = version
      showVersionDialog.value = true
    }
    
    const handleRollback = async (version) => {
      try {
        await ElMessageBox.confirm(`确定要回滚到版本 ${version.id} 吗？`, '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        await templateAPI.rollbackTemplate(version.id)
        ElMessage.success('回滚成功')
        showHistoryDialog.value = false
        await fetchTemplate()
      } catch (error) {
        if (error !== 'cancel') {
          console.error('Failed to rollback:', error)
        }
      }
    }
    
    const goBack = () => {
      router.push('/')
    }
    
    const getPlatformName = (platformId) => {
      const platform = platforms.value.find(p => p.id === platformId)
      return platform ? platform.name : platformId
    }
    
    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }
    
    // Watch for edit dialog open
    const openEditDialog = () => {
      editContent.value = currentTemplate.value?.content || ''
      showEditDialog.value = true
    }
    
    // Watch for history dialog open
    const openHistoryDialog = () => {
      fetchHistory()
      showHistoryDialog.value = true
    }
    
    onMounted(async () => {
      await store.dispatch('platforms/fetchPlatforms')
    })
    
    return {
      selectedPlatform,
      selectedType,
      currentTemplate,
      history,
      editContent,
      viewVersion,
      showEditDialog,
      showHistoryDialog,
      showVersionDialog,
      updating,
      platforms,
      ArrowLeft,
      Edit,
      Clock,
      handlePlatformChange,
      handleTypeChange,
      handleUpdate,
      handleViewVersion,
      handleRollback,
      goBack,
      getPlatformName,
      formatDate
    }
  }
}
</script>

<style scoped>
.template-management-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.page-header {
  display: flex;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 20px;
}

.header-left h2 {
  margin: 0;
}

.page-main {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.selector {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.selector .el-select {
  width: 200px;
}

.template-editor {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.template-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.content-display h4 {
  margin: 0 0 10px 0;
}

.content-display pre {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .selector {
    flex-direction: column;
  }
  
  .selector .el-select {
    width: 100%;
  }
  
  .card-header {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }
}
</style>
