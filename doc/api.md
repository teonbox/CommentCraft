# CommentCraft API文档

## 基础信息

- **Base URL**: `http://localhost:8000/api`
- **Content-Type**: `application/json`
- **认证方式**: Bearer Token (JWT)

## 认证

### 登录

**POST** `/auth/login`

请求体：
```json
{
  "username": "test",
  "password": "test",
  "remember_me": false
}
```

响应：
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "username": "test",
    "role": "user",
    "created_at": "2024-01-01T00:00:00"
  }
}
```

## 用户管理

### 获取当前用户信息

**GET** `/users/me`

Headers: `Authorization: Bearer <token>`

响应：
```json
{
  "username": "test",
  "role": "user",
  "created_at": "2024-01-01T00:00:00"
}
```

### 修改密码

**POST** `/users/change-password`

Headers: `Authorization: Bearer <token>`

请求体：
```json
{
  "old_password": "test",
  "new_password": "newpassword"
}
```

响应：
```json
{
  "message": "Password changed successfully"
}
```

### 列出所有用户（管理员）

**GET** `/users/`

Headers: `Authorization: Bearer <admin_token>`

响应：
```json
[
  {
    "username": "test",
    "role": "user",
    "created_at": "2024-01-01T00:00:00"
  },
  {
    "username": "admin",
    "role": "admin",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### 搜索用户（管理员）

**GET** `/users/search?q=test`

Headers: `Authorization: Bearer <admin_token>`

响应：同列出所有用户

### 创建用户（管理员）

**POST** `/users/`

Headers: `Authorization: Bearer <admin_token>`

请求体：
```json
{
  "username": "newuser",
  "password": "password",
  "role": "user"
}
```

响应：
```json
{
  "username": "newuser",
  "role": "user",
  "created_at": "2024-01-01T00:00:00"
}
```

### 更新用户（管理员）

**PUT** `/users/{username}`

Headers: `Authorization: Bearer <admin_token>`

请求体：
```json
{
  "password": "newpassword",  // 可选
  "role": "admin"              // 可选
}
```

响应：
```json
{
  "message": "User updated successfully"
}
```

### 删除用户（管理员）

**DELETE** `/users/{username}`

Headers: `Authorization: Bearer <admin_token>`

响应：
```json
{
  "message": "User deleted successfully"
}
```

## 平台管理

### 列出所有平台

**GET** `/platforms/`

Headers: `Authorization: Bearer <token>`

响应：
```json
[
  {
    "id": "dianping",
    "name": "大众点评",
    "description": "美食和生活服务评论平台"
  },
  {
    "id": "ctrip",
    "name": "携程旅游",
    "description": "旅游和酒店评论平台"
  },
  {
    "id": "jd",
    "name": "京东淘宝",
    "description": "电商购物评论平台"
  }
]
```

## 会话管理

### 创建会话

**POST** `/sessions/`

Headers: `Authorization: Bearer <token>`

请求体：
```json
{
  "platform": "dianping"
}
```

响应：
```json
{
  "id": 1,
  "platform": "dianping",
  "title": "新评论 - 大众点评 - 2024-01-01 10:00",
  "created_at": "2024-01-01T10:00:00",
  "updated_at": "2024-01-01T10:00:00"
}
```

### 列出用户会话

**GET** `/sessions/`

Headers: `Authorization: Bearer <token>`

响应：
```json
[
  {
    "id": 1,
    "platform": "dianping",
    "title": "新评论 - 大众点评 - 2024-01-01 10:00",
    "created_at": "2024-01-01T10:00:00",
    "updated_at": "2024-01-01T10:00:00"
  }
]
```

### 获取会话详情

**GET** `/sessions/{session_id}`

Headers: `Authorization: Bearer <token>`

响应：
```json
{
  "id": 1,
  "user_id": "test",
  "platform": "dianping",
  "title": "美味的川菜体验",
  "title_generated": true,
  "messages": [
    {
      "role": "user",
      "content": "今天去了一家川菜馆，味道很正宗",
      "timestamp": "2024-01-01T10:05:00",
      "images": ["/path/to/image1.jpg"]
    },
    {
      "role": "assistant",
      "content": "这家川菜馆的味道确实很正宗...",
      "timestamp": "2024-01-01T10:05:10",
      "images": null
    }
  ],
  "created_at": "2024-01-01T10:00:00",
  "updated_at": "2024-01-01T10:05:10"
}
```

### 删除会话

**DELETE** `/sessions/{session_id}`

Headers: `Authorization: Bearer <token>`

响应：
```json
{
  "message": "Session deleted successfully"
}
```

### 上传图片

**POST** `/sessions/{session_id}/upload`

Headers: 
- `Authorization: Bearer <token>`
- `Content-Type: multipart/form-data`

请求体（form-data）：
- `files`: 图片文件（可多个）

响应：
```json
{
  "message": "2 images uploaded successfully",
  "files": [
    "/path/to/data/1/uploads/image_0_photo1.jpg",
    "/path/to/data/1/uploads/image_1_photo2.jpg"
  ]
}
```

### 手动清理过期会话

**POST** `/sessions/{session_id}/cleanup`

Headers: `Authorization: Bearer <token>`

响应：
```json
{
  "message": "Cleanup completed: 3 sessions deleted"
}
```

## 生成管理

### 生成标题

**POST** `/generate/title`

Headers: `Authorization: Bearer <token>`

请求体：
```json
{
  "session_id": 1,
  "text": "今天去了一家川菜馆",
  "image_paths": ["/path/to/image1.jpg"]  // 可选
}
```

响应：
```json
{
  "content": "美味的川菜体验",
  "timestamp": "2024-01-01T10:05:00"
}
```

### 生成评论

**POST** `/generate/comment`

Headers: `Authorization: Bearer <token>`

请求体：
```json
{
  "session_id": 1,
  "text": "今天去了一家川菜馆，菜品很辣但是很好吃",
  "image_paths": ["/path/to/image1.jpg", "/path/to/image2.jpg"]  // 可选
}
```

响应：
```json
{
  "content": "这家川菜馆真的让我印象深刻！麻婆豆腐做得特别正宗，麻辣鲜香，豆腐嫩滑入味...",
  "timestamp": "2024-01-01T10:06:00"
}
```

## 提示词模板管理（管理员）

### 获取提示词模板

**GET** `/templates/?platform=dianping&type=title`

Headers: `Authorization: Bearer <admin_token>`

参数：
- `platform`: 平台ID (dianping/ctrip/jd)
- `type`: 类型 (title/comment)

响应：
```json
{
  "id": 1,
  "platform": "dianping",
  "type": "title",
  "content": "请基于用户提供的描述和图片，生成一个简洁的标题...",
  "created_by": "admin",
  "created_at": "2024-01-01T00:00:00"
}
```

### 更新提示词模板

**PUT** `/templates/?platform=dianping&type=title`

Headers: `Authorization: Bearer <admin_token>`

参数：
- `platform`: 平台ID
- `type`: 类型

请求体：
```json
{
  "content": "新的提示词内容..."
}
```

响应：
```json
{
  "id": 2,
  "platform": "dianping",
  "type": "title",
  "content": "新的提示词内容...",
  "created_by": "admin",
  "created_at": "2024-01-02T00:00:00"
}
```

### 获取模板历史版本

**GET** `/templates/history?platform=dianping&type=title`

Headers: `Authorization: Bearer <admin_token>`

参数：
- `platform`: 平台ID
- `type`: 类型

响应：
```json
[
  {
    "id": 2,
    "platform": "dianping",
    "type": "title",
    "content": "新的提示词内容...",
    "created_by": "admin",
    "created_at": "2024-01-02T00:00:00"
  },
  {
    "id": 1,
    "platform": "dianping",
    "type": "title",
    "content": "旧的提示词内容...",
    "created_by": "system",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### 回滚到历史版本

**POST** `/templates/rollback/{template_id}`

Headers: `Authorization: Bearer <admin_token>`

响应：
```json
{
  "id": 3,
  "platform": "dianping",
  "type": "title",
  "content": "旧的提示词内容...",
  "created_by": "admin",
  "created_at": "2024-01-03T00:00:00"
}
```

## 健康检查

### 健康检查端点

**GET** `/health`

响应：
```json
{
  "status": "healthy",
  "app": "CommentCraft",
  "version": "1.0.0"
}
```

## 错误响应

所有API在出错时返回统一格式：

```json
{
  "detail": "错误描述信息"
}
```

常见HTTP状态码：
- `200`: 成功
- `400`: 请求参数错误
- `401`: 未认证或token过期
- `403`: 权限不足
- `404`: 资源不存在
- `500`: 服务器内部错误

## 请求限制

- 图片上传：每个会话最多20张，单张不超过5MB
- 支持的图片格式：JPG, JPEG, PNG, GIF, WebP
- Token有效期：
  - 勾选"记住我"：7天
  - 不勾选：1小时

## 示例代码

### JavaScript (Axios)

```javascript
import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000/api'
})

// 登录
const login = async (username, password) => {
  const response = await api.post('/auth/login', {
    username,
    password,
    remember_me: true
  })
  const token = response.data.access_token
  api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  return response.data
}

// 创建会话
const createSession = async (platform) => {
  const response = await api.post('/sessions/', { platform })
  return response.data
}

// 生成评论
const generateComment = async (sessionId, text, imagePaths) => {
  const response = await api.post('/generate/comment', {
    session_id: sessionId,
    text,
    image_paths: imagePaths
  })
  return response.data
}
```

### Python (requests)

```python
import requests

BASE_URL = 'http://localhost:8000/api'

# 登录
def login(username, password):
    response = requests.post(f'{BASE_URL}/auth/login', json={
        'username': username,
        'password': password,
        'remember_me': True
    })
    return response.json()

# 创建会话
def create_session(token, platform):
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.post(
        f'{BASE_URL}/sessions/',
        headers=headers,
        json={'platform': platform}
    )
    return response.json()

# 生成评论
def generate_comment(token, session_id, text, image_paths=None):
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.post(
        f'{BASE_URL}/generate/comment',
        headers=headers,
        json={
            'session_id': session_id,
            'text': text,
            'image_paths': image_paths
        }
    )
    return response.json()
```

## 注意事项

1. 所有需要认证的API必须在请求头中包含有效的Bearer Token
2. 管理员API只能由role为"admin"的用户访问
3. 用户只能访问和操作自己的会话
4. 图片路径在上传后返回，用于后续的生成请求
5. 生成操作可能需要5-10秒，建议前端显示加载状态
6. 会话超过7天未更新将被自动清理
7. Token过期后需要重新登录获取新token
