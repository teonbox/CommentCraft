# CommentCraft 技术架构文档

## 1. 系统架构

### 1.1 整体架构
CommentCraft 采用前后端分离的架构设计：
- **前端**：Vue.js 3 + Element Plus + Vuex
- **后端**：Python FastAPI + SQLite
- **AI服务**：AWS Bedrock Claude 4.5 Sonnet (Cross Region Inference)

### 1.2 技术栈

#### 后端技术栈
- FastAPI 0.115.0：现代化Python Web框架
- SQLAlchemy 2.0：ORM数据库操作
- Boto3：AWS SDK for Python
- Passlib：密码哈希
- Python-JOSE：JWT令牌处理
- SQLite：轻量级数据库

#### 前端技术栈
- Vue.js 3.4：渐进式JavaScript框架
- Element Plus 2.5：Vue 3 UI组件库
- Vuex 4.1：状态管理
- Vue Router 4.2：路由管理
- Axios 1.6：HTTP客户端
- Vite 5.0：构建工具

## 2. 目录结构

```
CommentCraft/
├── backend/                 # 后端代码
│   ├── main.py             # FastAPI应用入口
│   ├── config.py           # 配置管理
│   ├── config.yaml         # 配置文件
│   ├── models.py           # 数据库模型
│   ├── schemas.py          # Pydantic数据模型
│   ├── auth.py             # 认证授权
│   ├── bedrock_service.py  # AWS Bedrock集成
│   ├── session_service.py  # 会话管理服务
│   ├── database.py         # 数据库初始化
│   ├── cleanup_task.py     # 后台清理任务
│   ├── routers/            # API路由
│   │   ├── auth.py         # 认证接口
│   │   ├── users.py        # 用户管理
│   │   ├── sessions.py     # 会话管理
│   │   ├── comments.py     # 评论生成
│   │   └── prompts.py      # 提示词管理
│   ├── tests/              # 单元测试
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── api/           # API接口封装
│   │   ├── components/    # Vue组件
│   │   ├── views/         # 页面视图
│   │   ├── router/        # 路由配置
│   │   ├── store/         # Vuex状态管理
│   │   └── main.js        # 应用入口
│   ├── package.json       # Node.js依赖
│   └── vite.config.js     # Vite配置
├── data/                   # 数据目录
│   ├── commentcraft.db    # SQLite数据库
│   └── sessions/          # 会话数据
└── doc/                    # 文档
    ├── product.md          # 产品需求文档
    ├── architecture.md     # 技术架构文档
    ├── api.md              # API接口文档
    ├── database.md         # 数据库设计文档
    ├── deployment.md       # 部署文档
    └── testcase/           # 测试用例文档
```

## 3. 核心模块设计

### 3.1 用户认证模块
- JWT令牌认证
- 密码bcrypt哈希存储
- 基于角色的访问控制（RBAC）
- 登录日志记录

### 3.2 会话管理模块
- 文件系统+数据库混合存储
- 会话数据JSON格式存储
- 自动过期清理机制
- 用户会话隔离

### 3.3 AI集成模块
- AWS Bedrock Runtime API调用
- 多模态输入（文本+图片）
- 图片Base64编码
- Cross Region Inference支持

### 3.4 提示词管理模块
- 数据库存储提示词模板
- 版本历史记录
- 版本回滚功能
- 占位符替换机制

## 4. 数据流

### 4.1 用户登录流程
1. 用户输入凭证
2. 后端验证用户名密码
3. 生成JWT令牌（有效期可配置）
4. 记录登录日志
5. 返回令牌和用户信息

### 4.2 评论生成流程
1. 用户创建会话选择平台
2. 上传图片（可选）
3. 输入文字描述
4. 后端获取平台提示词模板
5. 调用AWS Bedrock API
6. 返回生成的评论
7. 保存对话历史

### 4.3 多轮优化流程
1. 用户查看生成的评论
2. 提供反馈描述
3. 系统基于历史对话生成新评论
4. 保存完整对话历史
5. 支持无限轮迭代

## 5. 安全设计

### 5.1 身份认证
- JWT令牌过期机制
- Bearer Token HTTP头
- 密码复杂度要求（最少6位）

### 5.2 权限控制
- 普通用户：管理自己的会话
- 管理员：用户管理、提示词管理
- 会话所有权验证

### 5.3 数据安全
- 密码bcrypt哈希
- SQL注入防护（ORM）
- XSS防护（前端框架）
- 文件上传验证

## 6. 性能优化

### 6.1 数据库优化
- 索引优化（username, session.user_id）
- 查询优化（分页、过滤）

### 6.2 文件存储优化
- 按会话ID分目录存储
- 图片文件名时间戳唯一化

### 6.3 缓存策略
- 前端Vuex状态缓存
- Token本地存储

## 7. 可扩展性

### 7.1 新增平台
1. 添加平台枚举值
2. 在数据库中创建提示词模板
3. 前端添加平台选项

### 7.2 新增AI模型
1. 修改bedrock_service.py
2. 更新model_id配置
3. 适配不同模型API格式

### 7.3 部署扩展
- 支持Docker容器化
- 支持AWS EC2/ECS部署
- 支持Nginx反向代理
