# CommentCraft 数据库设计文档

## 1. 数据库选型
- **类型**: SQLite
- **原因**: 轻量级、零配置、适合中小规模应用
- **路径**: `data/commentcraft.db`

## 2. 数据表设计

### 2.1 users 表
用户信息表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 用户ID |
| username | STRING | UNIQUE, NOT NULL | 用户名 |
| hashed_password | STRING | NOT NULL | 密码哈希 |
| is_admin | BOOLEAN | NOT NULL, DEFAULT FALSE | 是否管理员 |
| created_at | DATETIME | NOT NULL | 创建时间 |

索引:
- `ix_users_username` on `username`

### 2.2 login_logs 表
登录日志表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 日志ID |
| user_id | INTEGER | FOREIGN KEY, NOT NULL | 用户ID |
| login_time | DATETIME | NOT NULL | 登录时间 |
| ip_address | STRING | NULL | IP地址 |
| user_agent | STRING | NULL | 用户代理 |

外键:
- `user_id` REFERENCES `users(id)` ON DELETE CASCADE

### 2.3 sessions 表
会话信息表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 会话ID |
| user_id | INTEGER | FOREIGN KEY, NOT NULL | 用户ID |
| title | STRING | NOT NULL | 会话标题 |
| platform | STRING | NOT NULL | 平台类型 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

外键:
- `user_id` REFERENCES `users(id)` ON DELETE CASCADE

平台枚举值:
- `dianping`: 大众点评
- `ctrip`: 携程旅游
- `jd_taobao`: 京东淘宝

### 2.4 prompts 表
提示词模板表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 提示词ID |
| platform | STRING | NOT NULL | 平台类型 |
| prompt_type | STRING | NOT NULL | 提示词类型 |
| content | TEXT | NOT NULL | 提示词内容 |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | 是否激活 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| created_by | INTEGER | FOREIGN KEY, NULL | 创建人ID |

提示词类型枚举:
- `title`: 标题生成
- `comment`: 评论生成

### 2.5 prompt_versions 表
提示词版本历史表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 版本ID |
| prompt_id | INTEGER | FOREIGN KEY, NOT NULL | 提示词ID |
| content | TEXT | NOT NULL | 提示词内容 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| created_by | INTEGER | FOREIGN KEY, NULL | 创建人ID |

外键:
- `prompt_id` REFERENCES `prompts(id)` ON DELETE CASCADE

## 3. 文件系统存储

### 3.1 会话数据
路径: `data/sessions/{session_id}/session.json`

结构:
```json
{
  "id": 1,
  "user_id": 1,
  "platform": "dianping",
  "title": "标题",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00",
  "messages": [
    {
      "role": "user",
      "content": "用户输入",
      "timestamp": "2024-01-01T00:00:00"
    },
    {
      "role": "assistant",
      "content": "AI回复",
      "timestamp": "2024-01-01T00:00:00"
    }
  ],
  "images": ["20240101_120000_000000.jpg"]
}
```

### 3.2 图片存储
路径: `data/sessions/{session_id}/images/{filename}`

命名规则: `{timestamp}.{extension}`
- timestamp: YYYYMMDD_HHMMSS_ffffff
- extension: jpg, jpeg, png, gif, webp

## 4. 数据关系

```
users (1) ──< (N) login_logs
users (1) ──< (N) sessions
users (1) ──< (N) prompts (created_by)
users (1) ──< (N) prompt_versions (created_by)
prompts (1) ──< (N) prompt_versions
```

## 5. 初始化数据

### 5.1 默认用户
- 普通用户: `test` / `test`
- 管理员: `admin` / `admin`

### 5.2 默认提示词
每个平台包含2个提示词（title和comment）:
- dianping: 大众点评风格提示词
- ctrip: 携程旅游风格提示词
- jd_taobao: 电商评论风格提示词

## 6. 数据清理策略

### 6.1 自动清理
- 定时任务：每10分钟执行一次
- 清理条件：updated_at < (当前时间 - 7天)
- 清理范围：sessions表记录 + 文件系统数据

### 6.2 手动清理
- API接口：POST /api/sessions/cleanup
- 清理范围：当前用户的过期会话
- 权限要求：已认证用户

### 6.3 级联删除
- 删除用户：自动删除其所有会话和登录日志
- 删除会话：自动删除文件系统中的会话目录
- 删除提示词：自动删除其所有版本历史
