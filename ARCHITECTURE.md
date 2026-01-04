# CommentCraft Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Browser                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    Vue.js Frontend                        │   │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐         │   │
│  │  │ SessionList│  │SessionDetail│ │ UsageGuide │         │   │
│  │  │   View     │  │    View     │  │   View     │         │   │
│  │  └────────────┘  └────────────┘  └────────────┘         │   │
│  │         │                │               │                │   │
│  │         └────────────────┴───────────────┘                │   │
│  │                      │                                     │   │
│  │         ┌────────────▼───────────┐                        │   │
│  │         │     Vue Router         │                        │   │
│  │         └────────────┬───────────┘                        │   │
│  │                      │                                     │   │
│  │         ┌────────────▼───────────┐                        │   │
│  │         │    Vuex Store          │                        │   │
│  │         │  (State Management)    │                        │   │
│  │         └────────────┬───────────┘                        │   │
│  │                      │                                     │   │
│  │         ┌────────────▼───────────┐                        │   │
│  │         │    Axios API Client    │                        │   │
│  │         └────────────┬───────────┘                        │   │
│  └──────────────────────┼────────────────────────────────────┘   │
└─────────────────────────┼──────────────────────────────────────┘
                          │
                   HTTP/REST API
                          │
┌─────────────────────────▼──────────────────────────────────────┐
│                   FastAPI Backend                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                     main.py                               │  │
│  │  ┌──────────────────────────────────────────────────┐    │  │
│  │  │  Static File Server (serves dist/)              │    │  │
│  │  └──────────────────────────────────────────────────┘    │  │
│  │  ┌──────────────────────────────────────────────────┐    │  │
│  │  │  CORS Middleware                                │    │  │
│  │  └──────────────────────────────────────────────────┘    │  │
│  │  ┌──────────────────────────────────────────────────┐    │  │
│  │  │  Exception Handler                              │    │  │
│  │  └──────────────────────────────────────────────────┘    │  │
│  └────────────────────────┬─────────────────────────────────┘  │
│                            │                                     │
│  ┌────────────────────────▼─────────────────────────────────┐  │
│  │                   API Routes                             │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │  │
│  │  │   Sessions   │  │   Comments   │  │    Guide     │  │  │
│  │  │   CRUD       │  │  Generation  │  │   Content    │  │  │
│  │  └──────┬───────┘  └──────┬───────┘  └──────────────┘  │  │
│  └─────────┼──────────────────┼───────────────────────────────┘
│            │                  │                                 │
│  ┌─────────▼─────────┐  ┌────▼──────────┐                     │
│  │  SessionManager   │  │  Strategies   │                     │
│  │  ┌─────────────┐  │  │  ┌──────────┐ │                     │
│  │  │ File-based  │  │  │  │ Dianping │ │                     │
│  │  │  Storage    │  │  │  ├──────────┤ │                     │
│  │  │             │  │  │  │  Ctrip   │ │                     │
│  │  │ - session.  │  │  │  ├──────────┤ │                     │
│  │  │   json      │  │  │  │ JD/Taobao│ │                     │
│  │  │ - images/   │  │  │  └──────────┘ │                     │
│  │  └─────────────┘  │  └───────────────┘                     │
│  └───────────────────┘                                         │
│            │                                                    │
│  ┌─────────▼──────────────────────────────┐                   │
│  │     BedrockService                     │                   │
│  │  ┌──────────────────────────────────┐  │                   │
│  │  │  AWS SDK (boto3)                 │  │                   │
│  │  │  - Model: Claude 3.5 Sonnet      │  │                   │
│  │  │  - Multimodal input processing   │  │                   │
│  │  │  - Base64 image encoding         │  │                   │
│  │  └──────────────────────────────────┘  │                   │
│  └────────────────┬────────────────────────┘                   │
└───────────────────┼──────────────────────────────────────────┘
                    │
              AWS API Call
                    │
┌───────────────────▼──────────────────────────────────────────┐
│                    AWS Bedrock                                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │     Anthropic Claude 3.5 Sonnet v2                     │  │
│  │  - Text generation                                     │  │
│  │  - Image understanding                                 │  │
│  │  - Platform-specific prompts                          │  │
│  └────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Session Creation Flow

```
User → [Create Session Button] 
     → Frontend (SessionList.vue)
     → API Client (axios)
     → POST /api/sessions/create {platform}
     → Backend API (routes.py)
     → SessionManager.create_session()
     → File System (data/{id}/session.json)
     → Response {session_id, title, platform, ...}
     → Frontend updates state
     → Navigate to SessionDetail
```

### 2. Comment Generation Flow (First Message)

```
User → [Enter text + Upload images]
     → Frontend (SessionDetail.vue)
     → FormData {message, images[]}
     → POST /api/sessions/{id}/generate-comment
     → Backend API (routes.py)
     │
     ├→ Validate images (size, type, count)
     ├→ Save images to data/{id}/images/
     ├→ Get platform strategy
     ├→ Generate prompt
     │
     └→ BedrockService.generate_comment(prompt, images)
        └→ AWS Bedrock API
           └→ Claude 3.5 Sonnet
              │
              ├→ Process text + images
              ├→ Generate comment
              └→ Return comment text
     │
     ├→ Add user message to conversation
     ├→ Add AI comment to conversation
     ├→ Generate title (parallel)
     │  └→ BedrockService.generate_title()
     │     └→ AWS Bedrock API
     │
     └→ Update session.json
        └→ Response {comment, session_id}
           └→ Frontend updates conversation
              └→ Display comment with copy button
```

### 3. Comment Refinement Flow (Feedback)

```
User → [Enter feedback text]
     → Frontend (SessionDetail.vue)
     → FormData {message} (no images)
     → POST /api/sessions/{id}/generate-comment
     → Backend API (routes.py)
     │
     ├→ Get conversation history
     ├→ Get platform strategy
     ├→ Generate refinement prompt
     │
     └→ BedrockService.generate_comment(prompt, no images)
        └→ AWS Bedrock API
           └→ Claude 3.5 Sonnet
              │
              ├→ Process feedback + history
              ├→ Refine comment
              └→ Return improved comment
     │
     ├→ Add feedback to conversation
     ├→ Add refined comment to conversation
     │
     └→ Update session.json
        └→ Response {comment, session_id}
           └→ Frontend updates conversation
              └→ Display refined comment
```

## Component Hierarchy

### Frontend Components

```
App.vue
 └── <router-view>
      ├── SessionList.vue
      │    ├── Header
      │    ├── Action Buttons
      │    │    ├── Create New Session
      │    │    └── Usage Guide
      │    ├── Session Grid
      │    │    └── Session Card (repeat)
      │    │         ├── Title
      │    │         ├── Platform Tag
      │    │         ├── Metadata
      │    │         └── Delete Button
      │    └── Create Dialog
      │         └── Platform Selector
      │
      ├── SessionDetail.vue
      │    ├── Header
      │    │    ├── Back Button
      │    │    ├── Title + Platform
      │    │    └── Regenerate Title Button
      │    ├── Conversation Area
      │    │    └── Message (repeat)
      │    │         ├── User Message
      │    │         │    ├── Images Grid
      │    │         │    ├── Text
      │    │         │    └── Timestamp
      │    │         └── Assistant Message
      │    │              ├── Text
      │    │              ├── Copy Button
      │    │              └── Timestamp
      │    └── Input Area
      │         ├── Error Alert (conditional)
      │         ├── Image Upload (first message only)
      │         ├── Text Input
      │         └── Send Button
      │
      └── UsageGuide.vue
           ├── Header
           │    └── Back Button
           ├── Introduction Card
           ├── Workflow Timeline
           ├── Platform Guidelines
           │    └── Collapse Items
           │         ├── Platform Details
           │         ├── Tips List
           │         └── Example Comment
           └── General Tips Card
```

## Strategy Pattern Implementation

```
CommentStrategy (Abstract Base Class)
 ├── get_platform_name() → string
 ├── get_comment_prompt(message, history) → string
 └── get_title_prompt(message) → string

 ├── DianpingStrategy (大众点评)
 │    ├── Focus: Food, atmosphere, service
 │    ├── Tone: Casual and warm
 │    └── Length: 100-300 characters
 │
 ├── CtripTravelStrategy (携程旅游)
 │    ├── Focus: Attractions, experience, info
 │    ├── Tone: Detailed and guide-like
 │    └── Length: 150-400 characters
 │
 └── JDTaobaoStrategy (京东淘宝)
      ├── Focus: Quality, logistics, value
      ├── Tone: Objective and detailed
      └── Length: 50-200 characters

get_strategy(platform: string) → CommentStrategy
```

## File Storage Structure

```
data/
 ├── 1/                         (Session ID)
 │    ├── session.json         (Metadata + Conversation)
 │    │    {
 │    │      "session_id": 1,
 │    │      "title": "...",
 │    │      "platform": "...",
 │    │      "created_at": "...",
 │    │      "last_modified": "...",
 │    │      "conversation": [...]
 │    │    }
 │    │
 │    └── images/              (Uploaded Images)
 │         ├── image_0_abc123.jpg
 │         ├── image_1_def456.png
 │         └── image_2_ghi789.webp
 │
 ├── 2/
 │    ├── session.json
 │    └── images/
 │
 └── 3/
      ├── session.json
      └── images/
```

## State Management (Vuex)

```
Store
 ├── State
 │    ├── sessions: []          (Session list)
 │    ├── currentSession: null  (Active session)
 │    └── loading: false        (Loading state)
 │
 ├── Mutations (Synchronous)
 │    ├── SET_SESSIONS(sessions)
 │    ├── SET_CURRENT_SESSION(session)
 │    ├── SET_LOADING(loading)
 │    ├── ADD_MESSAGE(message)
 │    └── UPDATE_SESSION_TITLE(sessionId, title)
 │
 ├── Actions (Asynchronous)
 │    ├── setSessions(sessions)
 │    ├── setCurrentSession(session)
 │    ├── setLoading(loading)
 │    ├── addMessage(message)
 │    └── updateSessionTitle({sessionId, title})
 │
 └── Getters
      ├── sessions → state.sessions
      ├── currentSession → state.currentSession
      └── loading → state.loading
```

## AWS Integration

```
Backend
 └── BedrockService
      │
      ├── __init__(region="us-east-1")
      │    └── boto3.client('bedrock-runtime')
      │
      ├── generate_comment(prompt, images)
      │    ├── Prepare image content (base64 encoding)
      │    ├── Build request body
      │    │    ├── anthropic_version: "bedrock-2023-05-31"
      │    │    ├── max_tokens: 2048
      │    │    ├── temperature: 0.7
      │    │    └── messages: [{role, content}]
      │    ├── Call client.invoke_model()
      │    └── Parse and return response
      │
      └── generate_title(prompt, images)
           ├── Prepare image content
           ├── Build request body
           │    ├── max_tokens: 100
           │    ├── temperature: 0.5
           │    └── messages: [{role, content}]
           ├── Call client.invoke_model()
           ├── Parse response
           ├── Clean and limit title (30 chars)
           └── Return title or fallback

AWS Credentials (Priority Order)
 1. IAM Role (EC2/ECS)
 2. Environment Variables
 3. AWS CLI Configuration
```

## Error Handling Flow

```
Error Occurs
 │
 ├→ Client Error (4xx)
 │   ├── 400 Bad Request
 │   │    ├── Invalid platform
 │   │    ├── Invalid file type
 │   │    ├── File too large
 │   │    ├── Too many images
 │   │    └── Images in feedback
 │   │
 │   └── 404 Not Found
 │        └── Session not found
 │
 ├→ Server Error (5xx)
 │   └── 500 Internal Server Error
 │        ├── AWS Bedrock error
 │        ├── File system error
 │        └── Unexpected error
 │
 ├→ Network Error
 │   ├── Connection refused
 │   ├── Timeout
 │   └── DNS failure
 │
 └→ Business Logic Error
      ├── Title generation failure
      ├── Invalid conversation state
      └── Missing required data

Error Response Format
{
  "error": "Error type",
  "detail": "Detailed message"
}

Frontend Handling
 ├→ Display error message
 ├→ Show retry button
 ├→ Log to console
 └→ Preserve user input
```

## Deployment Architecture

```
Production Deployment Options

Option 1: Traditional Server
┌─────────────────────────────┐
│      Internet               │
└──────────┬──────────────────┘
           │
    ┌──────▼──────┐
    │   Nginx     │ (Port 80/443)
    │  (Reverse   │
    │   Proxy)    │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │  Uvicorn    │ (Port 8000)
    │  (FastAPI)  │
    └──────┬──────┘
           │
    ┌──────▼──────┐
    │ File System │
    │   (data/)   │
    └─────────────┘

Option 2: Docker
┌─────────────────────────────┐
│      Internet               │
└──────────┬──────────────────┘
           │
    ┌──────▼──────────┐
    │ Docker Container│
    │  ┌───────────┐  │
    │  │  FastAPI  │  │ (Port 8000)
    │  └─────┬─────┘  │
    │        │        │
    │  ┌─────▼─────┐  │
    │  │  Volume   │  │
    │  │  (data/)  │  │
    │  └───────────┘  │
    └─────────────────┘

Option 3: AWS ECS/Fargate
┌─────────────────────────────┐
│      Internet               │
└──────────┬──────────────────┘
           │
    ┌──────▼──────────┐
    │   ALB/NLB       │
    └──────┬──────────┘
           │
    ┌──────▼──────────┐
    │  ECS Service    │
    │  ┌───────────┐  │
    │  │   Task    │  │
    │  │ (FastAPI) │  │
    │  └─────┬─────┘  │
    │        │        │
    │  ┌─────▼─────┐  │
    │  │    EFS    │  │
    │  │  (data/)  │  │
    │  └───────────┘  │
    └─────────────────┘
```

## Logging Architecture

```
Application Events
 │
 ├→ Logger Configuration (utils/logging_config.py)
 │   ├── Level: INFO
 │   ├── Format: %(asctime)s - %(name)s - %(levelname)s - %(message)s
 │   └── Output: stdout
 │
 ├→ Module Loggers
 │   ├── services (INFO)
 │   ├── api (INFO)
 │   ├── strategies (INFO)
 │   ├── boto3 (WARNING)
 │   └── botocore (WARNING)
 │
 └→ Log Events
      ├── Session operations
      │    ├── Created session {id}
      │    ├── Retrieved session {id}
      │    ├── Updated session {id}
      │    └── Deleted session {id}
      │
      ├── Image operations
      │    └── Saved image {filename} for session {id}
      │
      ├── AI generation
      │    ├── Sending request to Bedrock
      │    ├── Successfully generated comment
      │    └── Generated title: {title}
      │
      └── Errors
           ├── Failed to {action}: {error}
           ├── AWS Bedrock error: {message}
           └── Session {id} not found
```

## Security Model

```
Security Layers

1. Input Validation
   ├── File size check (< 5MB)
   ├── File type check (JPG, PNG, GIF, WebP)
   ├── File count check (< 20)
   ├── Platform validation
   └── Session ID validation

2. AWS Authentication
   ├── IAM Role (preferred)
   ├── Environment Variables
   └── No hardcoded credentials

3. API Security
   ├── CORS configuration
   ├── Input sanitization
   └── Error message filtering

4. File Storage
   ├── Unique filenames (MD5 hash)
   ├── Organized by session
   └── No path traversal

5. Future Enhancements
   ├── Authentication (JWT/OAuth)
   ├── Rate limiting
   ├── API keys
   └── HTTPS enforcement
```

---

This architecture provides a clear, scalable, and maintainable foundation for the CommentCraft application with room for future enhancements.
