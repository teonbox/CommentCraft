<template>
  <div class="user-management">
    <el-page-header @back="$router.push('/')" title="用户管理" />
    <div class="content">
      <div class="actions">
        <el-input v-model="searchText" placeholder="搜索用户" style="width: 300px" clearable />
        <el-button type="primary" @click="showCreateDialog = true">创建用户</el-button>
      </div>
      <el-table :data="filteredUsers" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column label="角色">
          <template #default="{ row }">{{ row.is_admin ? '管理员' : '普通用户' }}</template>
        </el-table-column>
        <el-table-column label="创建时间">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <el-dialog v-model="showCreateDialog" title="创建用户">
      <el-form :model="form">
        <el-form-item label="用户名">
          <el-input v-model="form.username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.is_admin">
            <el-option label="普通用户" :value="false" />
            <el-option label="管理员" :value="true" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>
    
    <el-dialog v-model="showEditDialog" title="编辑用户">
      <el-form :model="editForm">
        <el-form-item label="新密码（留空不修改）">
          <el-input v-model="editForm.password" type="password" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.is_admin">
            <el-option label="普通用户" :value="false" />
            <el-option label="管理员" :value="true" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'

export default {
  setup() {
    const users = ref([])
    const searchText = ref('')
    const showCreateDialog = ref(false)
    const showEditDialog = ref(false)
    const form = ref({ username: '', password: '', is_admin: false })
    const editForm = ref({ password: '', is_admin: false })
    const editingUserId = ref(null)

    const filteredUsers = computed(() => {
      if (!searchText.value) return users.value
      return users.value.filter(u => u.username.includes(searchText.value))
    })

    const loadUsers = async () => {
      const res = await api.listUsers()
      users.value = res.data
    }

    const handleCreate = async () => {
      try {
        await api.createUser(form.value)
        showCreateDialog.value = false
        form.value = { username: '', password: '', is_admin: false }
        ElMessage.success('创建成功')
        loadUsers()
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '创建失败')
      }
    }

    const handleEdit = (user) => {
      editingUserId.value = user.id
      editForm.value = { password: '', is_admin: user.is_admin }
      showEditDialog.value = true
    }

    const handleUpdate = async () => {
      try {
        const data = { is_admin: editForm.value.is_admin }
        if (editForm.value.password) data.password = editForm.value.password
        await api.updateUser(editingUserId.value, data)
        showEditDialog.value = false
        ElMessage.success('更新成功')
        loadUsers()
      } catch (error) {
        ElMessage.error('更新失败')
      }
    }

    const handleDelete = async (user) => {
      try {
        await ElMessageBox.confirm(`确定删除用户 ${user.username}？`, '确认删除', { type: 'warning' })
        await api.deleteUser(user.id)
        ElMessage.success('删除成功')
        loadUsers()
      } catch (error) {
        if (error !== 'cancel') ElMessage.error('删除失败')
      }
    }

    const formatTime = (time) => new Date(time).toLocaleString('zh-CN')

    onMounted(loadUsers)

    return {
      users, searchText, filteredUsers, showCreateDialog, showEditDialog,
      form, editForm, handleCreate, handleEdit, handleUpdate, handleDelete, formatTime
    }
  }
}
</script>

<style scoped>
.user-management { padding: 20px; min-height: 100vh; background: #f5f5f5; }
.content { max-width: 1200px; margin: 20px auto; background: white; padding: 20px; border-radius: 8px; }
.actions { margin-bottom: 20px; display: flex; gap: 10px; }
</style>
