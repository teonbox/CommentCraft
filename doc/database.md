# 数据库设计文档

## 概述

CommentCraft使用SQLite作为数据库，提供轻量级的数据持久化方案。

## 数据库文件位置

默认位置: `data/commentcraft.db`

可通过配置文件修改。

## 表结构

### users - 用户表

存储系统用户信息。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 用户ID |
| username | TEXT | UNIQUE, NOT NULL | 用户名 |
| password_hash | TEXT | NOT NULL | 密码哈希 |
| role | TEXT | NOT NULL, DEFAULT 'user' | 角色 (user/admin) |
| created_at | TEXT | NOT NULL | 创建时间 |
| last_login | TEXT | | 最后登录时间 |

**索引:**
- 无额外索引（username已有UNIQUE索引）

**约束:**
- role CHECK: role IN ('user', 'admin')

### sessions - 会话表

存储用户的评论生成会话。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 会话ID |
| user_id | INTEGER | NOT NULL, FOREIGN KEY | 所属用户ID |
| platform | TEXT | NOT NULL | 平台类型 |
| title | TEXT | | 会话标题 |
| status | TEXT | NOT NULL, DEFAULT 'active' | 会话状态 |
| created_at | TEXT | NOT NULL | 创建时间 |
| updated_at | TEXT | NOT NULL | 更新时间 |
| last_activity_at | TEXT | NOT NULL | 最后活动时间 |

**索引:**
- idx_sessions_user_id (user_id)
- idx_sessions_updated_at (updated_at)

**约束:**
- platform CHECK: platform IN ('dianping', 'ctrip', 'jd-taobao')
- FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE

### messages - 消息表

存储会话中的对话消息。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 消息ID |
| session_id | INTEGER | NOT NULL, FOREIGN KEY | 所属会话ID |
| role | TEXT | NOT NULL | 消息角色 (user/assistant) |
| content | TEXT | NOT NULL | 消息内容 |
| message_type | TEXT | NOT NULL | 消息类型 |
| created_at | TEXT | NOT NULL | 创建时间 |

**索引:**
- idx_messages_session_id (session_id)

**约束:**
- role CHECK: role IN ('user', 'assistant')
- message_type CHECK: message_type IN ('description', 'title', 'comment', 'optimization')
- FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE

### images - 图片表

存储上传的图片信息。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 图片ID |
| session_id | INTEGER | NOT NULL, FOREIGN KEY | 所属会话ID |
| message_id | INTEGER | FOREIGN KEY | 关联消息ID |
| image_path | TEXT | NOT NULL | 图片路径 |
| upload_time | TEXT | NOT NULL | 上传时间 |

**索引:**
- idx_images_session_id (session_id)

**约束:**
- FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
- FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE

### prompts - 提示词表

存储各平台的提示词模板。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 提示词ID |
| platform | TEXT | NOT NULL | 平台类型 |
| prompt_type | TEXT | NOT NULL | 提示词类型 |
| content | TEXT | NOT NULL | 提示词内容 |
| version | INTEGER | NOT NULL, DEFAULT 1 | 版本号 |
| created_at | TEXT | NOT NULL | 创建时间 |
| created_by | INTEGER | NOT NULL, FOREIGN KEY | 创建者ID |
| is_active | INTEGER | NOT NULL, DEFAULT 1 | 是否激活 |

**索引:**
- idx_prompts_platform_type (platform, prompt_type)

**约束:**
- platform CHECK: platform IN ('dianping', 'ctrip', 'jd-taobao')
- prompt_type CHECK: prompt_type IN ('title', 'comment')
- FOREIGN KEY (created_by) REFERENCES users(id)

### login_logs - 登录日志表

记录用户登录历史。

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 日志ID |
| user_id | INTEGER | NOT NULL, FOREIGN KEY | 用户ID |
| login_time | TEXT | NOT NULL | 登录时间 |
| ip_address | TEXT | | IP地址 |
| user_agent | TEXT | | 用户代理 |

**索引:**
- idx_login_logs_user_id (user_id)

**约束:**
- FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE

## 数据关系

```
users (1) ─────> (N) sessions
              │
              └──> (N) prompts (created_by)
              │
              └──> (N) login_logs

sessions (1) ─────> (N) messages
            └─────> (N) images

messages (1) ─────> (N) images (optional)
```

## 级联删除规则

- 删除用户 → 级联删除其所有会话、登录日志
- 删除会话 → 级联删除其所有消息和图片
- 删除消息 → 级联删除其关联的图片

## 默认数据

### 默认用户

系统初始化时创建两个默认用户：

1. test / test (普通用户)
2. admin / admin (管理员)

### 默认提示词

为三个平台各创建两套提示词（标题生成、评论生成），共6条记录。

## 备份建议

```bash
# 备份数据库
cp data/commentcraft.db data/commentcraft.db.backup

# 定期备份脚本
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
cp data/commentcraft.db backups/commentcraft_${DATE}.db
```

## 数据迁移

数据库会在首次启动时自动初始化。如需重置：

```bash
# 停止应用
# 删除数据库文件
rm data/commentcraft.db
# 重新启动应用（会自动创建新库）
```

## 性能优化

1. 已创建必要的索引
2. 使用级联删除减少应用层操作
3. 使用TEXT存储时间戳（ISO格式）
4. 定期清理过期会话数据

## 查询示例

```sql
-- 获取用户的所有会话
SELECT * FROM sessions 
WHERE user_id = ? 
ORDER BY updated_at DESC;

-- 获取会话的所有消息
SELECT m.*, GROUP_CONCAT(i.image_path) as images
FROM messages m
LEFT JOIN images i ON m.id = i.message_id
WHERE m.session_id = ?
GROUP BY m.id
ORDER BY m.created_at ASC;

-- 获取过期会话
SELECT * FROM sessions 
WHERE last_activity_at < datetime('now', '-7 days');

-- 获取活跃提示词
SELECT * FROM prompts 
WHERE platform = ? 
AND prompt_type = ? 
AND is_active = 1;
```
