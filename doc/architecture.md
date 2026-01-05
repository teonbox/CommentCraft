# CommentCraft 技术架构文档

## 1. 系统架构概述

CommentCraft 采用前后端分离架构，前端使用 Vue.js，后端使用 Python FastAPI，数据库使用 SQLite。

### 1.1 架构图

```
┌─────────────┐
│   浏览器    │
└──────┬──────┘
       │ HTTP/HTTPS
       ↓
┌─────────────────────────┐
│   FastAPI 后端服务      │
│  ┌───────────────────┐  │
│  │  静态文件服务     │  │
│  │  (Vue.js 前端)    │  │
│  └───────────────────┘  │
│  ┌───────────────────┐  │
│  │   RESTful API     │  │
│  └───────────────────┘  │
│  ┌───────────────────┐  │
│  │  业务逻辑层       │  │
│  └───────────────────┘  │
│  ┌───────────────────┐  │
│  │  数据访问层       │  │
│  └───────────────────┘  │
└────────┬────────────────┘
         │
    ┌────┴────┬────────────┐
    ↓         ↓            ↓
┌────────┐ ┌──────┐  ┌──────────┐
│SQLite  │ │文件系│  │AWS       │
│数据库  │ │统    │  │Bedrock   │
└────────┘ └──────┘  └──────────┘
```

## 2. 技术栈

### 2.1 后端技术

- **框架**: FastAPI 0.104+
- **Python 版本**: 3.9+
- **数据库**: SQLite
- **认证**: JWT (python-jose)
- **密码哈希**: bcrypt (passlib)
- **AI 服务**: AWS Bedrock (boto3)
- **任务调度**: APScheduler
- **日志**: Python logging with rotation

### 2.2 前端技术

- **框架**: Vue 3.3+
- **UI 库**: Element Plus 2.4+
- **状态管理**: Vuex 4.1+
- **路由**: Vue Router 4.2+ (Hash 模式)
- **HTTP 客户端**: Axios
- **构建工具**: Vite 5.0+

## 3. 数据库设计

### 3.1 表结构

#### users 表
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### login_logs 表
```sql
CREATE TABLE login_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    ip_address TEXT,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
)
```

#### prompt_templates 表
```sql
CREATE TABLE prompt_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,
    prompt_type TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT NOT NULL,
    UNIQUE(platform, prompt_type)
)
```

#### prompt_template_versions 表
```sql
CREATE TABLE prompt_template_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prompt_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by TEXT NOT NULL,
    FOREIGN KEY (prompt_id) REFERENCES prompt_templates (id) ON DELETE CASCADE
)
```

### 3.2 文件系统结构

```
data/
├── sessions/              # Session 数据
│   ├── 1/                # Session ID 目录
│   │   └── session.json  # Session 元数据和消息
│   ├── 2/
│   │   └── session.json
│   └── ...
└── images/               # 图片存储
    ├── 1/                # Session ID 目录
    │   ├── image1.jpg
    │   └── image2.png
    └── ...
```

#### session.json 结构
```json
{
  "id": 1,
  "user_id": 1,
  "title": "新评论 - 大众点评/美食 - 2024-01-01 10:00",
  "platform": "dianping_food",
  "created_at": "2024-01-01T10:00:00",
  "updated_at": "2024-01-01T10:05:00",
  "messages": [
    {
      "role": "user",
      "content": "今天去了这家餐厅...",
      "timestamp": "2024-01-01T10:01:00"
    },
    {
      "role": "assistant",
      "content": "生成的评论内容...",
      "timestamp": "2024-01-01T10:01:30"
    }
  ],
  "images": [
    "1/20240101_100100_123456.jpg",
    "1/20240101_100105_234567.jpg"
  ]
}
```

## 4. API 设计

### 4.1 认证 API

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/auth/login | 用户登录 | 否 |
| POST | /api/auth/logout | 用户登出 | 是 |

### 4.2 用户 API

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/users/me | 获取当前用户信息 | 是 |
| POST | /api/users/change-password | 修改密码 | 是 |
| GET | /api/users/list | 列出所有用户 | Admin |
| GET | /api/users/search | 搜索用户 | Admin |
| POST | /api/users/create | 创建用户 | Admin |
| PUT | /api/users/{id} | 更新用户 | Admin |
| DELETE | /api/users/{id} | 删除用户 | Admin |

### 4.3 Session API

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | /api/sessions/create | 创建 Session | 是 |
| GET | /api/sessions/list | 列出用户的 Sessions | 是 |
| GET | /api/sessions/{id} | 获取 Session 详情 | 是 |
| DELETE | /api/sessions/{id} | 删除 Session | 是 |
| POST | /api/sessions/upload-images/{id} | 上传图片 | 是 |
| POST | /api/sessions/generate-title | 生成标题 | 是 |
| POST | /api/sessions/generate-comment | 生成评论 | 是 |
| POST | /api/sessions/cleanup | 清理过期 Session | 是 |

### 4.4 提示词 API

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | /api/prompts/list | 列出所有提示词 | Admin |
| GET | /api/prompts/{platform}/{type} | 获取提示词 | Admin |
| PUT | /api/prompts/{platform}/{type} | 更新提示词 | Admin |
| GET | /api/prompts/{platform}/{type}/versions | 获取版本历史 | Admin |
| POST | /api/prompts/rollback/{version_id} | 回滚版本 | Admin |

## 5. 认证与授权

### 5.1 JWT Token

- 使用 JWT Token 进行身份认证
- Token 包含用户名和角色信息
- "记住我"功能：7 天有效期
- 不记住：24 小时有效期

### 5.2 权限控制

- **普通用户**: 可以管理自己的 Sessions
- **管理员**: 可以管理用户和提示词，但不能查看其他用户的 Sessions

## 6. AI 集成

### 6.1 AWS Bedrock 配置

- 模型：Claude 4.5 Sonnet (Cross Region Inference)
- 认证：IAM 角色或环境变量
- 区域：us-west-2

### 6.2 多模态输入

- 文本：用户描述和反馈
- 图片：Base64 编码后发送到 API
- 对话历史：维护上下文进行多轮对话

## 7. 定时任务

### 7.1 Session 清理

- 频率：每 10 分钟执行一次
- 清理规则：超过 7 天未更新的 Session
- 清理内容：Session 数据文件和关联图片

## 8. 错误处理

### 8.1 HTTP 状态码

- 200: 成功
- 400: 客户端错误（参数错误等）
- 401: 未认证
- 403: 权限不足
- 404: 资源不存在
- 500: 服务器错误

### 8.2 错误响应格式

```json
{
  "detail": "错误描述"
}
```

## 9. 日志系统

### 9.1 日志级别

- INFO: 正常操作日志
- WARNING: 警告信息
- ERROR: 错误信息

### 9.2 日志内容

- API 调用记录
- 用户操作记录
- 错误和异常记录
- Session 创建和删除记录

### 9.3 日志轮转

- 单文件大小：10MB
- 保留文件数：5 个

## 10. 性能优化

### 10.1 前端优化

- 路由懒加载
- 图片上传前端验证
- 响应式设计适配移动端

### 10.2 后端优化

- 异步 API 处理
- 文件系统缓存
- 数据库索引优化

## 11. 安全措施

### 11.1 密码安全

- bcrypt 哈希算法
- 不存储明文密码

### 11.2 API 安全

- JWT Token 认证
- 角色权限验证
- 输入验证和清理

### 11.3 文件上传安全

- 文件大小限制：5MB
- 文件类型验证
- 文件数量限制：20 张/Session

## 12. 扩展性

### 12.1 添加新平台

1. 在 `database.py` 的 `_create_default_prompts` 中添加平台提示词
2. 在前端添加平台选项
3. 更新平台名称映射

### 12.2 切换 AI 模型

1. 修改 `config.yaml` 中的 `aws.bedrock_model_id`
2. 根据需要调整 `ai_service.py` 中的 API 调用

### 12.3 数据库迁移

当前使用 SQLite，如需迁移到 PostgreSQL 或 MySQL：
1. 修改数据库连接配置
2. 调整 SQL 语句兼容性
3. 迁移现有数据
