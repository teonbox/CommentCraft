# CommentCraft - 智能评论生成器

基于 AI 的智能评论生成工具，帮助用户快速生成符合不同平台风格的高质量评论内容。

## 🌟 主要特性

- **多平台支持**：支持大众点评（美食/酒店民宿）、携程旅游、京东/淘宝等平台
- **智能生成**：基于 AWS Bedrock Claude 4.5 Sonnet 的多模态 AI
- **多轮优化**：支持持续对话优化评论内容
- **图片上传**：支持上传最多 20 张图片辅助生成
- **用户管理**：支持用户认证和角色权限管理
- **Session 管理**：独立的会话管理，支持历史记录
- **提示词管理**：管理员可在线编辑和版本管理提示词
- **响应式设计**：完美适配手机和桌面端

## 🚀 快速开始

### 环境要求

- Python 3.9+
- Node.js 16+
- AWS 账户（用于 Bedrock 服务）

### 后端安装与运行

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置 AWS 凭证（使用 IAM 角色或环境变量）
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-west-2

# 启动服务
python main.py
```

后端服务将在 `http://localhost:8000` 启动

### 前端安装与运行

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build
```

前端开发服务器将在 `http://localhost:5173` 启动

### 生产部署

1. 构建前端：
```bash
cd frontend
npm run build
```

2. 启动后端服务（会自动服务前端静态文件）：
```bash
cd backend
python main.py
```

3. 访问 `http://localhost:8000` 使用应用

## 📚 文档

- [产品需求文档](doc/product.md) - 详细的产品功能和需求说明
- [技术架构文档](doc/architecture.md) - 系统架构和技术选型
- [API 文档](doc/api.md) - RESTful API 接口说明
- [部署文档](doc/deployment.md) - 部署指南和配置说明
- [开发指南](doc/development.md) - 开发环境配置和开发流程
- [测试文档](doc/testcase/) - 测试用例和测试指南

## 👥 默认用户

系统初始化时会自动创建以下用户：

- **普通用户**：`test` / `test`
- **管理员**：`admin` / `admin`

⚠️ 生产环境请立即修改默认密码！

## 🔧 配置说明

主要配置文件：`backend/config.yaml`

- `server`: 服务器配置（端口、前端路径）
- `database`: 数据库配置
- `session`: Session 管理配置（过期时间、清理间隔）
- `auth`: 认证配置（JWT 密钥、过期时间）
- `upload`: 上传限制配置
- `aws`: AWS Bedrock 配置
- `logging`: 日志配置

## 🧪 测试

```bash
cd backend

# 安装测试依赖
pip install -r requirements-test.txt

# 运行测试
pytest tests/ -v
```

## 📝 使用流程

1. **登录系统**：使用用户名和密码登录
2. **创建 Session**：选择目标平台创建新的评论生成会话
3. **上传图片**：可选上传相关图片（首次输入时）
4. **输入描述**：提供详细的文字描述
5. **生成评论**：AI 自动生成评论内容
6. **多轮优化**：通过反馈进行多轮优化
7. **复制使用**：一键复制生成的评论

## 🛡️ 安全特性

- 密码哈希存储（bcrypt）
- JWT Token 认证
- 角色权限控制
- Session 隔离
- 输入验证和清理

## 📊 系统架构

```
CommentCraft/
├── backend/              # Python FastAPI 后端
│   ├── app/
│   │   ├── api/         # API 路由
│   │   ├── models/      # 数据模型和数据库
│   │   ├── services/    # 业务逻辑
│   │   └── utils/       # 工具函数
│   ├── tests/           # 单元测试
│   └── main.py          # 应用入口
├── frontend/            # Vue.js 前端
│   ├── src/
│   │   ├── api/        # API 调用
│   │   ├── components/ # 组件
│   │   ├── views/      # 页面视图
│   │   ├── router/     # 路由
│   │   └── store/      # Vuex 状态管理
│   └── dist/           # 构建输出
├── doc/                # 文档
└── data/               # 数据存储（Session 和图片）
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

本项目仅供学习和研究使用。
