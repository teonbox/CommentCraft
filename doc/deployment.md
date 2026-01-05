# CommentCraft 部署文档

## 1. 本地开发环境

### 1.1 前置要求
- Python 3.8+
- Node.js 16+
- AWS CLI配置（用于Bedrock访问）

### 1.2 后端启动

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置AWS凭证（方式1：环境变量）
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1

# 配置AWS凭证（方式2：IAM角色）
# 无需额外配置，使用EC2实例角色

# 启动服务
python main.py
```

服务将在 `http://localhost:8000` 启动

### 1.3 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 开发模式启动
npm run dev

# 访问: http://localhost:5173
```

### 1.4 前端构建

```bash
cd frontend

# 构建生产版本
npm run build

# 构建产物位于 frontend/dist/
```

## 2. AWS EC2 部署

### 2.1 准备工作

创建EC2实例:
- 实例类型: t3.medium 或更高
- 操作系统: Ubuntu 22.04 LTS
- 安全组: 开放80, 443, 8000端口
- IAM角色: 附加Bedrock访问权限

### 2.2 安装依赖

```bash
# 更新系统
sudo apt update
sudo apt upgrade -y

# 安装Python和Node.js
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y nodejs npm

# 安装Nginx
sudo apt install -y nginx
```

### 2.3 部署应用

```bash
# 克隆代码
git clone <repository_url>
cd CommentCraft

# 后端部署
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 前端构建
cd ../frontend
npm install
npm run build

# 复制前端构建产物到后端
# 确保后端main.py中的路径正确
```

### 2.4 配置Nginx

创建配置文件 `/etc/nginx/sites-available/commentcraft`:

```nginx
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    client_max_body_size 10M;
}
```

启用配置:
```bash
sudo ln -s /etc/nginx/sites-available/commentcraft /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 2.5 配置Systemd服务

创建服务文件 `/etc/systemd/system/commentcraft.service`:

```ini
[Unit]
Description=CommentCraft Application
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/CommentCraft/backend
Environment="PATH=/home/ubuntu/CommentCraft/backend/venv/bin"
ExecStart=/home/ubuntu/CommentCraft/backend/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
sudo systemctl daemon-reload
sudo systemctl enable commentcraft
sudo systemctl start commentcraft
sudo systemctl status commentcraft
```

## 3. AWS ECS部署

### 3.1 创建Dockerfile

后端Dockerfile (`backend/Dockerfile`):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "main.py"]
```

### 3.2 构建并推送镜像

```bash
# 登录ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account_id>.dkr.ecr.us-east-1.amazonaws.com

# 构建镜像
docker build -t commentcraft:latest backend/

# 标记镜像
docker tag commentcraft:latest <account_id>.dkr.ecr.us-east-1.amazonaws.com/commentcraft:latest

# 推送镜像
docker push <account_id>.dkr.ecr.us-east-1.amazonaws.com/commentcraft:latest
```

### 3.3 创建ECS任务定义

```json
{
  "family": "commentcraft",
  "taskRoleArn": "arn:aws:iam::<account>:role/ecsTaskRole",
  "executionRoleArn": "arn:aws:iam::<account>:role/ecsExecutionRole",
  "networkMode": "awsvpc",
  "containerDefinitions": [
    {
      "name": "commentcraft",
      "image": "<account_id>.dkr.ecr.us-east-1.amazonaws.com/commentcraft:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "essential": true,
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/commentcraft",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ],
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024"
}
```

### 3.4 创建ECS服务

使用AWS Console或CLI创建ECS服务，配置:
- 任务定义: commentcraft
- 服务类型: FARGATE
- 任务数量: 2
- 负载均衡器: Application Load Balancer
- 目标组: 端口8000

## 4. 环境变量配置

### 4.1 必需的环境变量

```bash
# AWS凭证（如果不使用IAM角色）
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
AWS_DEFAULT_REGION=us-east-1
```

### 4.2 可选的环境变量

通过修改 `backend/config.yaml` 配置:
- 服务器端口
- 数据库路径
- 会话过期天数
- 上传文件限制
- AWS模型ID

## 5. 监控和日志

### 5.1 日志位置
- 应用日志: `logs/app.log`
- 日志轮转: 10MB，保留5个备份

### 5.2 CloudWatch集成（ECS）
- 日志组: `/ecs/commentcraft`
- 指标: CPU、内存使用率
- 告警: 设置阈值告警

### 5.3 健康检查

```bash
# 检查服务状态
curl http://localhost:8000/docs

# 检查数据库
sqlite3 data/commentcraft.db ".tables"

# 检查日志
tail -f logs/app.log
```

## 6. 备份策略

### 6.1 数据库备份

```bash
# 手动备份
cp data/commentcraft.db data/commentcraft.db.backup

# 定时备份（crontab）
0 2 * * * cp /path/to/data/commentcraft.db /path/to/backups/commentcraft_$(date +\%Y\%m\%d).db
```

### 6.2 会话数据备份

```bash
# 压缩备份
tar -czf sessions_backup_$(date +%Y%m%d).tar.gz data/sessions/
```

## 7. 故障排查

### 7.1 服务无法启动
- 检查端口占用: `lsof -i :8000`
- 检查配置文件: `config.yaml`
- 查看错误日志: `logs/app.log`

### 7.2 AWS Bedrock调用失败
- 检查IAM权限
- 验证AWS凭证配置
- 检查模型ID是否正确
- 验证区域配置

### 7.3 数据库错误
- 检查数据库文件权限
- 验证数据库路径
- 检查磁盘空间

## 8. 性能优化

### 8.1 数据库优化
- 定期清理过期会话
- 添加必要的索引
- 考虑迁移到PostgreSQL（高并发场景）

### 8.2 应用优化
- 启用Nginx缓存
- 配置CDN加速静态资源
- 增加Gunicorn workers数量

### 8.3 AWS优化
- 使用CloudFront CDN
- 配置Auto Scaling
- 启用ECS Service Discovery

## 9. Frontend Build Notes

**Important**: The frontend requires Node.js and npm to build. In environments without Node.js:

1. Build the frontend on a machine with Node.js installed:
   ```bash
   cd frontend
   npm install
   npm run build
   ```

2. Copy the `frontend/dist` directory to the deployment server

3. The backend will serve the frontend static files from `frontend/dist`

Alternatively, host the frontend separately on a CDN or static hosting service.
