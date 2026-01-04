<template>
  <div class="user-management">
    <el-header class="header">
      <div class="header-content">
        <el-button type="primary" link @click="$router.back()">
          <el-icon><arrow-left /></el-icon> 返回
        </el-button>
        <h2>用户管理</h2>
        <el-button type="primary" @click="showCreateDialog = true">
          <el-icon><plus /></el-icon> 新建用户
        </el-button>
      </div>
    </el-header>

    <div class="content">
      <el-input
        v-model="searchText"
        placeholder="搜索用户名"
        clearable
        style="width: 300px; margin-bottom: 20px;"
        @input="handleSearch"
      >
        <template #prefix>
          <el-icon><search /></el-icon>
        </template>
      </el-input>

      <el-table :data="users" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column prop="role" label="角色" width="120">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'info'">
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建用户" width="90%" :style="{ maxWidth: '500px' }">
      <el-form :model="createForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="createForm.username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="createForm.password" type="password" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="createForm.role" style="width: 100%">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreate">创建</el-button>
      </template>
    </el-dialog>

    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑用户" width="90%" :style="{ maxWidth: '500px' }">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="editForm.password" type="password" placeholder="不修改请留空" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role" style="width: 100%">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpdate">更新</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Plus, Search } from '@element-plus/icons-vue'
import { listUsers, createUser, updateUser, deleteUser } from '@/api'

const users = ref([])
const loading = ref(false)
const searchText = ref('')
const showCreateDialog = ref(false)
const showEditDialog = ref(false)

const createForm = ref({
  username: '',
  password: '',
  role: 'user'
})

const editForm = ref({
  id: null,
  username: '',
  password: '',
  role: 'user'
})

const loadUsers = async () => {
  loading.value = true
  try {
    users.value = await listUsers(searchText.value)
  } catch (error) {
    console.error('Error loading users:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  loadUsers()
}

const handleCreate = async () => {
  if (!createForm.value.username || !createForm.value.password) {
    ElMessage.warning('请填写完整信息')
    return
  }

  try {
    await createUser(createForm.value)
    ElMessage.success('用户创建成功')
    showCreateDialog.value = false
    createForm.value = { username: '', password: '', role: 'user' }
    loadUsers()
  } catch (error) {
    console.error('Error creating user:', error)
  }
}

const handleEdit = (row) => {
  editForm.value = {
    id: row.id,
    username: row.username,
    password: '',
    role: row.role
  }
  showEditDialog.value = true
}

const handleUpdate = async () => {
  try {
    const data = { role: editForm.value.role }
    if (editForm.value.password) {
      data.password = editForm.value.password
    }
    
    await updateUser(editForm.value.id, data)
    ElMessage.success('用户更新成功')
    showEditDialog.value = false
    loadUsers()
  } catch (error) {
    console.error('Error updating user:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户 ${row.username} 吗？`,
      '确认删除',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await deleteUser(row.id)
    ElMessage.success('用户已删除')
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Error deleting user:', error)
    }
  }
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.user-management {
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
  flex: 1;
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 30px 20px;
}

@media (max-width: 768px) {
  .content {
    padding: 20px 15px;
  }
}
</style>
