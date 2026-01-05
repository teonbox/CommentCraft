# CommentCraft - Quick Start Guide

## 🚀 Prerequisites

- Python 3.9+
- Node.js 16+
- AWS Account with Bedrock access (for AI features)

## 📦 Installation

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials (choose one method)
# Method 1: Environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-west-2

# Method 2: AWS CLI
aws configure

# Start the backend server
python main.py
```

Backend will be available at: `http://localhost:8000`

### Frontend Setup (Development)

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

### Frontend Build (Production)

```bash
cd frontend

# Build for production
npm run build

# The backend will automatically serve the built frontend from dist/
```

## 🔑 Default Users

- **Regular User**: `test` / `test`
- **Administrator**: `admin` / `admin`

⚠️ **Important**: Change these passwords in production!

## 📖 Quick Usage

1. **Login** with default credentials
2. **Create a Session** by selecting a platform
3. **Upload images** (optional, max 20)
4. **Enter description** and select comment type
5. **Generate comment** - AI will create the content
6. **Optimize** through multiple rounds of feedback
7. **Copy** the generated comment

## 🔧 Configuration

Edit `backend/config.yaml` to customize:

- Server port
- Session expiry time
- Upload limits
- AWS Bedrock model
- Logging settings

## 📚 Documentation

- [Product Documentation](doc/product.md) - Features and requirements
- [API Documentation](doc/api.md) - Complete API reference
- [Architecture](doc/architecture.md) - Technical design
- [Deployment Guide](doc/deployment.md) - Production deployment
- [Development Guide](doc/development.md) - Developer handbook

## 🧪 Testing

```bash
cd backend

# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_auth.py -v
```

## 🌐 API Documentation

Once the backend is running, visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📊 Project Structure

```
CommentCraft/
├── backend/          # Python FastAPI backend
│   ├── app/         # Application code
│   ├── tests/       # Unit tests
│   └── main.py      # Entry point
├── frontend/        # Vue.js frontend
│   └── src/         # Source code
├── doc/            # Documentation
└── data/           # Runtime data (created automatically)
```

## 💡 Common Tasks

### Add a New User (Admin)
1. Login as admin
2. Go to "管理功能" → "用户管理"
3. Click "创建用户"
4. Fill in details and submit

### Edit Prompt Templates (Admin)
1. Login as admin
2. Go to "管理功能" → "提示词管理"
3. Select platform and type
4. Edit content and save

### Clean Up Old Sessions
1. Click on user menu
2. Select "清理过期Session"
3. Sessions older than 7 days will be removed

## 🔍 Troubleshooting

### Backend won't start
- Check Python version: `python --version`
- Verify dependencies: `pip list`
- Check port availability: `lsof -i :8000`

### Frontend won't build
- Clear cache: `npm cache clean --force`
- Reinstall: `rm -rf node_modules && npm install`

### AI generation fails
- Verify AWS credentials are configured
- Check Bedrock service is enabled in AWS
- Ensure model access is granted

### Database errors
- Delete `data/commentcraft.db` to reset
- Backend will recreate on next start

## 📞 Support

For issues and questions, please refer to:
- [Architecture Documentation](doc/architecture.md)
- [Development Guide](doc/development.md)
- [Test Cases](doc/testcase/)

## 🎉 You're Ready!

The application is now ready to use. Login with default credentials and start generating comments!
