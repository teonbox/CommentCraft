# CommentCraft API 文档

## API 基础信息

- **Base URL**: `/api`
- **认证方式**: Bearer Token (JWT)
- **Content-Type**: `application/json`
- **字符编码**: UTF-8

## 认证

所有需要认证的接口，请在 HTTP Header 中添加：
```
Authorization: Bearer <your_token>
```

## 通用响应格式

### 成功响应
```json
{
  "data": "响应数据"
}
```

### 错误响应
```json
{
  "detail": "错误描述信息"
}
```

## HTTP 状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 400 | 客户端请求错误 |
| 401 | 未认证或认证失败 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

---

## 1. 认证 API

### 1.1 用户登录

**POST** `/api/auth/login`

登录并获取访问令牌。

**请求参数:**
```json
{
  "username": "string",
  "password": "string",
  "remember_me": false
}
```

**响应:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

**示例:**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test",
    "password": "test",
    "remember_me": false
  }'
```

---

### 1.2 用户登出

**POST** `/api/auth/logout`

**需要认证:** ✓

登出当前用户（客户端需要清除 Token）。

**响应:**
```json
{
  "message": "Logged out successfully"
}
```

---

## 2. 用户 API

### 2.1 获取当前用户信息

**GET** `/api/users/me`

**需要认证:** ✓

获取当前登录用户的详细信息。

**响应:**
```json
{
  "id": 1,
  "username": "test",
  "role": "user",
  "created_at": "2024-01-01T00:00:00"
}
```

---

### 2.2 修改密码

**POST** `/api/users/change-password`

**需要认证:** ✓

修改当前用户的密码。

**请求参数:**
```json
{
  "old_password": "string",
  "new_password": "string"
}
```

**响应:**
```json
{
  "message": "Password changed successfully"
}
```

---

### 2.3 列出所有用户

**GET** `/api/users/list`

**需要认证:** ✓ (管理员)

获取所有用户列表。

**响应:**
```json
[
  {
    "id": 1,
    "username": "test",
    "role": "user",
    "created_at": "2024-01-01T00:00:00"
  },
  {
    "id": 2,
    "username": "admin",
    "role": "admin",
    "created_at": "2024-01-01T00:00:00"
  }
]
```

---

### 2.4 搜索用户

**GET** `/api/users/search?query=<搜索关键词>`

**需要认证:** ✓ (管理员)

按用户名模糊搜索用户。

**查询参数:**
- `query`: 搜索关键词

**响应:** 同 2.3

---

### 2.5 创建用户

**POST** `/api/users/create`

**需要认证:** ✓ (管理员)

创建新用户。

**请求参数:**
```json
{
  "username": "string",
  "password": "string",
  "role": "user"  // "user" 或 "admin"
}
```

**响应:**
```json
{
  "id": 3,
  "username": "newuser",
  "role": "user",
  "created_at": "2024-01-01T10:00:00"
}
```

---

### 2.6 更新用户

**PUT** `/api/users/{user_id}`

**需要认证:** ✓ (管理员)

更新用户信息（密码或角色）。

**路径参数:**
- `user_id`: 用户 ID

**请求参数:**
```json
{
  "password": "string",  // 可选
  "role": "admin"        // 可选
}
```

**响应:**
```json
{
  "id": 3,
  "username": "newuser",
  "role": "admin",
  "created_at": "2024-01-01T10:00:00"
}
```

---

### 2.7 删除用户

**DELETE** `/api/users/{user_id}`

**需要认证:** ✓ (管理员)

删除用户及其所有 Session。

**路径参数:**
- `user_id`: 用户 ID

**响应:**
```json
{
  "message": "User deleted successfully"
}
```

---

## 3. Session API

### 3.1 创建 Session

**POST** `/api/sessions/create`

**需要认证:** ✓

创建新的评论生成会话。

**请求参数:**
```json
{
  "platform": "dianping_food"  // 平台代码
}
```

**平台代码:**
- `dianping_food`: 大众点评 - 美食
- `dianping_hotel`: 大众点评 - 酒店民宿
- `ctrip`: 携程旅游
- `jd_taobao`: 京东/淘宝

**响应:**
```json
{
  "id": 1,
  "title": "新评论 - 大众点评/美食 - 2024-01-01 10:00",
  "platform": "dianping_food",
  "created_at": "2024-01-01T10:00:00",
  "updated_at": "2024-01-01T10:00:00"
}
```

---

### 3.2 列出用户的 Sessions

**GET** `/api/sessions/list`

**需要认证:** ✓

获取当前用户的所有 Session。

**响应:**
```json
[
  {
    "id": 1,
    "title": "美味烤鸭体验",
    "platform": "dianping_food",
    "created_at": "2024-01-01T10:00:00",
    "updated_at": "2024-01-01T10:05:00"
  }
]
```

---

### 3.3 获取 Session 详情

**GET** `/api/sessions/{session_id}`

**需要认证:** ✓

获取 Session 的完整信息，包括消息历史。

**路径参数:**
- `session_id`: Session ID

**响应:**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "美味烤鸭体验",
  "platform": "dianping_food",
  "created_at": "2024-01-01T10:00:00",
  "updated_at": "2024-01-01T10:05:00",
  "messages": [
    {
      "role": "user",
      "content": "今天去了一家餐厅...",
      "timestamp": "2024-01-01T10:01:00"
    },
    {
      "role": "assistant",
      "content": "生成的评论内容...",
      "timestamp": "2024-01-01T10:01:30"
    }
  ],
  "images": [
    "1/20240101_100100_123456.jpg"
  ]
}
```

---

### 3.4 删除 Session

**DELETE** `/api/sessions/{session_id}`

**需要认证:** ✓

删除 Session 及其所有数据（包括图片）。

**路径参数:**
- `session_id`: Session ID

**响应:**
```json
{
  "message": "Session deleted successfully"
}
```

---

### 3.5 上传图片

**POST** `/api/sessions/upload-images/{session_id}`

**需要认证:** ✓

**Content-Type**: `multipart/form-data`

上传图片到指定 Session。

**路径参数:**
- `session_id`: Session ID

**表单参数:**
- `files`: 图片文件数组（最多 20 个）

**限制:**
- 单文件大小: < 5MB
- 文件类型: JPG, PNG, GIF, WebP
- 数量限制: 每个 Session 最多 20 张

**响应:**
```json
{
  "uploaded": [
    "1/20240101_100100_123456.jpg",
    "1/20240101_100105_234567.jpg"
  ],
  "failed": [
    {
      "filename": "large.jpg",
      "error": "File too large"
    }
  ]
}
```

**示例:**
```bash
curl -X POST http://localhost:8000/api/sessions/upload-images/1 \
  -H "Authorization: Bearer <token>" \
  -F "files=@image1.jpg" \
  -F "files=@image2.png"
```

---

### 3.6 生成标题

**POST** `/api/sessions/generate-title`

**需要认证:** ✓

为 Session 生成标题。

**请求参数:**
```json
{
  "session_id": 1
}
```

**响应:**
```json
{
  "title": "美味烤鸭，环境优雅"
}
```

---

### 3.7 生成评论

**POST** `/api/sessions/generate-comment`

**需要认证:** ✓

生成或优化评论。

**请求参数:**
```json
{
  "session_id": 1,
  "description": "今天去了一家餐厅，烤鸭很美味",
  "comment_type": "positive"  // "positive" 或 "negative"
}
```

**响应:**
```json
{
  "comment": "今天和朋友来到这家餐厅品尝了招牌烤鸭..."
}
```

---

### 3.8 清理过期 Session

**POST** `/api/sessions/cleanup`

**需要认证:** ✓

手动触发清理当前用户的过期 Session（7 天未更新）。

**响应:**
```json
{
  "message": "Cleaned up 3 expired sessions"
}
```

---

### 3.9 获取图片

**GET** `/api/images/{session_id}/{filename}`

**需要认证:** ✗

获取上传的图片文件。

**路径参数:**
- `session_id`: Session ID
- `filename`: 图片文件名

**响应:** 图片文件（Content-Type: image/*)

---

## 4. 提示词 API

### 4.1 列出所有提示词

**GET** `/api/prompts/list`

**需要认证:** ✓ (管理员)

获取所有提示词模板。

**响应:**
```json
[
  {
    "id": 1,
    "platform": "dianping_food",
    "prompt_type": "title",
    "content": "提示词内容...",
    "created_at": "2024-01-01T00:00:00",
    "created_by": "system"
  }
]
```

---

### 4.2 获取特定提示词

**GET** `/api/prompts/{platform}/{prompt_type}`

**需要认证:** ✓ (管理员)

获取指定平台和类型的提示词。

**路径参数:**
- `platform`: 平台代码
- `prompt_type`: 提示词类型 (`title` 或 `comment`)

**响应:**
```json
{
  "id": 1,
  "platform": "dianping_food",
  "prompt_type": "title",
  "content": "提示词内容...",
  "created_at": "2024-01-01T00:00:00",
  "created_by": "system"
}
```

---

### 4.3 更新提示词

**PUT** `/api/prompts/{platform}/{prompt_type}`

**需要认证:** ✓ (管理员)

更新提示词内容并创建新版本。

**路径参数:**
- `platform`: 平台代码
- `prompt_type`: 提示词类型

**请求参数:**
```json
{
  "content": "新的提示词内容..."
}
```

**响应:**
```json
{
  "message": "Prompt template updated successfully"
}
```

---

### 4.4 获取提示词版本历史

**GET** `/api/prompts/{platform}/{prompt_type}/versions`

**需要认证:** ✓ (管理员)

获取提示词的所有历史版本。

**路径参数:**
- `platform`: 平台代码
- `prompt_type`: 提示词类型

**响应:**
```json
[
  {
    "id": 1,
    "prompt_id": 1,
    "content": "版本1的内容...",
    "created_at": "2024-01-01T00:00:00",
    "created_by": "system"
  },
  {
    "id": 2,
    "prompt_id": 1,
    "content": "版本2的内容...",
    "created_at": "2024-01-02T00:00:00",
    "created_by": "admin"
  }
]
```

---

### 4.5 回滚到历史版本

**POST** `/api/prompts/rollback/{version_id}`

**需要认证:** ✓ (管理员)

将提示词回滚到指定的历史版本。

**路径参数:**
- `version_id`: 版本 ID

**响应:**
```json
{
  "message": "Prompt template rolled back successfully"
}
```

---

## 5. 错误码说明

### 5.1 认证错误

| 错误信息 | 说明 | 状态码 |
|---------|------|--------|
| Could not validate credentials | Token 无效或已过期 | 401 |
| User not found | 用户不存在 | 401 |
| Incorrect username or password | 用户名或密码错误 | 401 |
| Not enough permissions | 权限不足 | 403 |

### 5.2 业务错误

| 错误信息 | 说明 | 状态码 |
|---------|------|--------|
| Session not found | Session 不存在 | 404 |
| User already exists | 用户名已存在 | 400 |
| Incorrect old password | 旧密码错误 | 400 |
| Cannot upload more than N images | 图片数量超限 | 400 |
| File too large | 文件太大 | 400 |

---

## 6. 使用示例

### 6.1 完整工作流程

#### 步骤 1: 登录
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "test", "password": "test", "remember_me": false}'
```

响应:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### 步骤 2: 创建 Session
```bash
curl -X POST http://localhost:8000/api/sessions/create \
  -H "Authorization: Bearer eyJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{"platform": "dianping_food"}'
```

响应:
```json
{
  "id": 1,
  "title": "新评论 - 大众点评/美食 - 2024-01-01 10:00",
  ...
}
```

#### 步骤 3: 上传图片
```bash
curl -X POST http://localhost:8000/api/sessions/upload-images/1 \
  -H "Authorization: Bearer eyJhbGc..." \
  -F "files=@food1.jpg" \
  -F "files=@food2.jpg"
```

#### 步骤 4: 生成评论
```bash
curl -X POST http://localhost:8000/api/sessions/generate-comment \
  -H "Authorization: Bearer eyJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": 1,
    "description": "今天去了一家餐厅，烤鸭很好吃",
    "comment_type": "positive"
  }'
```

#### 步骤 5: 多轮优化
```bash
curl -X POST http://localhost:8000/api/sessions/generate-comment \
  -H "Authorization: Bearer eyJhbGc..." \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": 1,
    "description": "能否更突出环境氛围",
    "comment_type": "positive"
  }'
```

---

## 7. 最佳实践

### 7.1 Token 管理
- 使用 localStorage 或 sessionStorage 存储 Token
- 在每个请求的 Authorization header 中携带 Token
- Token 过期后自动跳转到登录页面

### 7.2 错误处理
- 统一处理 HTTP 错误响应
- 区分不同类型的错误（401、403、404、500）
- 向用户展示友好的错误提示

### 7.3 图片上传
- 前端预先验证文件大小和类型
- 支持批量上传
- 显示上传进度
- 处理部分失败的情况

### 7.4 Session 管理
- 定期清理过期 Session
- 在用户操作前检查 Session 是否存在
- 保存操作前后端都要验证权限

---

## 8. 开发调试

### 8.1 启用调试模式

修改 `main.py`，设置 `reload=True`:
```python
uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
```

### 8.2 查看 API 文档

访问自动生成的 API 文档：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 8.3 日志查看

查看应用日志：
```bash
tail -f logs/app.log
```

---

## 附录

### A. 平台代码映射

| 代码 | 平台名称 |
|------|---------|
| dianping_food | 大众点评 - 美食 |
| dianping_hotel | 大众点评 - 酒店民宿 |
| ctrip | 携程旅游 |
| jd_taobao | 京东/淘宝 |

### B. 用户角色

| 角色 | 权限 |
|------|------|
| user | 管理自己的 Sessions |
| admin | 管理用户、提示词 |
