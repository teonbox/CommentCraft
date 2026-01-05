# CommentCraft - 智能评论生成器

CommentCraft 是一个基于 AI 的智能评论生成工具，帮助用户快速生成符合不同平台风格的高质量评论内容。

## 主要特性

- 🤖 **AI驱动**: 使用 AWS Bedrock Claude 4.5 Sonnet 模型生成高质量评论
- 📝 **多平台支持**: 大众点评、携程旅游、京东淘宝三大平台
- 🖼️ **多模态输入**: 支持文本描述 + 图片上传（最多20张）
- 💬 **多轮优化**: 通过多轮对话不断优化评论内容
- 👥 **用户管理**: 支持普通用户和管理员角色
- 🔐 **安全认证**: JWT token 认证，密码加密存储
- 📊 **提示词管理**: 管理员可管理平台提示词，支持版本历史和回滚
- 📱 **响应式设计**: 完美适配手机和电脑端

## 技术栈

**后端**:
- Python 3.8+
- FastAPI 
- SQLAlchemy + SQLite
- AWS Bedrock (Claude 4.5 Sonnet)
- JWT认证

**前端**:
- Vue.js 3
- Element Plus
- Vuex
- Vue Router
- Axios

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- AWS账号并配置Bedrock访问权限

### 安装和运行

#### 1. 后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置AWS凭证
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1

# 启动服务
python main.py
```

后端服务将在 `http://localhost:8000` 启动

#### 2. 前端

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 生产构建
npm run build
```

前端开发服务器: `http://localhost:5173`

### 默认用户

- 普通用户: `test` / `test`
- 管理员: `admin` / `admin`

## 项目结构

```
CommentCraft/
├── backend/          # 后端代码
│   ├── main.py      # 应用入口
│   ├── config.yaml  # 配置文件
│   ├── models.py    # 数据模型
│   ├── routers/     # API路由
│   └── tests/       # 单元测试
├── frontend/         # 前端代码
│   ├── src/
│   │   ├── api/     # API封装
│   │   ├── views/   # 页面组件
│   │   ├── router/  # 路由配置
│   │   └── store/   # 状态管理
│   └── package.json
├── data/            # 数据目录
│   ├── commentcraft.db    # SQLite数据库
│   └── sessions/          # 会话数据
└── doc/             # 文档
    ├── architecture.md    # 技术架构
    ├── api.md            # API文档
    ├── database.md       # 数据库设计
    ├── deployment.md     # 部署指南
    └── testcase/         # 测试用例
```

## 详细文档

- [产品需求文档](doc/product.md)
- [技术架构文档](doc/architecture.md)
- [API接口文档](doc/api.md)
- [数据库设计文档](doc/database.md)
- [部署文档](doc/deployment.md)
- [测试用例文档](doc/testcase/)

## 使用流程

1. **登录系统**: 使用用户名和密码登录
2. **创建会话**: 选择评论平台创建新会话
3. **输入内容**: 上传图片（可选）并输入文字描述
4. **生成评论**: 系统自动生成标题和评论
5. **优化调整**: 通过多轮对话优化评论内容
6. **复制使用**: 一键复制生成的评论

## 管理功能

### 用户管理（管理员）
- 创建、编辑、删除用户
- 修改用户角色
- 重置用户密码

### 提示词管理（管理员）
- 编辑各平台提示词模板
- 查看版本历史
- 回滚到历史版本

## 测试

```bash
cd backend

# 安装测试依赖
pip install -r requirements-test.txt

# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_auth.py -v
```

## 部署

详细部署文档请参考 [deployment.md](doc/deployment.md)

支持的部署方式：
- 本地开发环境
- AWS EC2
- AWS ECS/Fargate
- Docker容器化

## 许可证

[根据需求添加许可证信息]

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

[根据需求添加联系方式]
