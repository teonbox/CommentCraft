# CommentCraft 部署文档

## 1. 部署环境要求

### 1.1 硬件要求

- CPU: 2核及以上
- 内存: 4GB 及以上
- 磁盘: 20GB 及以上（根据图片存储需求调整）

### 1.2 软件要求

- 操作系统: Linux (推荐 Ubuntu 20.04+) / macOS / Windows
- Python: 3.9 或更高版本
- Node.js: 16 或更高版本
- AWS 账户: 用于 Bedrock 服务

## 2. AWS Bedrock 配置

### 2.1 启用 Bedrock 服务

1. 登录 AWS 控制台
2. 进入 Bedrock 服务页面
3. 在 Model access 中申请 Claude 4.5 Sonnet 模型访问权限
4. 等待审批通过（通常几分钟）

### 2.2 配置 IAM 权限

创建 IAM 角色或用户，授予以下权限：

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
            "Resource": "*"
        }
    ]
}
```

### 2.3 配置凭证

**方法 1: 使用 IAM 角色（推荐用于 EC2/ECS）**
- EC2/ECS 实例绑定 IAM 角色
- 无需配置凭证文件

**方法 2: 使用环境变量**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

**方法 3: 使用 AWS CLI 配置**
```bash
aws configure
```

## 3. 本地开发部署

### 3.1 克隆代码

```bash
git clone <repository_url>
cd CommentCraft
```

### 3.2 后端部署

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 修改配置
cp config.yaml config.local.yaml
# 编辑 config.local.yaml，修改必要的配置项

# 启动服务
python main.py
```

### 3.3 前端部署

```bash
cd frontend

# 安装依赖
npm install

# 开发模式
npm run dev

# 构建生产版本
npm run build
```

## 4. 生产环境部署

### 4.1 准备工作

1. 购买域名和 SSL 证书（可选）
2. 准备服务器（AWS EC2/ECS、阿里云等）
3. 配置安全组/防火墙规则

### 4.2 部署步骤

#### 步骤 1: 构建前端

```bash
cd frontend
npm install
npm run build
```

构建完成后，dist 目录包含所有静态文件。

#### 步骤 2: 配置后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 修改配置文件
vi config.yaml
```

关键配置项：
```yaml
server:
  host: "0.0.0.0"
  port: 8000
  frontend_path: "../frontend/dist"

auth:
  secret_key: "生产环境请使用强随机密钥"

aws:
  region: "us-west-2"
  bedrock_model_id: "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
```

#### 步骤 3: 创建系统服务

创建 systemd 服务文件 `/etc/systemd/system/commentcraft.service`:

```ini
[Unit]
Description=CommentCraft Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/CommentCraft/backend
Environment="AWS_DEFAULT_REGION=us-west-2"
ExecStart=/usr/bin/python3 /path/to/CommentCraft/backend/main.py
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

#### 步骤 4: 配置 Nginx 反向代理（可选）

创建 Nginx 配置 `/etc/nginx/sites-available/commentcraft`:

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
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/commentcraft /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### 步骤 5: 配置 SSL（推荐）

使用 Let's Encrypt 免费证书：

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 5. Docker 部署（可选）

### 5.1 创建 Dockerfile

**后端 Dockerfile** (`backend/Dockerfile`):
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "main.py"]
```

**前端 Dockerfile** (`frontend/Dockerfile`):
```dockerfile
FROM node:16 as build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
```

### 5.2 Docker Compose

创建 `docker-compose.yml`:

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
      - AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}
      - AWS_DEFAULT_REGION=us-west-2
    restart: always

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: always
```

启动：
```bash
docker-compose up -d
```

## 6. AWS ECS 部署

### 6.1 准备工作

1. 创建 ECR 仓库
2. 构建并推送镜像到 ECR
3. 创建 ECS 集群

### 6.2 推送镜像

```bash
# 登录 ECR
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-west-2.amazonaws.com

# 构建镜像
docker build -t commentcraft-backend ./backend
docker tag commentcraft-backend:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/commentcraft-backend:latest

# 推送镜像
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/commentcraft-backend:latest
```

### 6.3 创建任务定义

使用 AWS 控制台或 CLI 创建 ECS 任务定义，配置：
- 容器镜像
- 环境变量
- IAM 角色
- 端口映射
- 持久化存储（EFS）

### 6.4 创建服务

1. 创建 ECS 服务
2. 配置负载均衡器
3. 配置自动扩展

## 7. 环境变量配置

### 7.1 必需环境变量

```bash
# AWS 凭证（如果不使用 IAM 角色）
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-west-2
```

### 7.2 可选环境变量

```bash
# 覆盖配置文件设置
export SERVER_PORT=8000
export LOG_LEVEL=INFO
```

## 8. 安全加固

### 8.1 修改默认密码

首次部署后，立即修改默认用户密码：
- 登录 admin 账户
- 修改 admin 和 test 用户的密码

### 8.2 配置防火墙

```bash
# Ubuntu/Debian
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### 8.3 更新 JWT 密钥

修改 `config.yaml` 中的 `auth.secret_key`，使用强随机密钥：

```bash
# 生成随机密钥
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 8.4 限制文件权限

```bash
chmod 600 config.yaml
chmod 700 data/
chmod 700 logs/
```

## 9. 备份与恢复

### 9.1 备份内容

- 数据库文件: `data/commentcraft.db`
- Session 数据: `data/sessions/`
- 图片数据: `data/images/`
- 配置文件: `config.yaml`

### 9.2 备份脚本

```bash
#!/bin/bash
BACKUP_DIR="/backup/commentcraft/$(date +%Y%m%d)"
mkdir -p $BACKUP_DIR

cp -r data/ $BACKUP_DIR/
cp config.yaml $BACKUP_DIR/

tar -czf $BACKUP_DIR.tar.gz $BACKUP_DIR
rm -rf $BACKUP_DIR
```

### 9.3 恢复数据

```bash
# 停止服务
sudo systemctl stop commentcraft

# 恢复数据
tar -xzf backup.tar.gz
cp -r backup/data/ ./
cp backup/config.yaml ./

# 启动服务
sudo systemctl start commentcraft
```

## 10. 监控与维护

### 10.1 日志查看

```bash
# systemd 服务日志
sudo journalctl -u commentcraft -f

# 应用日志
tail -f logs/app.log
```

### 10.2 性能监控

- CPU 使用率
- 内存使用率
- 磁盘空间
- 网络流量

### 10.3 定期维护

- 定期备份数据
- 检查日志文件大小
- 更新依赖包
- 检查安全补丁

## 11. 故障排查

### 11.1 服务无法启动

检查：
- Python 版本是否正确
- 依赖是否完整安装
- 配置文件是否正确
- 端口是否被占用

### 11.2 AI 生成失败

检查：
- AWS 凭证是否正确
- Bedrock 服务是否可用
- 区域配置是否正确
- 模型访问权限是否授予

### 11.3 前端无法访问

检查：
- 前端构建是否成功
- 后端服务是否运行
- 静态文件路径是否正确
- 防火墙规则是否正确

## 12. 性能优化建议

### 12.1 数据库优化

- 定期清理过期 Session
- 定期清理登录日志
- 使用 VACUUM 压缩数据库

### 12.2 存储优化

- 定期清理未使用的图片
- 压缩旧图片文件
- 使用对象存储（S3）存储图片

### 12.3 缓存优化

- 使用 CDN 加速静态资源
- 启用浏览器缓存
- 使用 Redis 缓存提示词

## 13. 扩展部署

### 13.1 负载均衡

使用多个后端实例 + 负载均衡器：
- AWS ELB/ALB
- Nginx 负载均衡
- HAProxy

### 13.2 数据库分离

将 SQLite 迁移到：
- PostgreSQL
- MySQL
- Amazon RDS

### 13.3 对象存储

将图片存储迁移到：
- AWS S3
- 阿里云 OSS
- 七牛云存储
