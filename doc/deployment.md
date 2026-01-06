# CommentCraft 部署文档

## 1. 系统要求

### 1.1 硬件要求

**最低配置**
- CPU: 2核
- 内存: 4GB
- 磁盘: 20GB

**推荐配置**
- CPU: 4核
- 内存: 8GB
- 磁盘: 50GB SSD

### 1.2 软件要求

- **操作系统**: Linux (Ubuntu 20.04+), macOS, Windows 10+
- **Python**: 3.9+
- **Node.js**: 16+
- **npm**: 8+

### 1.3 AWS要求

- AWS账号
- IAM角色或访问密钥
- Bedrock服务访问权限
- Claude 3.5 Sonnet模型权限

## 2. 本地开发部署

### 2.1 克隆项目

```bash
cd /path/to/your/workspace
# 假设项目已在 CommentCraft 目录
```

### 2.2 后端设置

```bash
cd CommentCraft/backend

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置AWS凭证（选择一种方式）
# 方式1: 使用AWS CLI配置
aws configure

# 方式2: 设置环境变量
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1

# 方式3: 使用IAM角色（EC2实例）
# 无需额外配置

# 修改配置文件（可选）
# 编辑 config.yaml 根据需要调整配置

# 创建必要目录
mkdir -p ../data logs

# 启动后端服务
python main.py
```

后端将在 http://localhost:8000 启动

### 2.3 前端设置

```bash
# 新开一个终端
cd CommentCraft/frontend

# 安装依赖
npm install

# 开发模式启动
npm run dev
```

前端开发服务器将在 http://localhost:3000 启动

### 2.4 访问应用

开发模式：
- 前端: http://localhost:3000
- 后端API: http://localhost:8000/api
- API文档: http://localhost:8000/docs

## 3. 生产环境部署

### 3.1 构建前端

```bash
cd CommentCraft/frontend

# 安装依赖（如果还没安装）
npm install

# 构建生产版本
npm run build

# 构建产物在 dist/ 目录
```

### 3.2 配置后端

编辑 `backend/config.yaml`:

```yaml
app:
  host: "0.0.0.0"
  port: 8000

security:
  secret_key: "YOUR-STRONG-SECRET-KEY-CHANGE-THIS"  # 务必修改！
  
session:
  max_age_days: 7
  cleanup_interval_minutes: 10

logging:
  level: "INFO"
```

### 3.3 启动服务

```bash
cd CommentCraft/backend

# 激活虚拟环境
source venv/bin/activate

# 启动服务
python main.py

# 或使用uvicorn直接启动
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

服务将在 http://0.0.0.0:8000 启动，自动serve前端静态文件

### 3.4 使用systemd管理服务（Linux）

创建服务文件 `/etc/systemd/system/commentcraft.service`:

```ini
[Unit]
Description=CommentCraft Service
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

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable commentcraft
sudo systemctl start commentcraft
sudo systemctl status commentcraft
```

查看日志：

```bash
sudo journalctl -u commentcraft -f
```

### 3.5 使用Nginx反向代理（推荐）

安装Nginx:

```bash
sudo apt update
sudo apt install nginx
```

创建配置文件 `/etc/nginx/sites-available/commentcraft`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api {
        proxy_pass http://127.0.0.1:8000/api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/commentcraft /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 3.6 配置HTTPS（Let's Encrypt）

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 4. AWS EC2部署

### 4.1 创建EC2实例

1. 选择Ubuntu 20.04 LTS AMI
2. 实例类型: t3.medium或更高
3. 配置安全组:
   - SSH (22): 限制来源IP
   - HTTP (80): 0.0.0.0/0
   - HTTPS (443): 0.0.0.0/0
4. 附加IAM角色（包含Bedrock权限）

IAM角色策略示例:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:*:*:inference-profile/us.anthropic.claude-3-5-sonnet-20241022-v2:0"
    }
  ]
}
```

### 4.2 连接并配置实例

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和依赖
sudo apt install python3-pip python3-venv -y

# 安装Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# 克隆或上传项目
# 假设使用scp上传项目到 /home/ubuntu/CommentCraft
```

### 4.3 部署应用

按照第3节的步骤部署应用。

### 4.4 配置防火墙

```bash
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

## 5. AWS ECS部署

### 5.1 创建Dockerfile

在项目根目录创建 `Dockerfile`:

```dockerfile
# Build frontend
FROM node:18 AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Python backend
FROM python:3.11-slim
WORKDIR /app

# Install dependencies
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code
COPY backend/ ./

# Copy frontend build
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Expose port
EXPOSE 8000

# Start application
CMD ["python", "main.py"]
```

### 5.2 构建和推送镜像

```bash
# 登录ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin your-account-id.dkr.ecr.us-east-1.amazonaws.com

# 创建ECR仓库
aws ecr create-repository --repository-name commentcraft

# 构建镜像
docker build -t commentcraft .

# 标记镜像
docker tag commentcraft:latest your-account-id.dkr.ecr.us-east-1.amazonaws.com/commentcraft:latest

# 推送镜像
docker push your-account-id.dkr.ecr.us-east-1.amazonaws.com/commentcraft:latest
```

### 5.3 创建ECS任务定义

```json
{
  "family": "commentcraft-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "taskRoleArn": "arn:aws:iam::your-account-id:role/ecsTaskRole",
  "executionRoleArn": "arn:aws:iam::your-account-id:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "commentcraft",
      "image": "your-account-id.dkr.ecr.us-east-1.amazonaws.com/commentcraft:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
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

### 5.4 创建ECS服务

使用AWS控制台或CLI创建Fargate服务，配置：
- 任务定义: commentcraft-task
- VPC和子网
- 安全组: 允许80/443端口
- Application Load Balancer
- Auto Scaling（可选）

## 6. 环境变量配置

支持通过环境变量覆盖配置:

```bash
export COMMENTCRAFT_SECRET_KEY="your-secret-key"
export COMMENTCRAFT_MAX_AGE_DAYS="7"
export COMMENTCRAFT_CLEANUP_INTERVAL="10"
export AWS_REGION="us-east-1"
```

## 7. 数据备份

### 7.1 备份SQLite数据库

```bash
# 停止应用
sudo systemctl stop commentcraft

# 备份数据库
cp /path/to/CommentCraft/data/commentcraft.db /backup/commentcraft_$(date +%Y%m%d).db

# 启动应用
sudo systemctl start commentcraft
```

### 7.2 自动备份脚本

创建 `/usr/local/bin/backup-commentcraft.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backup/commentcraft"
DATA_DIR="/home/ubuntu/CommentCraft/data"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
tar -czf $BACKUP_DIR/commentcraft_$DATE.tar.gz $DATA_DIR

# 删除30天前的备份
find $BACKUP_DIR -name "commentcraft_*.tar.gz" -mtime +30 -delete
```

添加到crontab（每天凌晨2点备份）:

```bash
crontab -e
# 添加
0 2 * * * /usr/local/bin/backup-commentcraft.sh
```

## 8. 监控和日志

### 8.1 应用日志

日志位置: `CommentCraft/backend/logs/app.log`

查看日志:

```bash
tail -f /path/to/CommentCraft/backend/logs/app.log
```

### 8.2 Nginx日志

```bash
# 访问日志
tail -f /var/log/nginx/access.log

# 错误日志
tail -f /var/log/nginx/error.log
```

### 8.3 系统监控

```bash
# CPU和内存
htop

# 磁盘使用
df -h

# 进程
ps aux | grep python
```

## 9. 性能调优

### 9.1 Uvicorn多进程

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 9.2 数据库优化

SQLite配置:

```python
# 在database.py中添加
conn.execute("PRAGMA journal_mode=WAL")
conn.execute("PRAGMA synchronous=NORMAL")
conn.execute("PRAGMA cache_size=10000")
```

### 9.3 Nginx缓存

在Nginx配置中添加:

```nginx
location /assets {
    proxy_pass http://127.0.0.1:8000/assets;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

## 10. 故障排除

### 10.1 服务无法启动

检查:
1. 端口是否被占用: `lsof -i :8000`
2. Python环境: `which python`
3. 依赖是否安装: `pip list`
4. 配置文件是否正确
5. 日志文件: `tail -f logs/app.log`

### 10.2 数据库锁定

```bash
# 检查是否有其他进程访问数据库
lsof /path/to/commentcraft.db

# 重启服务
sudo systemctl restart commentcraft
```

### 10.3 Bedrock调用失败

检查:
1. AWS凭证是否正确
2. IAM权限是否足够
3. 网络连接是否正常
4. 区域设置是否正确

### 10.4 磁盘空间不足

```bash
# 清理旧日志
find /path/to/logs -name "*.log.*" -mtime +7 -delete

# 清理旧会话（手动）
# 检查data目录大小
du -sh /path/to/data

# 触发会话清理
curl -X POST http://localhost:8000/api/sessions/0/cleanup \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 11. 安全检查清单

- [ ] 修改默认secret_key
- [ ] 配置HTTPS
- [ ] 限制CORS来源
- [ ] 配置防火墙
- [ ] 使用强密码
- [ ] 定期更新依赖
- [ ] 配置备份
- [ ] 限制SSH访问
- [ ] 启用日志审计
- [ ] 定期安全扫描

## 12. 更新应用

### 12.1 代码更新

```bash
# 备份数据
cp -r data data.backup

# 拉取最新代码
git pull origin main

# 更新后端依赖
cd backend
pip install -r requirements.txt

# 重新构建前端
cd ../frontend
npm install
npm run build

# 重启服务
sudo systemctl restart commentcraft
```

### 12.2 数据库迁移

如果有数据库schema变更，需要手动执行迁移脚本。

## 13. 扩展部署

### 13.1 负载均衡

使用AWS ALB或Nginx实现多实例负载均衡。

### 13.2 数据库分离

考虑使用PostgreSQL或MySQL替代SQLite以支持更高并发。

### 13.3 对象存储

使用S3存储图片文件以减轻本地存储压力。

## 14. 联系和支持

如有部署问题，请检查：
1. 项目文档
2. 日志文件
3. GitHub Issues（如适用）
