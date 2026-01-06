# CommentCraft 部署检查清单

## 📋 部署前检查

### 1. 环境准备

- [ ] Python 3.9+ 已安装
- [ ] Node.js 16+ 已安装
- [ ] AWS账号已配置
- [ ] AWS Bedrock权限已授予
- [ ] 服务器/实例已就绪

### 2. 代码准备

- [ ] 项目代码已上传到服务器
- [ ] 所有文件权限正确
- [ ] Git仓库已初始化（可选）

### 3. 配置修改

**必须修改的配置**:

- [ ] `backend/config.yaml` 中的 `security.secret_key`
  - 生成新的随机密钥
  - 至少32个字符
  
- [ ] 修改默认用户密码
  - 启动后立即修改 admin/admin
  - 修改或删除 test/test

- [ ] AWS配置
  - [ ] 配置 IAM 角色（推荐）或
  - [ ] 设置环境变量 AWS_ACCESS_KEY_ID 和 AWS_SECRET_ACCESS_KEY
  - [ ] 验证 AWS_DEFAULT_REGION 设置

- [ ] CORS 设置（如果前后端分离部署）
  - 在 `main.py` 中修改 `allow_origins`

### 4. 依赖安装

**后端**:
```bash
cd /path/to/CommentCraft/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
- [ ] 所有依赖安装成功
- [ ] 无版本冲突

**前端**:
```bash
cd /path/to/CommentCraft/frontend
npm install
npm run build
```
- [ ] 所有依赖安装成功
- [ ] 构建成功，生成 dist/ 目录
- [ ] dist/ 目录包含 index.html 和 assets/

### 5. 数据目录

- [ ] 创建 data/ 目录
- [ ] 创建 logs/ 目录
- [ ] 目录权限正确（可读写）
- [ ] 确保有足够磁盘空间（建议至少10GB）

### 6. 防火墙和网络

- [ ] 开放应用端口（默认8000）
- [ ] 配置安全组/防火墙规则
- [ ] HTTPS配置（生产环境推荐）
- [ ] DNS解析配置（如有域名）

## 🚀 部署步骤

### 方式1: 直接运行

```bash
cd backend
source venv/bin/activate
python main.py
```

- [ ] 应用成功启动
- [ ] 日志输出正常
- [ ] 可以访问 http://服务器IP:8000

### 方式2: 使用systemd（推荐）

1. 创建服务文件:
```bash
sudo vim /etc/systemd/system/commentcraft.service
```

2. 编辑内容（根据实际路径修改）:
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

3. 启动服务:
```bash
sudo systemctl daemon-reload
sudo systemctl enable commentcraft
sudo systemctl start commentcraft
```

- [ ] 服务启动成功
- [ ] 服务状态正常: `sudo systemctl status commentcraft`
- [ ] 日志正常: `sudo journalctl -u commentcraft -f`

### 方式3: 使用Nginx反向代理（推荐生产环境）

1. 安装Nginx:
```bash
sudo apt update
sudo apt install nginx
```

2. 创建配置:
```bash
sudo vim /etc/nginx/sites-available/commentcraft
```

3. 编辑配置（根据域名修改）

4. 启用配置:
```bash
sudo ln -s /etc/nginx/sites-available/commentcraft /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

- [ ] Nginx配置正确
- [ ] 可以通过域名/IP访问
- [ ] 静态资源正确加载

### 配置HTTPS（推荐）

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

- [ ] SSL证书获取成功
- [ ] HTTPS访问正常
- [ ] HTTP自动重定向到HTTPS

## ✅ 部署后验证

### 1. 功能测试

- [ ] 访问应用首页
- [ ] 登录功能正常（test/test 和 admin/admin）
- [ ] 创建会话功能正常
- [ ] 平台列表正确显示
- [ ] 管理员功能可访问（admin用户）
- [ ] 普通用户无法访问管理功能

### 2. API测试

```bash
# 健康检查
curl http://服务器IP:8000/api/health

# 登录测试
curl -X POST http://服务器IP:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test","remember_me":false}'
```

- [ ] 健康检查返回正常
- [ ] 登录API正常
- [ ] 返回token

### 3. 数据库验证

```bash
cd /path/to/CommentCraft/data
sqlite3 commentcraft.db ".tables"
sqlite3 commentcraft.db "SELECT * FROM users;"
```

- [ ] 数据库文件存在
- [ ] 表结构正确
- [ ] 默认用户已创建
- [ ] 默认提示词已创建

### 4. 日志检查

```bash
tail -f /path/to/CommentCraft/backend/logs/app.log
```

- [ ] 日志文件正常创建
- [ ] 日志格式正确
- [ ] 无严重错误

### 5. 性能测试

- [ ] 页面加载速度正常（< 3秒）
- [ ] API响应时间正常（< 1秒）
- [ ] 图片上传功能正常
- [ ] 无内存泄漏

### 6. 安全检查

- [ ] 默认密码已修改
- [ ] secret_key 已修改
- [ ] 数据库文件权限正确（不可公开访问）
- [ ] 日志文件不包含敏感信息
- [ ] HTTPS已配置（生产环境）

## 🔧 故障排查

### 应用无法启动

1. 检查Python版本: `python --version`
2. 检查依赖: `pip list`
3. 查看日志: `tail -f logs/app.log`
4. 检查端口: `lsof -i :8000`

### 前端无法访问

1. 确认前端已构建: `ls frontend/dist/`
2. 检查后端日志是否有静态文件服务警告
3. 清除浏览器缓存
4. 检查Nginx配置（如使用）

### AWS Bedrock连接失败

1. 检查AWS凭证: `aws sts get-caller-identity`
2. 验证Bedrock权限
3. 检查区域配置
4. 查看网络连接

### 数据库错误

1. 检查data目录权限
2. 查看数据库文件是否损坏
3. 备份并重新初始化

## 📊 监控建议

### 系统监控

- [ ] 配置CPU/内存监控
- [ ] 配置磁盘空间监控
- [ ] 配置进程监控

### 应用监控

- [ ] 配置日志监控（错误告警）
- [ ] 配置API响应时间监控
- [ ] 配置可用性监控

### 备份策略

- [ ] 配置数据库定期备份
- [ ] 配置会话数据备份
- [ ] 配置日志归档

## 🔐 安全加固

- [ ] 限制SSH访问（仅特定IP）
- [ ] 配置fail2ban（防暴力破解）
- [ ] 定期更新系统和依赖
- [ ] 启用应用防火墙
- [ ] 配置入侵检测
- [ ] 定期安全审计

## 📝 维护清单

### 日常维护

- [ ] 检查应用状态
- [ ] 查看错误日志
- [ ] 监控磁盘空间
- [ ] 检查过期会话清理

### 周期维护

- [ ] 每周：检查系统更新
- [ ] 每月：数据库备份验证
- [ ] 每季度：安全审计
- [ ] 每半年：依赖更新

## 📞 紧急联系

**问题上报流程**:
1. 收集错误日志
2. 记录复现步骤
3. 检查已知问题
4. 提交Issue或联系技术支持

**日志位置**:
- 应用日志: `backend/logs/app.log`
- Nginx日志: `/var/log/nginx/`
- 系统日志: `/var/log/syslog`

---

✅ **部署完成！**

最后检查日期: _____________
部署人员: _____________
生产环境URL: _____________
备注: _____________
