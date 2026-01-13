# CommentCraft API 文档

## API 概述

CommentCraft 提供 RESTful API，所有 API 端点都以 `/api` 为前缀。

### 基础信息
- **基础URL**: `http://localhost:8000/api`（开发环境）
- **协议**: HTTP/HTTPS
- **数据格式**: JSON（除文件上传外）
- **编码**: UTF-8
- **认证**: 无（当前版本）

### 通用响应格式

#### 成功响应
```json
{
  "field1": "value1",
  "field2": "value2"
}
```

#### 错误响应
```json
{
  "error": "错误类型",
  "detail": "详细错误信息"
}
```

### HTTP 状态码
- `200 OK`: 请求成功
- `201 Created`: 资源创建成功
- `400 Bad Request`: 请求参数错误
- `404 Not Found`: 资源不存在
- `500 Internal Server Error`: 服务器内部错误

## API 端点详细说明

### 1. 创建会话

创建一个新的评论生成会话。

**端点**: `POST /api/sessions/create`

**请求头**:
```
Content-Type: application/json
```

**请求体**:
```json
{
  "platform": "大众点评"
}
```

**参数说明**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| platform | string | 是 | 平台名称，可选值：`大众点评`、`携程旅游`、`京东淘宝` |

**响应示例**（成功 - 200）:
```json
{
  "session_id": 1,
  "title": "新评论 - 大众点评 - 2024-01-04 10:30",
  "platform": "大众点评",
  "created_at": "2024-01-04T10:30:00.000000Z",
  "last_modified": "2024-01-04T10:30:00.000000Z",
  "conversation": []
}
```

**响应字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| session_id | integer | 会话唯一标识符 |
| title | string | 会话标题（默认格式） |
| platform | string | 平台名称 |
| created_at | string | 创建时间（ISO 8601格式，UTC） |
| last_modified | string | 最后修改时间（ISO 8601格式，UTC） |
| conversation | array | 对话历史（初始为空） |

**错误响应**:

400 - 无效的平台:
```json
{
  "detail": "Invalid platform. Must be one of: 大众点评, 携程旅游, 京东淘宝"
}
```

500 - 服务器错误:
```json
{
  "error": "Internal server error",
  "detail": "Failed to create session: [具体错误信息]"
}
```

---

### 2. 获取会话列表

获取所有会话的列表，按最后修改时间倒序排列。

**端点**: `GET /api/sessions/list`

**请求头**: 无特殊要求

**请求参数**: 无

**响应示例**（成功 - 200）:
```json
{
  "sessions": [
    {
      "session_id": 3,
      "title": "北京故宫一日游",
      "platform": "携程旅游",
      "created_at": "2024-01-04T14:20:00.000000Z",
      "last_modified": "2024-01-04T15:45:00.000000Z"
    },
    {
      "session_id": 2,
      "title": "川菜馆美食体验",
      "platform": "大众点评",
      "created_at": "2024-01-04T10:30:00.000000Z",
      "last_modified": "2024-01-04T11:20:00.000000Z"
    },
    {
      "session_id": 1,
      "title": "蓝牙音箱购买评价",
      "platform": "京东淘宝",
      "created_at": "2024-01-03T16:00:00.000000Z",
      "last_modified": "2024-01-03T16:15:00.000000Z"
    }
  ]
}
```

**响应字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| sessions | array | 会话列表数组 |
| session_id | integer | 会话ID |
| title | string | 会话标题 |
| platform | string | 平台名称 |
| created_at | string | 创建时间 |
| last_modified | string | 最后修改时间（用于排序） |

**排序规则**: 按 `last_modified` 降序排列（最新的在前）

**错误响应**:

500 - 服务器错误:
```json
{
  "detail": "Failed to list sessions: [具体错误信息]"
}
```

---

### 3. 获取会话详情

获取指定会话的完整信息，包括对话历史。

**端点**: `GET /api/sessions/{session_id}`

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| session_id | integer | 是 | 会话ID |

**请求示例**:
```
GET /api/sessions/1
```

**响应示例**（成功 - 200）:
```json
{
  "session_id": 1,
  "title": "川菜馆美食体验",
  "platform": "大众点评",
  "created_at": "2024-01-04T10:30:00.000000Z",
  "last_modified": "2024-01-04T11:20:00.000000Z",
  "conversation": [
    {
      "role": "user",
      "content": "去了一家川菜馆，点了水煮鱼和毛血旺...",
      "timestamp": "2024-01-04T10:31:00.000000Z",
      "images": [
        "images/image_0_a1b2c3d4.jpg",
        "images/image_1_e5f6g7h8.jpg"
      ]
    },
    {
      "role": "assistant",
      "content": "这家川菜馆真的惊艳到我了！水煮鱼的鱼肉...",
      "timestamp": "2024-01-04T10:31:08.000000Z"
    },
    {
      "role": "user",
      "content": "语气改得更轻松一些，增加价格描述",
      "timestamp": "2024-01-04T11:15:00.000000Z"
    },
    {
      "role": "assistant",
      "content": "昨天和朋友去的这家川菜馆，真的太赞了！...",
      "timestamp": "2024-01-04T11:15:06.000000Z"
    }
  ]
}
```

**响应字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| conversation | array | 对话历史数组 |
| role | string | 角色：`user`（用户）或 `assistant`（AI） |
| content | string | 消息内容 |
| timestamp | string | 消息时间戳 |
| images | array | 图片路径数组（仅用户消息的首次可能有） |

**错误响应**:

404 - 会话不存在:
```json
{
  "detail": "Session 1 not found"
}
```

500 - 服务器错误:
```json
{
  "detail": "Failed to retrieve session: [具体错误信息]"
}
```

---

### 4. 删除会话

删除指定会话及其所有关联数据（包括图片文件）。

**端点**: `DELETE /api/sessions/{session_id}`

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| session_id | integer | 是 | 会话ID |

**请求示例**:
```
DELETE /api/sessions/1
```

**响应示例**（成功 - 200）:
```json
{
  "message": "Session 1 deleted successfully"
}
```

**错误响应**:

404 - 会话不存在:
```json
{
  "detail": "Session 1 not found"
}
```

500 - 服务器错误:
```json
{
  "detail": "Failed to delete session: [具体错误信息]"
}
```

**注意事项**:
- 删除操作不可逆
- 会话目录及所有内容将被永久删除
- 包括 session.json 和 images/ 目录下的所有文件

---

### 5. 生成/重新生成标题

为指定会话生成或重新生成标题。

**端点**: `POST /api/sessions/{session_id}/generate-title`

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| session_id | integer | 是 | 会话ID |

**请求示例**:
```
POST /api/sessions/1/generate-title
```

**请求体**: 无

**响应示例**（成功 - 200）:
```json
{
  "title": "川菜馆美食体验"
}
```

**响应字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| title | string | 生成的标题（最多30个字符） |

**错误响应**:

404 - 会话不存在:
```json
{
  "detail": "Session 1 not found"
}
```

400 - 无对话历史:
```json
{
  "detail": "No conversation history to generate title from"
}
```

500 - 生成失败:
```json
{
  "detail": "Failed to generate title: [具体错误信息]"
}
```

**注意事项**:
- 标题基于首次用户输入生成
- 如果 AI 生成失败，会返回默认格式标题
- 标题会自动更新到会话元数据中
- 生成时间通常 < 5秒

---

### 6. 生成评论

根据用户输入生成评论，支持首次上传图片和多轮反馈优化。

**端点**: `POST /api/sessions/{session_id}/generate-comment`

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| session_id | integer | 是 | 会话ID |

**请求头**:
```
Content-Type: multipart/form-data
```

**请求参数**（Form Data）:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| message | string | 是 | 用户输入的文字描述 |
| images | file[] | 否 | 图片文件数组（仅首次消息） |

**请求示例**:

首次生成（带图片）:
```
POST /api/sessions/1/generate-comment
Content-Type: multipart/form-data

message: 去了一家川菜馆，点了水煮鱼和毛血旺，味道很好...
images: [file1.jpg, file2.jpg]
```

反馈优化（仅文字）:
```
POST /api/sessions/1/generate-comment
Content-Type: multipart/form-data

message: 语气改得更轻松一些，增加价格描述
```

**响应示例**（成功 - 200）:
```json
{
  "comment": "这家川菜馆真的太惊艳了！水煮鱼的鱼肉嫩滑入味，麻辣鲜香恰到好处...",
  "session_id": 1
}
```

**响应字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| comment | string | AI生成的评论内容 |
| session_id | integer | 会话ID |

**错误响应**:

404 - 会话不存在:
```json
{
  "detail": "Session 1 not found"
}
```

400 - 反馈轮次上传图片:
```json
{
  "detail": "Images can only be uploaded with the first message"
}
```

400 - 图片数量超限:
```json
{
  "detail": "Maximum 20 images allowed"
}
```

400 - 图片格式不支持:
```json
{
  "detail": "Invalid file type: .bmp. Allowed: .jpg, .jpeg, .png, .gif, .webp"
}
```

400 - 图片大小超限:
```json
{
  "detail": "Image example.jpg exceeds maximum size of 5MB"
}
```

500 - 生成失败:
```json
{
  "detail": "Failed to generate comment: [具体错误信息]"
}
```

**图片限制**:
- **数量**: 最多20张
- **大小**: 单张最大5MB
- **格式**: JPG, JPEG, PNG, GIF, WebP
- **时机**: 仅首次消息可上传，反馈轮次不支持

**生成流程**:
1. 验证图片（如有）
2. 保存图片到 `data/{session_id}/images/`
3. 添加用户消息到对话历史
4. 根据平台获取相应策略
5. 生成平台特定的提示词
6. 调用 AWS Bedrock Claude 生成评论
7. 添加 AI 回复到对话历史
8. （首次）自动生成会话标题
9. 返回生成的评论

**性能指标**:
- 仅文字: 5-8秒
- 带图片: 8-10秒
- 图片越多，处理时间越长

---

### 7. 获取使用指南

获取平台特点、使用技巧和示例评论。

**端点**: `GET /api/guide`

**请求头**: 无特殊要求

**请求参数**: 无

**响应示例**（成功 - 200）:
```json
{
  "title": "CommentCraft Usage Guide",
  "introduction": "CommentCraft helps you generate platform-specific comments with AI assistance.",
  "platforms": [
    {
      "name": "大众点评 (Dianping)",
      "description": "Restaurant and food review platform",
      "focus": "Food taste, atmosphere, service quality",
      "tone": "Casual and warm",
      "length": "100-300 characters",
      "tips": [
        "Include specific dish names and your impressions",
        "Mention the atmosphere and dining environment",
        "Provide approximate cost per person",
        "Suggest suitable dining scenarios (date, family, friends)",
        "Be authentic and describe real experiences"
      ],
      "example": "这家店的小龙虾真的太赞了！麻辣鲜香..."
    },
    {
      "name": "携程旅游 (Ctrip Travel)",
      "description": "Travel and tourism review platform",
      "focus": "Attractions, travel experience, practical information",
      "tone": "Detailed and guide-like",
      "length": "150-400 characters",
      "tips": [
        "Describe the main attractions and highlights",
        "Include transportation details and accessibility",
        "Mention the best time to visit",
        "Provide practical tips for other travelers",
        "Share estimated time needed for the visit",
        "Include any costs or ticket information"
      ],
      "example": "故宫博物院绝对是北京必游景点！..."
    },
    {
      "name": "京东淘宝 (JD/Taobao)",
      "description": "E-commerce product review platform",
      "focus": "Product quality, logistics, value for money",
      "tone": "Objective and detailed",
      "length": "50-200 characters",
      "tips": [
        "Describe product appearance and quality",
        "Share actual usage experience",
        "Comment on logistics speed and packaging",
        "Evaluate value for money",
        "Mention seller service if relevant",
        "Be honest about any pros and cons"
      ],
      "example": "商品质量很好，跟描述的一致..."
    }
  ],
  "workflow": [
    "1. Create a new session and select the target platform",
    "2. In the first message, provide your description and upload relevant images (up to 20)",
    "3. Review the AI-generated comment",
    "4. Provide feedback to refine the comment (text only, no new images)",
    "5. Continue refining until satisfied",
    "6. Copy the final comment to use on your target platform"
  ],
  "tips": [
    "Be specific and detailed in your descriptions",
    "Upload clear, relevant images for better results",
    "Provide constructive feedback to improve generated comments",
    "Each session is locked to one platform for consistency",
    "Sessions are saved permanently until you delete them"
  ]
}
```

**响应字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| title | string | 指南标题 |
| introduction | string | 简介 |
| platforms | array | 平台信息数组 |
| workflow | array | 使用流程步骤 |
| tips | array | 使用建议 |

**平台信息字段**:
| 字段 | 类型 | 说明 |
|------|------|------|
| name | string | 平台名称 |
| description | string | 平台描述 |
| focus | string | 关注重点 |
| tone | string | 语气风格 |
| length | string | 建议字数范围 |
| tips | array | 写作技巧列表 |
| example | string | 示例评论 |

---

## 交互式 API 文档

应用启动后，可以访问自动生成的交互式 API 文档：

### Swagger UI
访问: `http://localhost:8000/docs`

功能：
- 查看所有 API 端点
- 查看请求/响应模型
- 在线测试 API
- 查看示例代码

### ReDoc
访问: `http://localhost:8000/redoc`

功能：
- 更清晰的文档展示
- 三栏式布局
- 便于打印和导出

## 客户端集成示例

### JavaScript/Axios

```javascript
// 创建 API 客户端
import axios from 'axios';

const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
});

// 创建会话
async function createSession(platform) {
  try {
    const response = await apiClient.post('/sessions/create', {
      platform: platform
    });
    return response.data;
  } catch (error) {
    console.error('Error creating session:', error);
    throw error;
  }
}

// 获取会话列表
async function getSessions() {
  try {
    const response = await apiClient.get('/sessions/list');
    return response.data.sessions;
  } catch (error) {
    console.error('Error fetching sessions:', error);
    throw error;
  }
}

// 生成评论（带图片）
async function generateComment(sessionId, message, images) {
  try {
    const formData = new FormData();
    formData.append('message', message);
    
    if (images && images.length > 0) {
      images.forEach((image, index) => {
        formData.append('images', image);
      });
    }
    
    const response = await apiClient.post(
      `/sessions/${sessionId}/generate-comment`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
    );
    return response.data;
  } catch (error) {
    console.error('Error generating comment:', error);
    throw error;
  }
}

// 删除会话
async function deleteSession(sessionId) {
  try {
    const response = await apiClient.delete(`/sessions/${sessionId}`);
    return response.data;
  } catch (error) {
    console.error('Error deleting session:', error);
    throw error;
  }
}
```

### Python/Requests

```python
import requests

BASE_URL = "http://localhost:8000/api"

# 创建会话
def create_session(platform):
    response = requests.post(
        f"{BASE_URL}/sessions/create",
        json={"platform": platform}
    )
    response.raise_for_status()
    return response.json()

# 获取会话列表
def get_sessions():
    response = requests.get(f"{BASE_URL}/sessions/list")
    response.raise_for_status()
    return response.json()["sessions"]

# 生成评论
def generate_comment(session_id, message, image_paths=None):
    files = []
    data = {"message": message}
    
    if image_paths:
        for path in image_paths:
            files.append(
                ("images", open(path, "rb"))
            )
    
    response = requests.post(
        f"{BASE_URL}/sessions/{session_id}/generate-comment",
        data=data,
        files=files if files else None
    )
    response.raise_for_status()
    return response.json()

# 删除会话
def delete_session(session_id):
    response = requests.delete(f"{BASE_URL}/sessions/{session_id}")
    response.raise_for_status()
    return response.json()
```

### cURL

```bash
# 创建会话
curl -X POST http://localhost:8000/api/sessions/create \
  -H "Content-Type: application/json" \
  -d '{"platform": "大众点评"}'

# 获取会话列表
curl http://localhost:8000/api/sessions/list

# 获取会话详情
curl http://localhost:8000/api/sessions/1

# 生成评论（带图片）
curl -X POST http://localhost:8000/api/sessions/1/generate-comment \
  -F "message=去了一家川菜馆，味道很好" \
  -F "images=@image1.jpg" \
  -F "images=@image2.jpg"

# 生成评论（仅文字）
curl -X POST http://localhost:8000/api/sessions/1/generate-comment \
  -F "message=语气改得更轻松一些"

# 重新生成标题
curl -X POST http://localhost:8000/api/sessions/1/generate-title

# 删除会话
curl -X DELETE http://localhost:8000/api/sessions/1

# 获取使用指南
curl http://localhost:8000/api/guide
```

## 错误处理最佳实践

### 客户端错误处理

```javascript
async function handleApiCall(apiFunction) {
  try {
    const result = await apiFunction();
    return { success: true, data: result };
  } catch (error) {
    if (error.response) {
      // 服务器返回错误响应
      const status = error.response.status;
      const detail = error.response.data.detail || error.response.data.error;
      
      if (status === 400) {
        return { 
          success: false, 
          error: '请求参数错误', 
          detail: detail,
          retry: false
        };
      } else if (status === 404) {
        return { 
          success: false, 
          error: '资源不存在', 
          detail: detail,
          retry: false
        };
      } else if (status === 500) {
        return { 
          success: false, 
          error: '服务器错误', 
          detail: detail,
          retry: true
        };
      }
    } else if (error.request) {
      // 请求发送但没有收到响应
      return { 
        success: false, 
        error: '网络错误', 
        detail: '无法连接到服务器',
        retry: true
      };
    } else {
      // 其他错误
      return { 
        success: false, 
        error: '未知错误', 
        detail: error.message,
        retry: false
      };
    }
  }
}
```

### 重试逻辑

```javascript
async function callWithRetry(apiFunction, maxRetries = 3) {
  let lastError;
  
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await apiFunction();
    } catch (error) {
      lastError = error;
      
      // 只对特定错误重试
      if (error.response && error.response.status < 500) {
        throw error; // 客户端错误不重试
      }
      
      // 等待后重试
      if (i < maxRetries - 1) {
        await new Promise(resolve => 
          setTimeout(resolve, 1000 * (i + 1))
        );
      }
    }
  }
  
  throw lastError;
}
```

## 性能优化建议

### 1. 图片优化
- 上传前压缩图片
- 调整图片尺寸（如最大1920x1080）
- 使用合适的图片格式

### 2. 请求优化
- 合理设置超时时间
- 避免频繁请求
- 使用防抖和节流

### 3. 缓存策略
- 缓存会话列表
- 缓存使用指南
- 本地存储会话详情

## API 版本管理

当前版本: `v1.0.0`

未来版本计划：
- 添加 API 版本前缀（如 `/api/v1/`）
- 向后兼容旧版本
- 废弃通知机制

## 限流和配额（规划中）

未来版本将实现：
- 请求速率限制
- 并发连接限制
- 每日配额限制
- 图片上传大小限制

## 安全建议

1. **生产环境**
   - 启用 HTTPS
   - 添加身份认证
   - 限制 CORS 来源
   - 实施请求限流

2. **数据验证**
   - 始终验证用户输入
   - 检查文件类型和大小
   - 防止路径遍历攻击

3. **错误处理**
   - 不暴露敏感信息
   - 记录详细日志
   - 提供用户友好的错误消息
