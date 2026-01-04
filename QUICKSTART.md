# CommentCraft 快速开始指南

## 一、环境准备

### 必需软件
- Python 3.8+ 
- Node.js 16+
- AWS账户（配置Bedrock访问权限）

### 检查环境
```bash
python3 --version  # 应显示 3.8 或更高
node --version     # 应显示 v16 或更高
npm --version      # 应随 Node.js 一起安装
```

## 二、快速安装（3分钟）

### 步骤 1: 进入项目目录
```bash
cd /projects/sandbox/CommentCraft
```

### 步骤 2: 安装后端依赖
```bash
cd backend
pip3 install -r requirements.txt
```

### 步骤 3: 配置AWS凭证
```bash
# 方式1: 使用 AWS CLI（推荐）
aws configure
# 输入: Access Key ID, Secret Access Key, Region (us-east-1)

# 方式2: 使用环境变量
export AWS_REGION=us-east-1
export AWS_ACCESS_KEY_ID=your-key
export AWS_SECRET_ACCESS_KEY=your-secret
```

### 步骤 4: 安装前端依赖
```bash
cd ../frontend
npm install
```

## 三、开发模式启动（推荐用于测试）

### 终端 1 - 启动后端
```bash
cd backend
python3 run.py
```
看到类似输出表示成功：
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 终端 2 - 启动前端
```bash
cd frontend
npm run dev
```
看到类似输出表示成功：
```
VITE v5.0.4  ready in 500 ms
➜  Local:   http://localhost:5173/
```

### 访问应用
打开浏览器访问: http://localhost:5173

## 四、生产模式部署

### 步骤 1: 构建前端
```bash
cd frontend
npm install
npm run build
```
构建完成后，静态文件会生成在 `frontend/dist/` 目录

### 步骤 2: 启动后端（自动服务前端）
```bash
cd ../backend
python3 run.py
```

### 访问应用
打开浏览器访问: http://localhost:8000

## 五、登录测试

使用以下预置账户登录：

**普通用户**
- 用户名: `test`
- 密码: `test`

**管理员**
- 用户名: `admin`
- 密码: `admin`

⚠️ **重要**: 生产环境请立即修改默认密码！

## 六、功能测试

### 测试评论生成
1. 登录后点击"新建会话"
2. 选择平台（如：大众点评）
3. 输入描述：
   ```
   今天去了一家川菜馆，麻婆豆腐很好吃，
   环境干净，服务态度好，人均80元。
   ```
4. 可选：上传美食照片
5. 点击"生成标题"
6. 点击"生成评论"
7. 查看AI生成的评论
8. 可输入反馈进行优化

### 测试管理功能（管理员）
1. 使用admin账户登录
2. 点击顶部"管理"按钮
3. 选择"用户管理"或"提示词管理"
4. 测试增删改查功能

## 七、常见问题

### Q1: 后端启动失败
**错误**: `ModuleNotFoundError: No module named 'fastapi'`
**解决**: 确保已安装依赖 `pip3 install -r requirements.txt`

### Q2: AWS Bedrock调用失败
**错误**: `Unable to locate credentials`
**解决**: 
1. 运行 `aws configure` 配置凭证
2. 确保IAM用户有Bedrock权限
3. 确保region设置为 `us-east-1`

### Q3: 前端无法连接后端
**错误**: `Network Error`
**解决**: 
1. 确保后端已启动在8000端口
2. 检查CORS配置
3. 开发模式下前端会自动代理到后端

### Q4: 图片上传失败
**解决**: 
1. 检查图片大小 < 5MB
2. 检查格式（JPG/PNG/GIF/WebP）
3. 检查 `data/images/` 目录权限

### Q5: 数据库错误
**解决**: 
```bash
# 删除现有数据库，重新初始化
rm data/commentcraft.db
# 重启后端，会自动创建新库
```

## 八、目录结构说明

```
CommentCraft/
├── backend/          # 后端Python代码
│   ├── app/         # 应用代码
│   ├── config.yaml  # 配置文件
│   └── run.py       # 启动脚本
├── frontend/        # 前端Vue代码
│   ├── src/         # 源代码
│   ├── dist/        # 构建产物（生成）
│   └── package.json # 依赖配置
├── data/            # 数据目录（自动生成）
│   ├── commentcraft.db  # SQLite数据库
│   └── images/      # 上传的图片
├── logs/            # 日志目录（自动生成）
└── doc/             # 文档目录
```

## 九、下一步

- 📖 阅读 [README.md](README.md) 了解详细信息
- 📚 查看 [doc/](doc/) 目录的技术文档
- 🔧 修改 `backend/config.yaml` 自定义配置
- 🎨 探索前端代码自定义界面
- 🚀 参考 [doc/deployment.md](doc/deployment.md) 部署到生产环境

## 十、获取帮助

- 查看文档: `doc/` 目录
- 查看日志: `logs/app.log`
- API文档: 启动后端后访问 `http://localhost:8000/docs`

## 十一、快速命令参考

```bash
# 后端
cd backend
pip3 install -r requirements.txt  # 安装依赖
python3 run.py                    # 启动服务

# 前端开发
cd frontend
npm install                       # 安装依赖
npm run dev                       # 开发模式
npm run build                     # 生产构建

# 验证设置
./verify_setup.sh                 # 运行验证脚本

# 清理数据
rm data/commentcraft.db           # 删除数据库
rm -rf data/images/*              # 清空图片

# 查看日志
tail -f logs/app.log              # 实时日志
```

---

🎉 **恭喜！** 现在可以开始使用CommentCraft了！

如有问题，请查阅详细文档或提交Issue。
