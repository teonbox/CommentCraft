# CommentCraft

CommentCraft 是一款基于 AI 的智能评论生成工具，帮助用户针对不同平台快速生成高质量、个性化的评论内容。

## 项目简介

通过 AWS Bedrock Claude 4.5 Sonnet 大模型，结合文字描述和图片，自动生成符合平台特色的评论文本。支持多轮对话优化，直到生成满意的评论内容。

### 核心特性

- 🎯 **多平台支持**：大众点评（美食）、携程旅游（景点）、京东淘宝（商品）
- 🤖 **AI 智能生成**：基于 AWS Bedrock Claude 3.5 Sonnet 模型
- 🖼️ **多模态输入**：支持文字 + 图片（最多20张）
- 🔄 **多轮优化**：无限次反馈优化，直到满意
- 💾 **会话管理**：自动保存对话历史，永久存储
- 📱 **响应式设计**：完美支持移动端和桌面端

### 平台特色

| 平台 | 评论风格 | 字数范围 | 关注重点 |
|------|---------|---------|----------|
| 大众点评 | 轻松亲切 | 100-300字 | 美食口味、环境氛围、服务质量 |
| 携程旅游 | 详细攻略 | 150-400字 | 景点特色、交通信息、实用贴士 |
| 京东淘宝 | 客观评测 | 50-200字 | 产品质量、物流服务、性价比 |

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- AWS 账户（Bedrock 访问权限）
- AWS 凭证配置（IAM 角色或环境变量）

### 安装步骤

#### 1. 使用自动化脚本（推荐）

```bash
# 一键安装所有依赖
./setup.sh

# 配置 AWS 凭证
export AWS_DEFAULT_REGION=us-east-1
export AWS_ACCESS_KEY_ID=your_key_id
export AWS_SECRET_ACCESS_KEY=your_secret_key

# 启动应用
./start.sh
```

#### 2. 手动安装

```bash
# 后端依赖
cd backend
pip install -r requirements.txt

# 前端依赖
cd ../frontend
npm install

# 构建前端
npm run build

# 启动后端（会自动服务前端）
cd ../backend
python main.py
```

### 访问应用

打开浏览器访问: `http://localhost:8000`

## 使用流程

1. **创建会话** → 选择目标平台
2. **输入描述** → 添加文字说明 + 上传图片（可选）
3. **生成评论** → AI 自动生成平台化评论
4. **查看结果** → 检查生成的评论内容
5. **优化调整** → 提供反馈继续优化（可选）
6. **复制使用** → 一键复制到目标平台

## 项目结构

```
CommentCraft/
├── backend/              # FastAPI 后端
│   ├── main.py          # 应用入口
│   ├── api/             # API 路由
│   ├── services/        # 业务逻辑
│   ├── strategies/      # 平台策略
│   ├── models/          # 数据模型
│   └── utils/           # 工具模块
├── frontend/            # Vue.js 前端
│   ├── src/
│   │   ├── views/       # 页面组件
│   │   ├── router/      # 路由配置
│   │   ├── store/       # 状态管理
│   │   └── api/         # API 客户端
│   └── package.json
├── data/                # 数据存储目录（自动创建）
├── dist/                # 前端构建产物（npm build 后生成）
├── doc/                 # 项目文档（详细文档）
│   ├── 产品概述.md       # 产品功能和特性说明
│   ├── 使用指南.md       # 详细使用说明和技巧
│   ├── 平台评论模板.md   # 各平台评论写作模板
│   ├── 技术架构.md       # 系统架构和技术栈
│   ├── API文档.md       # 完整 API 接口文档
│   ├── 开发指南.md       # 开发环境搭建和规范
│   ├── 部署指南.md       # 生产环境部署说明
│   └── 策略模式实现.md   # 设计模式详解
├── README.md            # 本文件（项目概览）
├── Dockerfile           # Docker 镜像定义
├── docker-compose.yml   # Docker Compose 配置
└── setup.sh            # 自动化安装脚本
```

## 文档导航

### 产品文档
- **[产品概述](doc/产品概述.md)** - 了解产品功能、特性和应用场景
- **[使用指南](doc/使用指南.md)** - 详细的使用说明、技巧和最佳实践
- **[平台评论模板](doc/平台评论模板.md)** - 各平台评论写作模板和示例

### 技术文档
- **[技术架构](doc/技术架构.md)** - 系统架构设计和技术栈说明
- **[API文档](doc/API文档.md)** - 完整的 RESTful API 接口文档
- **[开发指南](doc/开发指南.md)** - 开发环境搭建、代码规范、调试技巧
- **[部署指南](doc/部署指南.md)** - 生产环境部署方案（服务器/Docker/AWS）
- **[策略模式实现](doc/策略模式实现.md)** - 设计模式详解和扩展指南

## API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/api/sessions/create` | 创建新会话 |
| GET | `/api/sessions/list` | 获取会话列表 |
| GET | `/api/sessions/{id}` | 获取会话详情 |
| DELETE | `/api/sessions/{id}` | 删除会话 |
| POST | `/api/sessions/{id}/generate-title` | 生成/重新生成标题 |
| POST | `/api/sessions/{id}/generate-comment` | 生成评论 |
| GET | `/api/guide` | 获取使用指南 |

**交互式文档**：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 技术栈

### 后端
- **FastAPI** - 现代化 Python Web 框架
- **AWS Bedrock** - Claude 3.5 Sonnet AI 模型
- **Uvicorn** - ASGI 服务器
- **Pydantic** - 数据验证

### 前端
- **Vue.js 3** - 渐进式前端框架
- **Element Plus** - 企业级 UI 组件库
- **Vuex** - 状态管理
- **Vite** - 前端构建工具

## 性能指标

- ⚡ 评论生成：< 10秒
- ⚡ 标题生成：< 5秒
- ⚡ API 响应：< 100ms
- 🔄 并发支持：10+ 会话

## 部署方式

- 🖥️ **传统服务器**：适合开发测试，参见 [部署指南](doc/部署指南.md)
- 🐳 **Docker**：标准化部署，使用 `docker-compose up -d`
- ☁️ **AWS ECS/Fargate**：生产环境，自动扩展
- ☸️ **Kubernetes**：企业级，高可用部署

详细部署说明请参考 [部署指南](doc/部署指南.md)。

## AWS 配置

### 凭证配置

**方式一：IAM 角色**（推荐 EC2/ECS）
```bash
# 在 AWS 控制台为实例附加 IAM 角色
# 角色需要包含 bedrock:InvokeModel 权限
```

**方式二：环境变量**
```bash
export AWS_ACCESS_KEY_ID=your_access_key_id
export AWS_SECRET_ACCESS_KEY=your_secret_access_key
export AWS_DEFAULT_REGION=us-east-1
```

**方式三：AWS CLI**
```bash
aws configure
```

### Bedrock 模型

- 模型 ID: `anthropic.claude-3-5-sonnet-20241022-v2:0`
- 默认区域: `us-east-1`
- 确保账户已开通 Bedrock 服务和 Claude 模型访问权限

## 开发指南

### 开发模式运行

```bash
# 终端 1 - 后端
cd backend
python main.py

# 终端 2 - 前端（支持热更新）
cd frontend
npm run dev
```

访问：
- 前端：`http://localhost:5173`
- 后端 API：`http://localhost:8000`
- API 文档：`http://localhost:8000/docs`

### 添加新平台

1. 在 `backend/strategies/comment_strategy.py` 中创建新策略类
2. 在工厂方法中注册新策略
3. 更新 API 路由的平台验证
4. 更新前端平台选择器
5. 更新使用指南内容

详细步骤参见 [策略模式实现](doc/策略模式实现.md)。

## 注意事项

- 图片上传仅支持首次消息，反馈优化仅支持文字
- 会话数据永久保存，需手动删除
- 当前版本无用户认证，所有用户共享数据
- 生产环境建议添加认证、限流等安全措施

## 常见问题

**Q: 生成速度慢？**
A: 取决于网络连接、AI 服务负载和图片数量，通常 5-10 秒。

**Q: 支持哪些图片格式？**
A: JPG、JPEG、PNG、GIF、WebP，单张最大 5MB。

**Q: 可以导出评论吗？**
A: 点击复制按钮即可复制评论内容。

**Q: 数据存储在哪里？**
A: 本地文件系统 `data/` 目录，基于会话 ID 组织。

更多问题请参考 [使用指南](doc/使用指南.md)。

## 贡献

欢迎贡献代码、报告问题或提出建议。请参考 [开发指南](doc/开发指南.md) 了解开发规范。

## 许可

本项目仅供学习和个人使用。

## 联系方式

- 查看详细文档：`doc/` 目录
- 在线 API 文档：`http://localhost:8000/docs`

---

**开始使用**：运行 `./setup.sh` 安装依赖，然后执行 `./start.sh` 启动应用！
