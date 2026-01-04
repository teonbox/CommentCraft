# CommentCraft API Documentation

## Base URL

```
http://localhost:8000/api
```

## Interactive Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoints

### 1. Create Session

Create a new comment generation session.

**Endpoint:** `POST /api/sessions/create`

**Request Body:**
```json
{
  "platform": "大众点评"
}
```

**Valid Platforms:**
- `大众点评` (Dianping - Restaurant reviews)
- `携程旅游` (Ctrip Travel - Travel reviews)
- `京东淘宝` (JD/Taobao - Product reviews)

**Response:** `200 OK`
```json
{
  "session_id": 1,
  "title": "新评论 - 大众点评 - 2024-01-04 12:00",
  "platform": "大众点评",
  "created_at": "2024-01-04T12:00:00.000Z",
  "last_modified": "2024-01-04T12:00:00.000Z",
  "conversation": []
}
```

**Error Responses:**
- `400 Bad Request`: Invalid platform
- `500 Internal Server Error`: Server error

---

### 2. List Sessions

Get a list of all sessions, ordered by last modified time (descending).

**Endpoint:** `GET /api/sessions/list`

**Response:** `200 OK`
```json
{
  "sessions": [
    {
      "session_id": 2,
      "title": "美味的川菜体验",
      "platform": "大众点评",
      "created_at": "2024-01-04T12:00:00.000Z",
      "last_modified": "2024-01-04T12:30:00.000Z"
    },
    {
      "session_id": 1,
      "title": "杭州西湖游记",
      "platform": "携程旅游",
      "created_at": "2024-01-03T10:00:00.000Z",
      "last_modified": "2024-01-03T11:00:00.000Z"
    }
  ]
}
```

---

### 3. Get Session Details

Get detailed information about a specific session including full conversation history.

**Endpoint:** `GET /api/sessions/{session_id}`

**Path Parameters:**
- `session_id` (integer): The session ID

**Response:** `200 OK`
```json
{
  "session_id": 1,
  "title": "美味的川菜体验",
  "platform": "大众点评",
  "created_at": "2024-01-04T12:00:00.000Z",
  "last_modified": "2024-01-04T12:30:00.000Z",
  "conversation": [
    {
      "role": "user",
      "content": "这家川菜馆的麻婆豆腐特别好吃...",
      "images": ["images/image_0_abc123.jpg"],
      "timestamp": "2024-01-04T12:00:00.000Z"
    },
    {
      "role": "assistant",
      "content": "这家川菜馆的麻婆豆腐真是一绝！麻辣鲜香，豆腐嫩滑...",
      "timestamp": "2024-01-04T12:00:30.000Z"
    }
  ]
}
```

**Error Responses:**
- `404 Not Found`: Session not found
- `500 Internal Server Error`: Server error

---

### 4. Delete Session

Delete a session and all its associated data (including images).

**Endpoint:** `DELETE /api/sessions/{session_id}`

**Path Parameters:**
- `session_id` (integer): The session ID

**Response:** `200 OK`
```json
{
  "message": "Session 1 deleted successfully"
}
```

**Error Responses:**
- `404 Not Found`: Session not found
- `500 Internal Server Error`: Server error

---

### 5. Generate Title

Generate or regenerate a session title based on the conversation history.

**Endpoint:** `POST /api/sessions/{session_id}/generate-title`

**Path Parameters:**
- `session_id` (integer): The session ID

**Response:** `200 OK`
```json
{
  "title": "美味的川菜体验"
}
```

**Notes:**
- Requires at least one user message in the conversation
- Uses the first user message and images to generate the title
- Title is limited to 30 characters

**Error Responses:**
- `404 Not Found`: Session not found
- `400 Bad Request`: No conversation history
- `500 Internal Server Error`: Server error

---

### 6. Generate Comment

Generate a platform-specific comment with optional image uploads.

**Endpoint:** `POST /api/sessions/{session_id}/generate-comment`

**Path Parameters:**
- `session_id` (integer): The session ID

**Request:** `multipart/form-data`

**Form Fields:**
- `message` (string, required): User's description or feedback
- `images` (file[], optional): Image files (max 20, only for first message)

**Image Requirements:**
- **Formats**: JPG, JPEG, PNG, GIF, WebP
- **Max Size**: 5MB per image
- **Max Count**: 20 images total
- **Upload Timing**: Only allowed in the first message (not in feedback rounds)

**Example Request (curl):**

First message with images:
```bash
curl -X POST "http://localhost:8000/api/sessions/1/generate-comment" \
  -F "message=这家餐厅的麻婆豆腐很好吃，环境也不错" \
  -F "images=@photo1.jpg" \
  -F "images=@photo2.jpg"
```

Feedback message (no images):
```bash
curl -X POST "http://localhost:8000/api/sessions/1/generate-comment" \
  -F "message=请加入更多关于服务的描述"
```

**Response:** `200 OK`
```json
{
  "comment": "这家川菜馆的麻婆豆腐真是一绝！麻辣鲜香，豆腐嫩滑入味，花椒的麻味恰到好处。环境很有特色，装修古色古香，适合朋友聚餐。服务员态度热情，上菜速度快。人均80元左右，性价比很高。强烈推荐他们家的水煮鱼和夫妻肺片！",
  "session_id": 1
}
```

**Notes:**
- First message: Generates a new comment based on description and images
- Feedback rounds: Refines the previous comment based on user feedback
- Automatically generates title on first message
- Updates conversation history with both user message and AI response

**Error Responses:**
- `404 Not Found`: Session not found
- `400 Bad Request`: 
  - Invalid file type
  - File size exceeds limit
  - Too many images
  - Images uploaded in feedback round
- `500 Internal Server Error`: Server error or AI generation failure

---

### 7. Get Usage Guide

Get comprehensive usage guide with platform-specific tips and examples.

**Endpoint:** `GET /api/guide`

**Response:** `200 OK`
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
        "..."
      ],
      "example": "这家店的小龙虾真的太赞了！..."
    },
    {
      "name": "携程旅游 (Ctrip Travel)",
      "...": "..."
    },
    {
      "name": "京东淘宝 (JD/Taobao)",
      "...": "..."
    }
  ],
  "workflow": [
    "1. Create a new session and select the target platform",
    "2. In the first message, provide your description and upload relevant images (up to 20)",
    "..."
  ],
  "tips": [
    "Be specific and detailed in your descriptions",
    "Upload clear, relevant images for better results",
    "..."
  ]
}
```

---

## Data Models

### Session Metadata
```typescript
{
  session_id: number;
  title: string;
  platform: string;
  created_at: string; // ISO 8601 format
  last_modified: string; // ISO 8601 format
}
```

### Session Detail
```typescript
{
  session_id: number;
  title: string;
  platform: string;
  created_at: string;
  last_modified: string;
  conversation: Message[];
}
```

### Message
```typescript
{
  role: "user" | "assistant";
  content: string;
  images?: string[]; // Relative paths to images
  timestamp: string; // ISO 8601 format
}
```

---

## Error Handling

All errors follow this format:

```json
{
  "error": "Error type",
  "detail": "Detailed error message"
}
```

### Common Error Codes

- **400 Bad Request**: Invalid input or request format
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server-side error

### Retry Strategy

For 500 errors during comment generation:
1. Check AWS credentials and Bedrock access
2. Verify network connectivity
3. Check application logs
4. Retry the request (automatic retry button in UI)

---

## Rate Limits

No explicit rate limits are enforced by default, but consider:

- AWS Bedrock has soft limits (requests per minute)
- Each comment generation takes 5-10 seconds
- Title generation takes 3-5 seconds

For production, consider implementing rate limiting middleware.

---

## WebSocket Support

Not currently supported. All operations are REST-based.

---

## Authentication

No authentication is currently implemented. For production:

1. Add API key authentication
2. Use OAuth 2.0 / JWT tokens
3. Integrate with existing auth system

---

## CORS

CORS is enabled for all origins by default in development. For production:

1. Restrict to specific domains
2. Configure allowed methods and headers
3. Set appropriate credentials policy

Edit `backend/main.py` to configure CORS:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Restrict origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Client Examples

### JavaScript (Fetch API)

```javascript
// Create session
const response = await fetch('http://localhost:8000/api/sessions/create', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ platform: '大众点评' })
});
const session = await response.json();

// Generate comment with images
const formData = new FormData();
formData.append('message', '餐厅描述...');
formData.append('images', file1);
formData.append('images', file2);

const commentResponse = await fetch(
  `http://localhost:8000/api/sessions/${session.session_id}/generate-comment`,
  {
    method: 'POST',
    body: formData
  }
);
const result = await commentResponse.json();
```

### Python (requests)

```python
import requests

# Create session
response = requests.post(
    'http://localhost:8000/api/sessions/create',
    json={'platform': '大众点评'}
)
session = response.json()

# Generate comment with images
files = [
    ('images', open('photo1.jpg', 'rb')),
    ('images', open('photo2.jpg', 'rb'))
]
data = {'message': '餐厅描述...'}

response = requests.post(
    f'http://localhost:8000/api/sessions/{session["session_id"]}/generate-comment',
    files=files,
    data=data
)
result = response.json()
```

### cURL

```bash
# Create session
curl -X POST http://localhost:8000/api/sessions/create \
  -H "Content-Type: application/json" \
  -d '{"platform":"大众点评"}'

# Generate comment
curl -X POST http://localhost:8000/api/sessions/1/generate-comment \
  -F "message=餐厅描述..." \
  -F "images=@photo1.jpg" \
  -F "images=@photo2.jpg"
```

---

## Monitoring

### Health Check

```bash
curl http://localhost:8000/api/sessions/list
```

### Metrics to Monitor

1. Request latency (especially for generate-comment endpoint)
2. Error rates (4xx, 5xx)
3. AWS Bedrock API call count and costs
4. Storage usage (data/ directory size)
5. Active sessions count

### Logging

Logs are written to stdout with this format:
```
2024-01-04 12:00:00 - module_name - LEVEL - message
```

Log levels:
- INFO: Normal operations
- WARNING: Potential issues
- ERROR: Errors that need attention

---

## Best Practices

1. **Session Management**
   - Delete old sessions periodically
   - Backup data/ directory regularly

2. **Error Handling**
   - Always check response status codes
   - Implement retry logic for network errors
   - Show user-friendly error messages

3. **Image Upload**
   - Validate images on client side before upload
   - Compress large images
   - Use appropriate formats (JPEG for photos, PNG for screenshots)

4. **Performance**
   - Cache session list when possible
   - Use pagination for large session lists (to be implemented)
   - Implement loading states during AI generation

5. **Security**
   - Never expose AWS credentials in client code
   - Sanitize user input
   - Implement rate limiting in production
   - Use HTTPS in production
