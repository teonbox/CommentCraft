# CommentCraft

AI-powered tool to generate platform-specific comments from images and descriptions using AWS Bedrock Claude 4.5 Sonnet.

## Features

- **Multi-Platform Support**: Generate comments optimized for:
  - 大众点评 (Dianping) - Restaurant reviews
  - 携程旅游 (Ctrip Travel) - Travel reviews
  - 京东淘宝 (JD/Taobao) - Product reviews

- **AI-Powered Generation**: Uses AWS Bedrock Claude 4.5 Sonnet for intelligent comment generation
- **Multimodal Input**: Upload up to 20 images along with text descriptions
- **Iterative Refinement**: Provide feedback to refine generated comments
- **Session Management**: Persistent sessions with conversation history
- **Responsive UI**: Works seamlessly on desktop and mobile devices

## Prerequisites

- Python 3.8+
- Node.js 16+
- AWS Account with Bedrock access
- AWS credentials configured (IAM role or environment variables)

## Installation

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

### Frontend Setup

```bash
cd frontend
npm install
```

## Configuration

### AWS Credentials

The application uses AWS Bedrock for AI generation. Configure your AWS credentials using one of these methods:

1. **IAM Role** (recommended for EC2/ECS)
2. **Environment Variables**:
   ```bash
   export AWS_ACCESS_KEY_ID=your_key_id
   export AWS_SECRET_ACCESS_KEY=your_secret_key
   export AWS_DEFAULT_REGION=us-east-1
   ```
3. **AWS CLI Configuration**: `aws configure`

### AWS Bedrock Model Access

Ensure you have access to the Claude 3.5 Sonnet model in AWS Bedrock:
- Model ID: `anthropic.claude-3-5-sonnet-20241022-v2:0`
- Region: `us-east-1` (default, configurable in `backend/services/bedrock_service.py`)

## Running the Application

### Development Mode

#### Start Backend (Terminal 1):
```bash
cd backend
python main.py
```
The backend will run on `http://localhost:8000`

#### Start Frontend (Terminal 2):
```bash
cd frontend
npm run dev
```
The frontend will run on `http://localhost:5173`

### Production Mode

#### Build Frontend:
```bash
cd frontend
npm run build
```

#### Start Backend (serves both API and frontend):
```bash
cd backend
python main.py
```

Access the application at `http://localhost:8000`

## Project Structure

```
CommentCraft/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── api/
│   │   └── routes.py          # API endpoints
│   ├── services/
│   │   ├── session_manager.py # File-based session storage
│   │   └── bedrock_service.py # AWS Bedrock integration
│   ├── strategies/
│   │   └── comment_strategy.py # Platform-specific strategies
│   ├── models/
│   │   └── schemas.py         # Pydantic models
│   └── utils/
│       └── logging_config.py  # Logging configuration
├── frontend/
│   ├── src/
│   │   ├── views/             # Vue components
│   │   ├── router/            # Vue Router
│   │   ├── store/             # Vuex store
│   │   ├── api/               # API client
│   │   └── App.vue            # Root component
│   ├── package.json
│   └── vite.config.js
├── data/                       # Session storage (created automatically)
└── dist/                       # Built frontend (created by npm build)
```

## API Endpoints

- `POST /api/sessions/create` - Create new session
- `GET /api/sessions/list` - List all sessions
- `GET /api/sessions/{id}` - Get session details
- `DELETE /api/sessions/{id}` - Delete session
- `POST /api/sessions/{id}/generate-title` - Generate/regenerate title
- `POST /api/sessions/{id}/generate-comment` - Generate comment
- `GET /api/guide` - Get usage guide

## Usage

1. **Create a Session**: Choose your target platform (Dianping, Ctrip, or JD/Taobao)
2. **Describe Your Experience**: Write a detailed description and upload relevant images
3. **Generate Comment**: AI will create a platform-specific comment
4. **Refine**: Provide feedback to improve the comment
5. **Copy & Use**: Copy the final comment to use on your target platform

## Performance

- Comment generation: < 10 seconds
- Title generation: < 5 seconds
- Supports at least 10 concurrent sessions

## Limitations

- First message: Text + up to 20 images (max 5MB each)
- Feedback rounds: Text only (no new images)
- Supported image formats: JPG, JPEG, PNG, GIF, WebP
- Sessions are stored permanently until manually deleted

## License

This project is for educational and personal use.
