<template>
  <div class="prompt-management">
    <el-page-header @back="$router.push('/')" title="提示词管理" />
    <div class="content">
      <el-row :gutter="20">
        <el-col :span="6">
          <el-menu @select="handleSelect">
            <el-menu-item v-for="p in prompts" :key="p.id" :index="String(p.id)">
              {{ platformName(p.platform) }} - {{ p.prompt_type === 'title' ? '标题' : '评论' }}
            </el-menu-item>
          </el-menu>
        </el-col>
        <el-col :span="18">
          <div v-if="selectedPrompt">
            <el-input v-model="editContent" type="textarea" :rows="15" />
            <div class="actions">
              <el-button type="primary" @click="handleSave">保存</el-button>
              <el-button @click="showVersions = true">查看历史</el-button>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>
    
    <el-dialog v-model="showVersions" title="版本历史" width="800px">
      <el-table :data="versions">
        <el-table-column label="创建时间">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column prop="content" label="内容" show-overflow-tooltip />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button size="small" @click="handleRollback(row)">回滚</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

export default {
  setup() {
    const prompts = ref([])
    const selectedPrompt = ref(null)
    const editContent = ref('')
    const showVersions = ref(false)
    const versions = ref([])

    const loadPrompts = async () => {
      const res = await api.listPrompts()
      prompts.value = res.data
    }

    const handleSelect = async (id) => {
      const res = await api.getPrompt(id)
      selectedPrompt.value = res.data
      editContent.value = res.data.content
    }

    const handleSave = async () => {
      try {
        await api.updatePrompt(selectedPrompt.value.id, { content: editContent.value })
        ElMessage.success('保存成功')
        loadPrompts()
      } catch (error) {
        ElMessage.error('保存失败')
      }
    }

    const handleRollback = async (version) => {
      try {
        await ElMessageBox.confirm('确定回滚到此版本？', '确认回滚', { type: 'warning' })
        await api.rollbackPrompt(selectedPrompt.value.id, version.id)
        ElMessage.success('回滚成功')
        showVersions.value = false
        handleSelect(String(selectedPrompt.value.id))
      } catch (error) {
        if (error !== 'cancel') ElMessage.error('回滚失败')
      }
    }

    const platformName = (platform) => {
      const map = { dianping: '大众点评', ctrip: '携程旅游', jd_taobao: '京东淘宝' }
      return map[platform] || platform
    }

    const formatTime = (time) => new Date(time).toLocaleString('zh-CN')

    onMounted(loadPrompts)

    return {
      prompts, selectedPrompt, editContent, showVersions, versions,
      handleSelect, handleSave, handleRollback, platformName, formatTime
    }
  }
}
</script>

<style scoped>
.prompt-management { padding: 20px; min-height: 100vh; background: #f5f5f5; }
.content { max-width: 1200px; margin: 20px auto; background: white; padding: 20px; border-radius: 8px; }
.actions { margin-top: 20px; display: flex; gap: 10px; }
</style>
