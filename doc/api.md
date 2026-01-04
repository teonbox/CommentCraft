# API 接口文档

## 基础信息

- 基础URL: `/api`
- 认证方式: JWT Bearer Token
- 请求格式: JSON (除文件上传外)
- 响应格式: JSON

## 认证接口

### 登录
```
POST /api/auth/login
```

**请求体:**
```json
{
  "username": "string",
  "password": "string",
  "remember_me": boolean
}
```

**响应:**
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "username": "string",
  "role": "string",
  "user_id": number
}
```

### 登出
```
POST /api/auth/logout
```

**Headers:** `Authorization: Bearer {token}`

**响应:**
```json
{
  "message": "登出成功"
}
```

### 修改密码
```
POST /api/auth/change-password
```

**Headers:** `Authorization: Bearer {token}`

**请求体:**
```json
{
  "old_password": "string",
  "new_password": "string"
}
```

## 用户管理接口 (仅管理员)

### 获取用户列表
```
GET /api/users?search={keyword}
```

**Headers:** `Authorization: Bearer {token}`

**响应:**
```json
[
  {
    "id": number,
    "username": "string",
    "role": "string",
    "created_at": "string",
    "last_login": "string"
  }
]
```

### 创建用户
```
POST /api/users
```

**请求体:**
```json
{
  "username": "string",
  "password": "string",
  "role": "user|admin"
}
```

### 更新用户
```
PUT /api/users/{user_id}
```

**请求体:**
```json
{
  "password": "string (optional)",
  "role": "user|admin (optional)"
}
```

### 删除用户
```
DELETE /api/users/{user_id}
```

## 会话管理接口

### 获取会话列表
```
GET /api/sessions
```

**响应:**
```json
{
  "sessions": [
    {
      "id": number,
      "user_id": number,
      "platform": "string",
      "title": "string",
      "status": "string",
      "created_at": "string",
      "updated_at": "string",
      "last_activity_at": "string"
    }
  ]
}
```

### 创建会话
```
POST /api/sessions
```

**请求体:**
```json
{
  "platform": "dianping|ctrip|jd-taobao"
}
```

### 获取会话详情
```
GET /api/sessions/{session_id}
```

### 删除会话
```
DELETE /api/sessions/{session_id}
```

### 清理过期会话
```
POST /api/sessions/cleanup
```

## 消息接口

### 获取会话消息
```
GET /api/messages/session/{session_id}
```

**响应:**
```json
{
  "messages": [
    {
      "id": number,
      "session_id": number,
      "role": "user|assistant",
      "content": "string",
      "message_type": "string",
      "created_at": "string",
      "images": ["string"]
    }
  ]
}
```

## 生成接口

### 生成标题
```
POST /api/generate/title
```

**Content-Type:** `multipart/form-data`

**表单字段:**
- `session_id`: number
- `description`: string
- `images`: File[] (optional)

**响应:**
```json
{
  "title": "string",
  "message_id": number
}
```

### 生成评论
```
POST /api/generate/comment
```

**Content-Type:** `multipart/form-data`

**表单字段:**
- `session_id`: number
- `description`: string
- `images`: File[] (optional)

**响应:**
```json
{
  "comment": "string",
  "message_id": number
}
```

### 优化评论
```
POST /api/generate/optimize
```

**Content-Type:** `multipart/form-data`

**表单字段:**
- `session_id`: number
- `feedback`: string

**响应:**
```json
{
  "comment": "string",
  "message_id": number
}
```

## 提示词管理接口 (仅管理员)

### 获取提示词列表
```
GET /api/prompts
```

### 获取特定提示词
```
GET /api/prompts/{platform}/{prompt_type}
```

**参数:**
- `platform`: dianping|ctrip|jd-taobao
- `prompt_type`: title|comment

### 更新提示词
```
PUT /api/prompts/{platform}/{prompt_type}
```

**请求体:**
```json
{
  "content": "string"
}
```

### 获取提示词历史
```
GET /api/prompts/{platform}/{prompt_type}/history
```

**响应:**
```json
{
  "history": [
    {
      "id": number,
      "platform": "string",
      "prompt_type": "string",
      "content": "string",
      "version": number,
      "created_at": "string",
      "created_by": number,
      "created_by_username": "string"
    }
  ]
}
```

### 回滚提示词
```
POST /api/prompts/rollback/{prompt_id}
```

## 错误响应

所有接口在出错时返回统一格式：

```json
{
  "detail": "错误信息"
}
```

常见HTTP状态码：
- 200: 成功
- 400: 请求错误
- 401: 未认证
- 403: 权限不足
- 404: 资源不存在
- 500: 服务器错误
