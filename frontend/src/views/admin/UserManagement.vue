<template>
  <div class="user-management-container">
    <el-container>
      <el-header class="page-header">
        <div class="header-left">
          <el-button :icon="ArrowLeft" @click="goBack">返回</el-button>
          <h2>用户管理</h2>
        </div>
      </el-header>
      
      <el-main class="page-main">
        <div class="toolbar">
          <el-input
            v-model="searchQuery"
            placeholder="搜索用户名"
            style="width: 300px"
            :prefix-icon="Search"
            clearable
            @input="handleSearch"
          />
          <el-button type="primary" :icon="Plus" @click="showCreateDialog = true">
            创建用户
          </el-button>
        </div>
        
        <el-table :data="filteredUsers" stripe style="width: 100%">
          <el-table-column prop="username" label="用户名" />
          <el-table-column prop="role" label="角色">
            <template #default="{ row }">
              <el-tag :type="row.role === 'admin' ? 'danger' : 'success'">
                {{ row.role === 'admin' ? '管理员' : '普通用户' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="250">
            <template #default="{ row }">
              <el-button size="small" @click="handleEdit(row)">编辑</el-button>
              <el-button 
                size="small" 
                type="danger" 
                @click="handleDelete(row)"
                :disabled="row.username === currentUser?.username"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-main>
    </el-container>
    
    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="创建用户" width="400px">
      <el-form :model="createForm" label-width="80px">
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
        <el-button type="primary" @click="handleCreate" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
    
    <!-- Edit Dialog -->
    <el-dialog v-model="showEditDialog" title="编辑用户" width="400px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input 
            v-model="editForm.password" 
            type="password" 
            show-password
            placeholder="留空则不修改"
          />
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
        <el-button type="primary" @click="handleUpdate" :loading="updating">更新</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Search, Plus } from '@element-plus/icons-vue'
import { userAPI } from '../../api'

export default {
  name: 'UserManagement',
  components: {
    ArrowLeft,
    Search,
    Plus
  },
  setup() {
    const store = useStore()
    const router = useRouter()
    
    const users = ref([])
    const searchQuery = ref('')
    const showCreateDialog = ref(false)
    const showEditDialog = ref(false)
    const creating = ref(false)
    const updating = ref(false)
    
    const createForm = ref({
      username: '',
      password: '',
      role: 'user'
    })
    
    const editForm = ref({
      username: '',
      password: '',
      role: 'user'
    })
    
    const currentUser = computed(() => store.state.auth.user)
    
    const filteredUsers = computed(() => {
      if (!searchQuery.value) {
        return users.value
      }
      return users.value.filter(u => 
        u.username.toLowerCase().includes(searchQuery.value.toLowerCase())
      )
    })
    
    const fetchUsers = async () => {
      try {
        users.value = await userAPI.listUsers()
      } catch (error) {
        console.error('Failed to fetch users:', error)
      }
    }
    
    const handleSearch = async () => {
      if (searchQuery.value.trim()) {
        try {
          users.value = await userAPI.searchUsers(searchQuery.value)
        } catch (error) {
          console.error('Failed to search users:', error)
        }
      } else {
        await fetchUsers()
      }
    }
    
    const handleCreate = async () => {
      if (!createForm.value.username || !createForm.value.password) {
        ElMessage.warning('请填写完整信息')
        return
      }
      
      creating.value = true
      try {
        await userAPI.createUser(createForm.value)
        ElMessage.success('创建成功')
        showCreateDialog.value = false
        createForm.value = { username: '', password: '', role: 'user' }
        await fetchUsers()
      } catch (error) {
        console.error('Failed to create user:', error)
      } finally {
        creating.value = false
      }
    }
    
    const handleEdit = (user) => {
      editForm.value = {
        username: user.username,
        password: '',
        role: user.role
      }
      showEditDialog.value = true
    }
    
    const handleUpdate = async () => {
      updating.value = true
      try {
        const updateData = { role: editForm.value.role }
        if (editForm.value.password) {
          updateData.password = editForm.value.password
        }
        await userAPI.updateUser(editForm.value.username, updateData)
        ElMessage.success('更新成功')
        showEditDialog.value = false
        await fetchUsers()
      } catch (error) {
        console.error('Failed to update user:', error)
      } finally {
        updating.value = false
      }
    }
    
    const handleDelete = async (user) => {
      try {
        await ElMessageBox.confirm(`确定要删除用户 ${user.username} 吗？`, '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })
        
        await userAPI.deleteUser(user.username)
        ElMessage.success('删除成功')
        await fetchUsers()
      } catch (error) {
        if (error !== 'cancel') {
          console.error('Failed to delete user:', error)
        }
      }
    }
    
    const goBack = () => {
      router.push('/')
    }
    
    const formatDate = (dateString) => {
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }
    
    onMounted(() => {
      fetchUsers()
    })
    
    return {
      users,
      filteredUsers,
      searchQuery,
      showCreateDialog,
      showEditDialog,
      creating,
      updating,
      createForm,
      editForm,
      currentUser,
      ArrowLeft,
      Search,
      Plus,
      handleSearch,
      handleCreate,
      handleEdit,
      handleUpdate,
      handleDelete,
      goBack,
      formatDate
    }
  }
}
</script>

<style scoped>
.user-management-container {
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
}

.toolbar {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
  gap: 10px;
  flex-wrap: wrap;
}

@media (max-width: 768px) {
  .toolbar {
    flex-direction: column;
  }
  
  .toolbar .el-input {
    width: 100% !important;
  }
}
</style>
