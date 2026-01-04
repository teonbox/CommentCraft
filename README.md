# CommentCraft - 智能评论生成器

AI驱动的智能评论生成工具，帮助用户快速生成符合不同平台风格的高质量评论内容。

## 🌟 主要特性

- **多平台支持**：支持大众点评、携程旅游、京东淘宝三大平台的评论生成
- **AI智能生成**：基于AWS Bedrock Claude 4.5 Sonnet模型，生成高质量评论
- **多模态输入**：支持文字描述 + 图片上传（最多20张）
- **多轮优化**：支持无限轮对话优化，直到满意为止
- **会话管理**：每个用户可创建多个独立会话，自动保存对话历史
- **用户系统**：完整的用户认证和权限管理
- **管理功能**：管理员可管理用户和提示词模板
- **响应式设计**：完美支持移动端和桌面端访问

## 📋 技术栈

### 后端
- Python 3.8+
- FastAPI - 高性能Web框架
- SQLite - 轻量级数据库
- AWS Bedrock - AI模型服务
- Uvicorn - ASGI服务器

### 前端
- Vue 3 - 渐进式JavaScript框架
- Element Plus - UI组件库
- Vuex - 状态管理
- Vite - 前端构建工具

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- Node.js 16 或更高版本
- AWS账户（用于Bedrock服务）

### 1. 克隆项目

```bash
cd /projects/sandbox/CommentCraft
```

### 2. 后端设置

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（可选）
cp .env.example .env
# 编辑 .env 文件，设置必要的配置

# 配置AWS凭证
# 方式1: 使用环境变量
export AWS_REGION=us-east-1
export AWS_ACCESS_KEY_ID=your-key
export AWS_SECRET_ACCESS_KEY=your-secret

# 方式2: 使用AWS CLI配置
aws configure

# 启动后端服务
python run.py
```

后端服务将在 `http://localhost:8000` 启动

### 3. 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 开发模式启动
npm run dev

# 生产构建
npm run build
```

开发服务器将在 `http://localhost:5173` 启动

### 4. 生产部署

```bash
# 1. 构建前端
cd frontend
npm run build

# 2. 启动后端（会自动服务前端静态文件）
cd ../backend
python run.py
```

访问 `http://localhost:8000` 即可使用完整应用

## 👥 默认账户

系统预置了两个测试账户：

- **普通用户**: `test` / `test`
- **管理员**: `admin` / `admin`

**⚠️ 生产环境请务必修改默认密码！**

## 📖 使用指南

### 创建评论

1. 登录系统
2. 点击"新建会话"
3. 选择目标平台（大众点评/携程旅游/京东淘宝）
4. 输入描述文字，可选择上传图片
5. 点击"生成标题"自动生成会话标题
6. 点击"生成评论"获取AI生成的评论
7. 如需优化，输入反馈继续对话
8. 点击复制按钮使用生成的评论

### 平台评论技巧

**大众点评（美食评论）**
- 强调口味、环境、服务
- 语言生活化、接地气
- 提及菜品推荐、人均消费
- 建议字数：100-300字

**携程旅游（旅游体验）**
- 突出景点特色和体验
- 提供交通、时长等实用信息
- 包含注意事项和建议
- 建议字数：150-400字

**京东淘宝（商品评价）**
- 关注质量、物流、性价比
- 描述外观和使用感受
- 评价卖家服务
- 建议字数：50-200字

## 🔧 配置说明

### 后端配置文件 (backend/config.yaml)

```yaml
# 应用配置
app:
  host: "0.0.0.0"
  port: 8000

# 安全配置
security:
  secret_key: "your-secret-key"
  access_token_expire_minutes: 10080  # 7天

# 会话配置
session:
  auto_cleanup_interval_minutes: 10  # 自动清理间隔
  session_expiry_days: 7  # 会话过期天数

# AWS Bedrock配置
aws:
  bedrock:
    region: "us-east-1"
    model_id: "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
```

### 环境变量

```bash
# 安全密钥（必须修改）
SECRET_KEY=your-secret-key-change-this

# AWS配置（可选，默认使用AWS CLI配置）
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
```

## 📁 项目结构

```
CommentCraft/
├── backend/                # 后端代码
│   ├── app/
│   │   ├── api/           # API路由
│   │   ├── core/          # 核心模块（配置、安全、数据库）
│   │   ├── models/        # 数据模型
│   │   ├── services/      # 业务逻辑
│   │   ├── utils/         # 工具函数
│   │   └── main.py        # 应用入口
│   ├── config.yaml        # 配置文件
│   ├── requirements.txt   # Python依赖
│   └── run.py            # 启动脚本
├── frontend/              # 前端代码
│   ├── src/
│   │   ├── api/          # API接口
│   │   ├── components/   # Vue组件
│   │   ├── router/       # 路由配置
│   │   ├── store/        # Vuex状态管理
│   │   ├── views/        # 页面视图
│   │   └── main.js       # 应用入口
│   ├── package.json      # 前端依赖
│   └── vite.config.js    # Vite配置
├── data/                  # 数据目录（自动创建）
│   ├── commentcraft.db   # SQLite数据库
│   └── images/           # 上传的图片
├── logs/                  # 日志目录（自动创建）
├── doc/                   # 文档
│   └── product.md        # 产品需求文档
└── README.md             # 本文件
```

## 🔐 安全建议

1. **修改默认密码**：生产环境务必修改test和admin的默认密码
2. **配置SECRET_KEY**：使用强随机密钥
3. **AWS凭证管理**：使用IAM角色或安全存储凭证
4. **HTTPS部署**：生产环境使用HTTPS
5. **定期备份**：定期备份数据库文件

## 📦 AWS部署

### EC2部署

```bash
# 1. 连接到EC2实例
ssh -i your-key.pem ec2-user@your-instance

# 2. 安装依赖
sudo yum update -y
sudo yum install python3 python3-pip -y
curl -sL https://rpm.nodesource.com/setup_16.x | sudo bash -
sudo yum install nodejs -y

# 3. 克隆并部署项目
git clone <your-repo>
cd CommentCraft

# 4. 构建前端
cd frontend
npm install
npm run build

# 5. 启动后端
cd ../backend
pip3 install -r requirements.txt
python3 run.py

# 6. 使用systemd管理服务（推荐）
sudo vim /etc/systemd/system/commentcraft.service
# 添加服务配置后
sudo systemctl enable commentcraft
sudo systemctl start commentcraft
```

### ECS部署

参考 `doc/deployment.md` 中的详细说明。

## 🐛 常见问题

### Q: 启动失败，提示数据库错误
A: 确保data目录有写入权限，删除现有数据库文件重试

### Q: 图片上传失败
A: 检查图片格式和大小，确保不超过5MB

### Q: AI生成失败
A: 检查AWS凭证配置，确保有Bedrock服务权限

### Q: 前端无法连接后端
A: 检查CORS配置，确保前端URL在允许列表中

## 📝 开发指南

### 添加新平台

1. 在数据库中添加新平台的提示词
2. 更新前端平台选择器
3. 更新路由和API验证

### 自定义提示词

管理员登录后，进入"提示词管理"页面，可以编辑和管理各平台的提示词模板。

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

[MIT License](LICENSE)

## 📞 联系方式

如有问题或建议，请提交Issue。

---

Built with ❤️ using FastAPI and Vue.js
