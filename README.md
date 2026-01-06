# CommentCraft - 智能评论生成器

> AI驱动的智能评论生成工具，帮助用户快速生成符合不同平台风格的高质量评论内容

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.3+-brightgreen.svg)](https://vuejs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 项目简介

CommentCraft 是一个基于 AWS Bedrock Claude 3.5 Sonnet 的智能评论生成系统。用户可以上传图片、提供文字描述，系统会根据目标平台的特点自动生成高质量的评论文本。支持多轮对话优化，让生成的内容更符合您的需求。

### ✨ 主要特性

- 🎯 **多平台支持**: 大众点评、携程旅游、京东淘宝
- 🖼️ **多模态输入**: 支持文本+图片组合输入
- 💬 **多轮对话**: 持续优化，生成更满意的评论
- 👥 **用户管理**: 普通用户和管理员角色分离
- 🔐 **安全认证**: JWT身份验证，密码加密存储
- 📝 **提示词管理**: 管理员可自定义和版本管理提示词
- 📱 **响应式设计**: 完美支持移动端和桌面端
- 🔄 **自动清理**: 定期清理过期会话
- 📊 **会话历史**: 保存所有对话历史，支持回顾

## 🎬 快速开始

### 前置要求

- Python 3.9+
- Node.js 16+
- AWS账号（Bedrock访问权限）

### 安装步骤

1. **克隆项目**

```bash
git clone <repository-url>
cd CommentCraft
```

2. **后端设置**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **配置AWS凭证**

```bash
# 方式1: 使用AWS CLI
aws configure

# 方式2: 环境变量
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1
```

4. **启动后端**

```bash
python main.py
# 后端运行在 http://localhost:8000
```

5. **前端设置** (新终端)

```bash
cd frontend
npm install
npm run build  # 生产环境
# 或
npm run dev   # 开发环境
```

6. **访问应用**

- 生产模式: http://localhost:8000
- 开发模式: http://localhost:3000

### 默认账号

- 普通用户: `test` / `test`
- 管理员: `admin` / `admin`

⚠️ **生产环境请务必修改默认密码！**

## 📚 文档

详细文档位于 `doc/` 目录：

- [产品需求文档](doc/product.md) - 完整的功能需求和业务逻辑
- [技术架构文档](doc/architecture.md) - 系统架构和技术实现
- [API接口文档](doc/api.md) - RESTful API规范
- [部署文档](doc/deployment.md) - 本地和云端部署指南
- [测试用例](doc/testcase/) - 完整的测试用例文档

## 🏗️ 项目结构

```
CommentCraft/
├── backend/              # 后端代码
│   ├── app/
│   │   ├── api/         # API路由
│   │   ├── core/        # 核心配置
│   │   ├── models/      # 数据模型
│   │   ├── services/    # 业务逻辑
│   │   └── utils/       # 工具函数
│   ├── tests/           # 单元测试
│   ├── config.yaml      # 配置文件
│   └── main.py          # 应用入口
├── frontend/            # 前端代码
│   ├── src/
│   │   ├── api/        # API接口
│   │   ├── components/ # 组件
│   │   ├── views/      # 页面
│   │   ├── store/      # Vuex状态
│   │   └── router/     # 路由配置
│   └── package.json
├── data/               # 数据存储
├── doc/                # 文档
│   ├── testcase/       # 测试用例
│   ├── product.md
│   ├── architecture.md
│   ├── api.md
│   └── deployment.md
└── README.md
```

## 🔧 技术栈

### 后端
- **框架**: FastAPI
- **数据库**: SQLite
- **AI服务**: AWS Bedrock (Claude 3.5 Sonnet)
- **认证**: JWT + Bcrypt
- **定时任务**: APScheduler

### 前端
- **框架**: Vue 3
- **UI库**: Element Plus
- **状态管理**: Vuex
- **路由**: Vue Router (Hash模式)
- **构建工具**: Vite

## 🧪 运行测试

```bash
cd backend
pytest tests/ -v
```

## 📖 使用指南

### 创建评论

1. 登录系统
2. 点击"创建新评论"
3. 选择目标平台（大众点评/携程旅游/京东淘宝）
4. 上传相关图片（可选，最多20张）
5. 输入文字描述
6. 点击"生成评论"
7. 查看AI生成的评论，如需优化可继续对话

### 管理功能（管理员）

- **用户管理**: 创建、编辑、删除用户
- **提示词管理**: 自定义各平台的生成规则
- **版本控制**: 查看提示词历史并支持回滚

## 🚀 部署

### Docker部署（推荐）

```bash
docker build -t commentcraft .
docker run -d -p 8000:8000 commentcraft
```

### AWS EC2部署

详见 [部署文档](doc/deployment.md)

### 使用Nginx反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## ⚙️ 配置说明

编辑 `backend/config.yaml`:

```yaml
app:
  port: 8000
  
security:
  secret_key: "your-secret-key"  # 生产环境必须修改
  
session:
  max_age_days: 7
  max_images_per_session: 20
  
aws:
  region: "us-east-1"
  model_id: "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- AWS Bedrock 提供强大的AI能力
- FastAPI 和 Vue.js 社区
- Element Plus UI组件库

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 GitHub Issue
- 发送邮件至: [your-email]

---

**⭐ 如果这个项目对您有帮助，请给个Star！**
