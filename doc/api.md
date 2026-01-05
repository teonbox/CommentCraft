# CommentCraft API 接口文档

## 基础信息
- Base URL: `http://localhost:8000/api`
- 认证方式: Bearer Token (JWT)
- Content-Type: `application/json`

## 1. 认证接口

### 1.1 用户登录
**POST** `/auth/login`

请求体:
```json
{
  "username": "string",
  "password": "string",
  "remember_me": false
}
```

响应:
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "string",
    "is_admin": false,
    "created_at": "2024-01-01T00:00:00"
  }
}
```

## 2. 用户管理接口

### 2.1 获取当前用户信息
**GET** `/users/me`

Headers: `Authorization: Bearer <token>`

响应:
```json
{
  "id": 1,
  "username": "string",
  "is_admin": false,
  "created_at": "2024-01-01T00:00:00"
}
```

### 2.2 修改当前用户密码
**POST** `/users/me/change-password`

请求体:
```json
{
  "old_password": "string",
  "new_password": "string"
}
```

### 2.3 获取所有用户（管理员）
**GET** `/users/`

### 2.4 创建用户（管理员）
**POST** `/users/`

请求体:
```json
{
  "username": "string",
  "password": "string",
  "is_admin": false
}
```

### 2.5 更新用户（管理员）
**PUT** `/users/{user_id}`

请求体:
```json
{
  "password": "string",
  "is_admin": false
}
```

### 2.6 删除用户（管理员）
**DELETE** `/users/{user_id}`

## 3. 会话管理接口

### 3.1 创建会话
**POST** `/sessions/`

请求体:
```json
{
  "platform": "dianping"
}
```

平台选项: `dianping`, `ctrip`, `jd_taobao`

### 3.2 获取会话列表
**GET** `/sessions/`

响应:
```json
[
  {
    "id": 1,
    "title": "string",
    "platform": "dianping",
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

### 3.3 获取会话详情
**GET** `/sessions/{session_id}`

响应:
```json
{
  "id": 1,
  "title": "string",
  "platform": "dianping",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00",
  "messages": [
    {
      "role": "user",
      "content": "string",
      "timestamp": "2024-01-01T00:00:00"
    }
  ],
  "images": ["filename1.jpg"]
}
```

### 3.4 删除会话
**DELETE** `/sessions/{session_id}`

### 3.5 上传图片
**POST** `/sessions/{session_id}/images`

Content-Type: `multipart/form-data`

表单字段: `file`

### 3.6 清理过期会话
**POST** `/sessions/cleanup`

## 4. 评论生成接口

### 4.1 生成标题
**POST** `/comments/generate-title`

请求体:
```json
{
  "session_id": 1,
  "force_regenerate": false
}
```

响应:
```json
{
  "content": "Generated title",
  "timestamp": "2024-01-01T00:00:00"
}
```

### 4.2 生成评论
**POST** `/comments/generate`

请求体:
```json
{
  "session_id": 1,
  "description": "string",
  "retry": false
}
```

响应:
```json
{
  "content": "Generated comment",
  "timestamp": "2024-01-01T00:00:00"
}
```

## 5. 提示词管理接口（管理员）

### 5.1 获取所有提示词
**GET** `/prompts/`

### 5.2 获取提示词详情
**GET** `/prompts/{prompt_id}`

### 5.3 更新提示词
**PUT** `/prompts/{prompt_id}`

请求体:
```json
{
  "content": "string"
}
```

### 5.4 获取提示词版本历史
**GET** `/prompts/{prompt_id}/versions`

### 5.5 回滚提示词
**POST** `/prompts/{prompt_id}/rollback/{version_id}`

## 错误响应

所有错误响应格式:
```json
{
  "detail": "Error message"
}
```

HTTP状态码:
- 200: 成功
- 201: 创建成功
- 400: 请求错误
- 401: 未授权
- 403: 权限不足
- 404: 资源不存在
- 422: 验证错误
- 500: 服务器错误
