# CommentCraft 开发指南

## 1. 开发环境配置

### 1.1 必需软件

- **Python**: 3.9 或更高版本
- **Node.js**: 16 或更高版本
- **Git**: 版本控制
- **VS Code** (推荐): 开发 IDE

### 1.2 推荐 VS Code 扩展

- Python
- Pylance
- Vue Language Features (Volar)
- ESLint
- Prettier
- SQLite Viewer

### 1.3 克隆项目

```bash
git clone <repository_url>
cd CommentCraft
```

## 2. 后端开发

### 2.1 环境准备

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-test.txt
```

### 2.2 配置文件

复制并修改配置文件：
```bash
cp config.yaml config.local.yaml
```

编辑 `config.local.yaml`，修改必要的配置项。

### 2.3 启动开发服务器

```bash
python main.py
```

服务将在 `http://localhost:8000` 启动。

访问 API 文档: `http://localhost:8000/docs`

### 2.4 代码结构

```
backend/
├── main.py                 # 应用入口
├── config.yaml            # 配置文件
├── app/
│   ├── __init__.py
│   ├── config.py          # 配置加载
│   ├── logger.py          # 日志配置
│   ├── api/               # API 路由
│   │   ├── auth.py       # 认证 API
│   │   ├── users.py      # 用户 API
│   │   ├── sessions.py   # Session API
│   │   └── prompts.py    # 提示词 API
│   ├── models/            # 数据模型
│   │   ├── database.py   # 数据库操作
│   │   └── schemas.py    # Pydantic 模型
│   ├── services/          # 业务逻辑
│   │   ├── session_service.py  # Session 管理
│   │   └── ai_service.py       # AI 服务
│   └── utils/             # 工具函数
│       └── auth.py        # 认证工具
├── tests/                 # 单元测试
└── data/                  # 数据存储
```

### 2.5 添加新 API 端点

#### 步骤 1: 定义数据模型

在 `app/models/schemas.py` 中添加 Pydantic 模型：

```python
from pydantic import BaseModel

class MyRequest(BaseModel):
    field1: str
    field2: int

class MyResponse(BaseModel):
    result: str
```

#### 步骤 2: 创建 API 路由

在 `app/api/` 目录下创建或修改文件：

```python
from fastapi import APIRouter, Depends
from app.models.schemas import MyRequest, MyResponse
from app.utils.auth import get_current_user

router = APIRouter()

@router.post("/my-endpoint", response_model=MyResponse)
async def my_endpoint(
    request: MyRequest,
    current_user: dict = Depends(get_current_user)
):
    # 业务逻辑
    return MyResponse(result="success")
```

#### 步骤 3: 注册路由

在 `main.py` 中注册路由：

```python
from app.api import my_api

app.include_router(my_api.router, prefix="/api/my", tags=["my"])
```

### 2.6 运行测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_auth.py -v

# 运行特定测试用例
pytest tests/test_auth.py::test_login_success -v

# 查看测试覆盖率
pytest tests/ --cov=app --cov-report=html
```

### 2.7 数据库操作

#### 添加新表

在 `app/models/database.py` 的 `_init_db` 方法中添加 SQL：

```python
cursor.execute("""
    CREATE TABLE IF NOT EXISTS my_table (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        field1 TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")
```

#### 添加数据库操作方法

```python
def create_record(self, field1: str) -> int:
    conn = self._get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO my_table (field1) VALUES (?)",
        (field1,)
    )
    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id
```

### 2.8 日志使用

```python
from app.logger import logger

# 不同级别的日志
logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

### 2.9 常见开发任务

#### 添加新平台

1. 在 `database.py` 的 `_create_default_prompts` 中添加平台提示词
2. 在 `session_service.py` 的 `_get_platform_name` 中添加平台名称
3. 更新前端平台选项

#### 修改提示词

1. 通过管理员界面修改（推荐）
2. 或直接修改数据库中的 `prompt_templates` 表

## 3. 前端开发

### 3.1 环境准备

```bash
cd frontend

# 安装依赖
npm install
```

### 3.2 启动开发服务器

```bash
npm run dev
```

开发服务器将在 `http://localhost:5173` 启动。

### 3.3 项目结构

```
frontend/
├── index.html             # HTML 模板
├── vite.config.js         # Vite 配置
├── package.json           # 依赖配置
└── src/
    ├── main.js            # 应用入口
    ├── App.vue            # 根组件
    ├── api/               # API 调用
    │   ├── request.js    # Axios 配置
    │   └── index.js      # API 方法
    ├── store/             # Vuex 状态管理
    │   └── index.js
    ├── router/            # 路由配置
    │   └── index.js
    ├── views/             # 页面组件
    │   ├── Login.vue
    │   ├── Home.vue
    │   ├── Session.vue
    │   ├── Guide.vue
    │   └── admin/
    │       ├── UserManagement.vue
    │       └── PromptManagement.vue
    └── components/        # 可复用组件
```

### 3.4 添加新页面

#### 步骤 1: 创建页面组件

在 `src/views/` 目录下创建 Vue 文件：

```vue
<template>
  <div class="my-page">
    <h1>{{ title }}</h1>
    <p>{{ content }}</p>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const title = ref('我的页面')
const content = ref('页面内容')
</script>

<style scoped>
.my-page {
  padding: 20px;
}
</style>
```

#### 步骤 2: 添加路由

在 `src/router/index.js` 中添加路由：

```javascript
{
  path: '/my-page',
  name: 'MyPage',
  component: () => import('@/views/MyPage.vue'),
  meta: { requiresAuth: true }
}
```

#### 步骤 3: 添加导航链接

在相应的组件中添加导航：

```vue
<el-button @click="$router.push('/my-page')">
  前往我的页面
</el-button>
```

### 3.5 API 调用

#### 在 `src/api/index.js` 中添加 API 方法：

```javascript
export const myApi = {
  getList() {
    return api.get('/my/list')
  },
  create(data) {
    return api.post('/my/create', data)
  },
  update(id, data) {
    return api.put(`/my/${id}`, data)
  },
  delete(id) {
    return api.delete(`/my/${id}`)
  }
}
```

#### 在组件中使用：

```vue
<script setup>
import { ref, onMounted } from 'vue'
import { myApi } from '@/api'
import { ElMessage } from 'element-plus'

const list = ref([])

const loadList = async () => {
  try {
    list.value = await myApi.getList()
  } catch (error) {
    console.error('Failed to load list:', error)
  }
}

onMounted(() => {
  loadList()
})
</script>
```

### 3.6 状态管理

#### 在 Vuex store 中添加状态：

```javascript
// src/store/index.js
export default createStore({
  state: {
    myData: null
  },
  mutations: {
    SET_MY_DATA(state, data) {
      state.myData = data
    }
  },
  actions: {
    updateMyData({ commit }, data) {
      commit('SET_MY_DATA', data)
    }
  },
  getters: {
    getMyData: state => state.myData
  }
})
```

#### 在组件中使用：

```vue
<script setup>
import { computed } from 'vue'
import { useStore } from 'vuex'

const store = useStore()

const myData = computed(() => store.getters.getMyData)

const updateData = (data) => {
  store.dispatch('updateMyData', data)
}
</script>
```

### 3.7 Element Plus 组件使用

常用组件示例：

```vue
<template>
  <!-- 按钮 -->
  <el-button type="primary">主要按钮</el-button>
  
  <!-- 输入框 -->
  <el-input v-model="input" placeholder="请输入内容" />
  
  <!-- 下拉选择 -->
  <el-select v-model="value" placeholder="请选择">
    <el-option label="选项1" value="1" />
    <el-option label="选项2" value="2" />
  </el-select>
  
  <!-- 表格 -->
  <el-table :data="tableData">
    <el-table-column prop="name" label="姓名" />
    <el-table-column prop="age" label="年龄" />
  </el-table>
  
  <!-- 对话框 -->
  <el-dialog v-model="dialogVisible" title="提示">
    <span>这是一段信息</span>
    <template #footer>
      <el-button @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" @click="dialogVisible = false">确定</el-button>
    </template>
  </el-dialog>
  
  <!-- 消息提示 -->
  <el-button @click="showMessage">显示消息</el-button>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const input = ref('')
const value = ref('')
const tableData = ref([])
const dialogVisible = ref(false)

const showMessage = () => {
  ElMessage.success('操作成功')
}
</script>
```

### 3.8 构建生产版本

```bash
npm run build
```

构建产物将在 `dist/` 目录下。

## 4. 调试技巧

### 4.1 后端调试

#### 使用 VS Code 调试

创建 `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "main:app",
        "--reload",
        "--port",
        "8000"
      ],
      "jinja": true,
      "cwd": "${workspaceFolder}/backend"
    }
  ]
}
```

#### 使用 print/logger

```python
from app.logger import logger

logger.debug(f"Variable value: {variable}")
```

#### 使用 FastAPI 自动文档

访问 `http://localhost:8000/docs` 测试 API。

### 4.2 前端调试

#### 使用 Vue DevTools

安装 Vue DevTools 浏览器扩展。

#### 使用 console.log

```javascript
console.log('Variable:', variable)
console.table(arrayData)
console.error('Error:', error)
```

#### 使用断点

在浏览器开发者工具的 Sources 标签中设置断点。

## 5. 代码规范

### 5.1 Python 代码规范

遵循 PEP 8 规范：

- 使用 4 空格缩进
- 类名使用 PascalCase
- 函数名使用 snake_case
- 常量使用 UPPER_CASE
- 每行不超过 100 字符

示例：

```python
class UserService:
    """用户服务类"""
    
    def create_user(self, username: str, password: str) -> int:
        """创建用户
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            用户 ID
        """
        pass
```

### 5.2 JavaScript/Vue 代码规范

- 使用 2 空格缩进
- 使用单引号
- 组件名使用 PascalCase
- 变量名使用 camelCase
- 常量使用 UPPER_CASE

示例：

```vue
<script setup>
import { ref, onMounted } from 'vue'

const userName = ref('')
const MAX_LENGTH = 20

const loadUserData = async () => {
  // 实现
}

onMounted(() => {
  loadUserData()
})
</script>
```

### 5.3 Git 提交规范

使用约定式提交：

```
feat: 添加用户管理功能
fix: 修复登录失败问题
docs: 更新 API 文档
style: 格式化代码
refactor: 重构 Session 服务
test: 添加单元测试
chore: 更新依赖包
```

## 6. 常见问题

### 6.1 后端问题

#### Q: 端口被占用
A: 修改 `config.yaml` 中的端口，或停止占用端口的进程。

#### Q: 数据库锁定
A: SQLite 不支持高并发写入，考虑迁移到 PostgreSQL。

#### Q: AWS Bedrock 调用失败
A: 检查 AWS 凭证配置和 Bedrock 服务是否启用。

### 6.2 前端问题

#### Q: npm install 失败
A: 清除缓存 `npm cache clean --force`，然后重试。

#### Q: 热更新不工作
A: 重启开发服务器，或检查 vite.config.js 配置。

#### Q: Element Plus 样式不生效
A: 确保在 main.js 中导入了 CSS：
```javascript
import 'element-plus/dist/index.css'
```

## 7. 性能优化

### 7.1 后端优化

- 使用数据库索引
- 实现缓存机制
- 异步处理耗时操作
- 限制 API 请求频率

### 7.2 前端优化

- 路由懒加载
- 图片压缩和懒加载
- 使用虚拟滚动
- 代码分割

## 8. 部署前检查清单

- [ ] 修改默认用户密码
- [ ] 更新 JWT 密钥
- [ ] 配置正确的 AWS 凭证
- [ ] 运行所有测试
- [ ] 检查日志配置
- [ ] 优化数据库
- [ ] 前端构建无错误
- [ ] 配置备份策略
- [ ] 配置监控告警
- [ ] 准备回滚方案

## 9. 参考资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [Vue 3 文档](https://vuejs.org/)
- [Element Plus 文档](https://element-plus.org/)
- [Pydantic 文档](https://docs.pydantic.dev/)
- [AWS Bedrock 文档](https://docs.aws.amazon.com/bedrock/)
