# 部署指南

本文档介绍如何在不同环境中部署CommentCraft应用。

## 目录

1. [本地开发环境](#本地开发环境)
2. [AWS EC2部署](#aws-ec2部署)
3. [AWS ECS部署](#aws-ecs部署)
4. [使用Systemd管理服务](#使用systemd管理服务)
5. [Nginx反向代理](#nginx反向代理)

## 本地开发环境

### 前提条件

- Python 3.8+
- Node.js 16+
- AWS CLI配置完成

### 步骤

```bash
# 1. 安装后端依赖
cd backend
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
# 编辑.env文件

# 3. 启动后端（开发模式）
python run.py

# 4. 新开终端，安装前端依赖
cd frontend
npm install

# 5. 启动前端开发服务器
npm run dev
```

访问 http://localhost:5173

## AWS EC2部署

### 1. 准备EC2实例

```bash
# 连接到实例
ssh -i your-key.pem ec2-user@your-ec2-ip

# 更新系统
sudo yum update -y

# 安装Python 3
sudo yum install python3 python3-pip -y

# 安装Node.js
curl -sL https://rpm.nodesource.com/setup_16.x | sudo bash -
sudo yum install nodejs -y

# 安装Git
sudo yum install git -y
```

### 2. 部署应用

```bash
# 克隆代码
git clone <your-repository-url>
cd CommentCraft

# 配置AWS凭证（使用IAM角色或配置文件）
aws configure

# 安装后端依赖
cd backend
pip3 install --user -r requirements.txt

# 配置应用
cp .env.example .env
vim .env  # 编辑配置

# 构建前端
cd ../frontend
npm install
npm run build

# 测试运行
cd ../backend
python3 run.py
```

### 3. 配置安全组

在AWS控制台配置EC2安全组，开放以下端口：
- 8000 (应用端口)
- 22 (SSH)
- 80/443 (如使用Nginx)

## AWS ECS部署

### 1. 创建Dockerfile

创建 `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# 安装Node.js
RUN apt-get update && \
    apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_16.x | bash - && \
    apt-get install -y nodejs && \
    rm -rf /var/lib/apt/lists/*

# 复制代码
COPY . .

# 构建前端
WORKDIR /app/frontend
RUN npm install && npm run build

# 安装后端依赖
WORKDIR /app/backend
RUN pip install --no-cache-dir -r requirements.txt

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["python", "run.py"]
```

### 2. 构建和推送镜像

```bash
# 登录ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <your-ecr-repo>

# 构建镜像
docker build -t commentcraft .

# 标记镜像
docker tag commentcraft:latest <your-ecr-repo>:latest

# 推送镜像
docker push <your-ecr-repo>:latest
```

### 3. 创建ECS任务定义

创建 `task-definition.json`:

```json
{
  "family": "commentcraft",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "commentcraft",
      "image": "<your-ecr-repo>:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "AWS_REGION",
          "value": "us-east-1"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/commentcraft",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### 4. 创建ECS服务

```bash
# 注册任务定义
aws ecs register-task-definition \
  --cli-input-json file://task-definition.json

# 创建服务
aws ecs create-service \
  --cluster your-cluster \
  --service-name commentcraft \
  --task-definition commentcraft \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

## 使用Systemd管理服务

### 1. 创建服务文件

创建 `/etc/systemd/system/commentcraft.service`:

```ini
[Unit]
Description=CommentCraft Application
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/home/ec2-user/CommentCraft/backend
Environment="PATH=/home/ec2-user/.local/bin:/usr/bin"
ExecStart=/usr/bin/python3 /home/ec2-user/CommentCraft/backend/run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### 2. 启用和启动服务

```bash
# 重新加载systemd
sudo systemctl daemon-reload

# 启用服务（开机自启）
sudo systemctl enable commentcraft

# 启动服务
sudo systemctl start commentcraft

# 查看状态
sudo systemctl status commentcraft

# 查看日志
sudo journalctl -u commentcraft -f
```

### 3. 管理服务

```bash
# 停止服务
sudo systemctl stop commentcraft

# 重启服务
sudo systemctl restart commentcraft

# 查看日志
sudo journalctl -u commentcraft --since today
```

## Nginx反向代理

### 1. 安装Nginx

```bash
sudo yum install nginx -y
```

### 2. 配置Nginx

创建 `/etc/nginx/conf.d/commentcraft.conf`:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # 重定向到HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL证书配置
    ssl_certificate /etc/ssl/certs/your-cert.pem;
    ssl_certificate_key /etc/ssl/private/your-key.pem;
    
    # SSL配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # 代理到后端
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket支持（如需要）
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    # 文件上传大小限制
    client_max_body_size 20M;
    
    # 访问日志
    access_log /var/log/nginx/commentcraft_access.log;
    error_log /var/log/nginx/commentcraft_error.log;
}
```

### 3. 启动Nginx

```bash
# 测试配置
sudo nginx -t

# 启动Nginx
sudo systemctl start nginx

# 开机自启
sudo systemctl enable nginx
```

## 环境变量配置

### 生产环境必须配置

```bash
# 应用密钥（必须修改）
SECRET_KEY=<strong-random-key>

# AWS配置
AWS_REGION=us-east-1

# 应用配置
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=false
```

### 生成密钥

```python
import secrets
print(secrets.token_urlsafe(32))
```

## 数据持久化

### 数据目录

确保以下目录有正确的权限：

```bash
mkdir -p data/images
mkdir -p logs
chmod 755 data
chmod 755 logs
```

### 数据备份

```bash
# 备份脚本
#!/bin/bash
BACKUP_DIR="/backup/commentcraft"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份数据库
cp data/commentcraft.db $BACKUP_DIR/commentcraft_${DATE}.db

# 备份图片
tar -czf $BACKUP_DIR/images_${DATE}.tar.gz data/images/

# 保留最近30天的备份
find $BACKUP_DIR -name "*.db" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

设置定时任务：

```bash
# 编辑crontab
crontab -e

# 每天凌晨2点备份
0 2 * * * /path/to/backup.sh
```

## 监控和日志

### 应用日志

日志位置: `logs/app.log`

查看实时日志：

```bash
tail -f logs/app.log
```

### 系统监控

```bash
# CPU和内存使用
top

# 磁盘使用
df -h

# 网络连接
netstat -tulpn | grep 8000
```

## 故障排查

### 应用无法启动

```bash
# 检查日志
tail -n 100 logs/app.log

# 检查端口占用
sudo lsof -i :8000

# 检查进程
ps aux | grep python
```

### 数据库错误

```bash
# 检查数据库文件
ls -la data/commentcraft.db

# 检查权限
chmod 644 data/commentcraft.db
```

### AWS Bedrock连接失败

```bash
# 检查AWS凭证
aws sts get-caller-identity

# 检查Bedrock权限
aws bedrock list-foundation-models --region us-east-1
```

## 安全建议

1. **防火墙配置**: 只开放必要的端口
2. **密钥管理**: 使用强随机密钥
3. **HTTPS**: 生产环境必须使用HTTPS
4. **定期更新**: 及时更新系统和依赖包
5. **备份策略**: 定期备份数据
6. **监控告警**: 配置监控和告警系统

## 性能优化

1. **使用Gunicorn**: 生产环境使用Gunicorn替代Uvicorn
2. **启用缓存**: 配置静态文件缓存
3. **数据库优化**: 定期清理过期数据
4. **CDN**: 静态资源使用CDN
5. **负载均衡**: 高并发场景使用负载均衡

## 更新部署

```bash
# 1. 拉取最新代码
cd CommentCraft
git pull

# 2. 更新后端依赖
cd backend
pip3 install --user -r requirements.txt

# 3. 重新构建前端
cd ../frontend
npm install
npm run build

# 4. 重启服务
sudo systemctl restart commentcraft
```
