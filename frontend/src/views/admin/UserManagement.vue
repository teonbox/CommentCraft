<template>
  <div class="user-management-container">
    <el-container>
      <el-header class="page-header">
        <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
        <h2>用户管理</h2>
        <div></div>
      </el-header>
      
      <el-main>
        <div class="main-content">
          <div class="toolbar">
            <el-input
              v-model="searchQuery"
              placeholder="搜索用户名"
              style="width: 300px"
              clearable
              @input="handleSearch"
            >
              <template #prefix>
                <el-icon><search /></el-icon>
              </template>
            </el-input>
            <el-button type="primary" :icon="Plus" @click="showCreateDialog = true">
              创建用户
            </el-button>
          </div>
          
          <el-table :data="users" stripe style="width: 100%">
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="role" label="角色">
              <template #default="{ row }">
                <el-tag :type="row.role === 'admin' ? 'danger' : 'primary'">
                  {{ row.role === 'admin' ? '管理员' : '普通用户' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间">
              <template #default="{ row }">
                {{ formatTime(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="250">
              <template #default="{ row }">
                <el-button size="small" @click="editUser(row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteUser(row)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-main>
    </el-container>
    
    <!-- Create User Dialog -->
    <el-dialog
      v-model="showCreateDialog"
      title="创建用户"
      width="90%"
      :style="{ maxWidth: '500px' }"
    >
      <el-form :model="createForm" label-position="top">
        <el-form-item label="用户名">
          <el-input v-model="createForm.username" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="createForm.password" type="password" show-password />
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
    
    <!-- Edit User Dialog -->
    <el-dialog
      v-model="showEditDialog"
      title="编辑用户"
      width="90%"
      :style="{ maxWidth: '500px' }"
    >
      <el-form :model="editForm" label-position="top">
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="新密码（留空则不修改）">
          <el-input v-model="editForm.password" type="password" show-password />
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
        <el-button type="primary" @click="handleUpdate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Plus, Search } from '@element-plus/icons-vue'
import { userApi } from '@/api'

const router = useRouter()

const users = ref([])
const searchQuery = ref('')
const showCreateDialog = ref(false)
const showEditDialog = ref(false)

const createForm = reactive({
  username: '',
  password: '',
  role: 'user'
})

const editForm = reactive({
  id: null,
  username: '',
  password: '',
  role: 'user'
})

const loadUsers = async () => {
  try {
    users.value = await userApi.listUsers()
  } catch (error) {
    console.error('Failed to load users:', error)
  }
}

const handleSearch = async () => {
  if (searchQuery.value) {
    try {
      users.value = await userApi.searchUsers(searchQuery.value)
    } catch (error) {
      console.error('Failed to search users:', error)
    }
  } else {
    loadUsers()
  }
}

const handleCreate = async () => {
  if (!createForm.username || !createForm.password) {
    ElMessage.warning('请填写完整信息')
    return
  }
  
  try {
    await userApi.createUser(createForm)
    ElMessage.success('用户创建成功')
    showCreateDialog.value = false
    createForm.username = ''
    createForm.password = ''
    createForm.role = 'user'
    loadUsers()
  } catch (error) {
    console.error('Failed to create user:', error)
  }
}

const editUser = (user) => {
  editForm.id = user.id
  editForm.username = user.username
  editForm.password = ''
  editForm.role = user.role
  showEditDialog.value = true
}

const handleUpdate = async () => {
  try {
    const data = {}
    if (editForm.password) {
      data.password = editForm.password
    }
    if (editForm.role) {
      data.role = editForm.role
    }
    
    await userApi.updateUser(editForm.id, data)
    ElMessage.success('用户更新成功')
    showEditDialog.value = false
    loadUsers()
  } catch (error) {
    console.error('Failed to update user:', error)
  }
}

const deleteUser = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除用户 ${user.username} 吗？该用户的所有Session也会被删除。`,
      '确认删除',
      { type: 'warning' }
    )
    
    await userApi.deleteUser(user.id)
    ElMessage.success('用户已删除')
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete user:', error)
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
  loadUsers()
})
</script>

<style scoped>
.user-management-container {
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

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  gap: 10px;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .toolbar {
    flex-direction: column;
    align-items: stretch;
  }
  
  .toolbar el-input {
    width: 100% !important;
  }
}
</style>
