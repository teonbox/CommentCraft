# CommentCraft 技术架构文档

## 1. 系统架构概述

CommentCraft 采用前后端分离的架构设计，使用 Python FastAPI 作为后端框架，Vue.js 作为前端框架。

### 1.1 技术栈

**后端**
- **框架**: FastAPI 0.104.1
- **Web服务器**: Uvicorn 0.24.0
- **数据库**: SQLite
- **AI服务**: AWS Bedrock (Claude 3.5 Sonnet)
- **身份认证**: JWT (python-jose)
- **密码加密**: bcrypt (passlib)
- **定时任务**: APScheduler
- **文件处理**: aiofiles, Pillow

**前端**
- **框架**: Vue 3.3.8
- **UI库**: Element Plus 2.4.3
- **状态管理**: Vuex 4.1.0
- **路由**: Vue Router 4.2.5 (Hash模式)
- **HTTP客户端**: Axios 1.6.2
- **构建工具**: Vite 5.0.4

### 1.2 架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        用户浏览器                              │
│                   (Vue.js + Element Plus)                    │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP/HTTPS
                   ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI 后端服务器                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           API Routes (RESTful)                       │   │
│  │  /api/auth  /api/users  /api/sessions               │   │
│  │  /api/platforms  /api/generate  /api/templates      │   │
│  └───────┬──────────────────────────────────────────────┘   │
│          │                                                    │
│  ┌───────▼──────────────────────────────────────────────┐   │
│  │              Services Layer                          │   │
│  │  - Database Service (SQLite)                         │   │
│  │  - Session Service (File-based)                      │   │
│  │  - Bedrock Service (AWS AI)                          │   │
│  └───────┬──────────────────────────────────────────────┘   │
│          │                                                    │
│  ┌───────▼──────────────────────────────────────────────┐   │
│  │              Data Storage                            │   │
│  │  - SQLite Database (users, templates, logs)          │   │
│  │  - File System (sessions, images)                    │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
         ┌──────────────────────┐
         │   AWS Bedrock API    │
         │  Claude 3.5 Sonnet   │
         └──────────────────────┘
```

## 2. 后端架构

### 2.1 目录结构

```
backend/
├── app/
│   ├── api/              # API路由
│   │   ├── auth.py       # 认证相关
│   │   ├── users.py      # 用户管理
│   │   ├── platforms.py  # 平台管理
│   │   ├── sessions.py   # 会话管理
│   │   ├── generate.py   # AI生成
│   │   ├── templates.py  # 模板管理
│   │   ├── dependencies.py  # 依赖注入
│   │   └── __init__.py
│   ├── core/             # 核心模块
│   │   ├── config.py     # 配置管理
│   │   ├── security.py   # 安全相关
│   │   └── logging_config.py  # 日志配置
│   ├── models/           # 数据模型
│   │   └── __init__.py   # Pydantic模型
│   ├── services/         # 业务逻辑
│   │   ├── database.py   # 数据库服务
│   │   ├── session_service.py  # 会话服务
│   │   ├── bedrock_service.py  # AI服务
│   │   └── __init__.py
│   ├── utils/            # 工具函数
│   │   ├── scheduler.py  # 定时任务
│   │   └── __init__.py
│   └── __init__.py
├── tests/                # 单元测试
│   ├── conftest.py       # 测试配置
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_sessions.py
│   ├── test_database.py
│   └── test_session_service.py
├── main.py               # 应用入口
├── config.yaml           # 配置文件
└── requirements.txt      # 依赖列表
```

### 2.2 核心组件

#### 2.2.1 配置管理 (config.py)

- 单例模式加载YAML配置
- 提供类型安全的配置访问
- 支持环境变量覆盖

#### 2.2.2 数据库服务 (database.py)

- SQLite数据库连接管理
- 用户CRUD操作
- 提示词模板版本管理
- 登录日志记录
- 自动初始化默认数据

#### 2.2.3 会话服务 (session_service.py)

- 基于文件系统的会话存储
- JSON格式存储会话数据
- 图片文件管理
- 自动清理过期会话
- 用户隔离

#### 2.2.4 Bedrock服务 (bedrock_service.py)

- AWS Bedrock API集成
- Claude 3.5 Sonnet模型调用
- 多模态输入支持（文本+图片）
- Base64图片编码
- 错误处理和重试

#### 2.2.5 身份认证 (security.py)

- JWT token生成和验证
- Bcrypt密码哈希
- 角色权限控制
- Token过期管理

#### 2.2.6 定时任务 (scheduler.py)

- APScheduler后台调度
- 定期清理过期会话
- 可配置执行间隔

### 2.3 数据模型

#### 2.3.1 用户模型 (User)

```python
{
  "username": str,
  "password_hash": str,
  "role": "admin" | "user",
  "created_at": datetime
}
```

#### 2.3.2 会话模型 (Session)

```python
{
  "id": int,
  "user_id": str,
  "platform": str,
  "title": str,
  "title_generated": bool,
  "messages": [Message],
  "created_at": datetime,
  "updated_at": datetime
}
```

#### 2.3.3 消息模型 (Message)

```python
{
  "role": "user" | "assistant",
  "content": str,
  "timestamp": datetime,
  "images": [str] | null
}
```

#### 2.3.4 提示词模板模型 (PromptTemplate)

```python
{
  "id": int,
  "platform": str,
  "type": "title" | "comment",
  "content": str,
  "created_by": str,
  "created_at": datetime
}
```

### 2.4 安全机制

- **密码加密**: 使用bcrypt算法，加盐哈希存储
- **JWT认证**: 使用HS256算法，支持token过期
- **权限控制**: 基于角色的访问控制（RBAC）
- **会话隔离**: 用户只能访问自己的会话
- **输入验证**: Pydantic模型自动验证
- **SQL注入防护**: 使用参数化查询

## 3. 前端架构

### 3.1 目录结构

```
frontend/
├── src/
│   ├── api/              # API接口
│   │   └── index.js      # 所有API定义
│   ├── components/       # 可复用组件
│   ├── views/            # 页面组件
│   │   ├── Login.vue     # 登录页
│   │   ├── Home.vue      # 主页
│   │   ├── Session.vue   # 会话页
│   │   ├── Guide.vue     # 使用指南
│   │   └── admin/        # 管理页面
│   │       ├── UserManagement.vue
│   │       └── TemplateManagement.vue
│   ├── store/            # Vuex状态管理
│   │   ├── index.js
│   │   └── modules/
│   │       ├── auth.js
│   │       ├── sessions.js
│   │       └── platforms.js
│   ├── router/           # 路由配置
│   │   └── index.js
│   ├── utils/            # 工具函数
│   │   └── request.js    # Axios封装
│   ├── App.vue           # 根组件
│   └── main.js           # 入口文件
├── index.html            # HTML模板
├── vite.config.js        # Vite配置
└── package.json          # 依赖配置
```

### 3.2 状态管理

#### 3.2.1 Auth模块

- 存储用户token和信息
- 管理登录状态
- 提供角色判断

#### 3.2.2 Sessions模块

- 管理会话列表
- 当前会话状态
- 会话CRUD操作

#### 3.2.3 Platforms模块

- 平台列表缓存
- 平台信息查询

### 3.3 路由守卫

- 认证检查：未登录重定向到登录页
- 权限检查：非管理员无法访问管理页面
- 已登录跳转：登录用户访问登录页自动跳转首页

### 3.4 响应式设计

- 移动端优先设计
- 使用Element Plus响应式组件
- CSS媒体查询适配不同屏幕
- 触摸友好的按钮和交互

## 4. 数据流

### 4.1 用户登录流程

```
1. 用户输入凭证 → 2. 前端发送POST /api/auth/login
3. 后端验证密码 → 4. 生成JWT token
5. 返回token和用户信息 → 6. 前端存储到localStorage和Vuex
7. 后续请求携带token → 8. 后端验证token
```

### 4.2 评论生成流程

```
1. 用户上传图片 → 2. POST /api/sessions/{id}/upload
3. 获取图片路径 → 4. 用户输入文本
5. 判断标题是否生成 → 6a. 未生成：POST /api/generate/title
7. 生成标题 → 6b. 已生成：跳过
8. POST /api/generate/comment → 9. 调用AWS Bedrock
10. 获取生成结果 → 11. 保存到会话
12. 返回给前端 → 13. 更新UI显示
```

### 4.3 会话清理流程

```
1. 定时器触发（每10分钟）
2. 遍历所有会话
3. 检查updated_at时间
4. 删除超过7天的会话（含文件）
5. 记录清理日志
```

## 5. 部署架构

### 5.1 开发环境

```bash
# 后端
cd backend
pip install -r requirements.txt
python main.py

# 前端
cd frontend
npm install
npm run dev
```

### 5.2 生产环境

```bash
# 前端构建
cd frontend
npm install
npm run build
# 输出到 frontend/dist/

# 后端启动（自动serve前端）
cd backend
pip install -r requirements.txt
python main.py
# 访问 http://localhost:8000
```

### 5.3 AWS部署建议

**EC2部署**
- 实例类型：t3.medium或更高
- 操作系统：Ubuntu 20.04 LTS
- 安全组：开放80/443端口
- IAM角色：授予Bedrock访问权限
- 反向代理：Nginx
- 进程管理：systemd或supervisor

**ECS部署**
- 使用Fargate无服务器容器
- Docker镜像包含前后端
- 任务角色授予Bedrock权限
- Application Load Balancer
- Auto Scaling配置

## 6. 性能优化

### 6.1 后端优化

- **异步I/O**: FastAPI异步处理请求
- **连接池**: SQLite连接复用
- **文件缓存**: 静态文件缓存headers
- **日志轮转**: 防止日志文件过大
- **索引优化**: 数据库查询索引

### 6.2 前端优化

- **代码分割**: 路由懒加载
- **资源压缩**: Vite自动压缩
- **图片优化**: 限制上传大小
- **缓存策略**: localStorage缓存用户状态
- **防抖节流**: 搜索输入防抖

## 7. 监控和日志

### 7.1 日志系统

- **日志级别**: INFO, WARNING, ERROR
- **日志格式**: 时间戳 - 模块 - 级别 - 消息
- **日志轮转**: 10MB文件大小，保留5个备份
- **日志内容**:
  - API请求/响应
  - 用户登录/操作
  - AI调用记录
  - 错误堆栈
  - 定时任务执行

### 7.2 监控指标

建议监控：
- API响应时间
- AWS Bedrock调用成功率
- 会话创建/删除数量
- 用户活跃度
- 错误率
- 磁盘使用率

## 8. 扩展性

### 8.1 添加新平台

1. 在 `config.yaml` 添加平台配置
2. 在数据库创建默认提示词模板
3. 前端自动识别新平台（无需修改代码）

### 8.2 切换AI模型

1. 修改 `config.yaml` 中的 `model_id`
2. 调整 `bedrock_service.py` 的请求格式
3. 测试验证

### 8.3 增加存储后端

- 实现统一的存储接口
- 支持S3、MinIO等对象存储
- 无需修改业务逻辑

## 9. 安全建议

### 9.1 生产环境配置

- 修改 `config.yaml` 中的 `secret_key`
- 使用HTTPS协议
- 配置CORS白名单
- 限制API请求频率
- 启用防火墙
- 定期更新依赖

### 9.2 AWS安全

- 使用IAM角色而非访问密钥
- 最小权限原则
- 启用CloudTrail日志
- VPC网络隔离
- 加密静态数据

## 10. 故障排除

### 10.1 常见问题

**数据库锁定**
- 问题：SQLite database is locked
- 解决：增加超时时间，使用WAL模式

**Bedrock调用失败**
- 问题：认证失败或超时
- 解决：检查IAM角色/凭证，验证网络连接

**前端无法加载**
- 问题：404错误
- 解决：确保前端已构建到dist目录

**会话丢失**
- 问题：session.json损坏
- 解决：实现JSON验证和恢复机制

### 10.2 调试方法

- 查看日志文件：`logs/app.log`
- 启用DEBUG日志级别
- 使用浏览器开发者工具
- 检查网络请求
- 验证数据库内容
