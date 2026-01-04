# CommentCraft - Quick Reference Guide

## Quick Start Commands

```bash
# Setup (first time)
./setup.sh

# Start application (production mode)
./start.sh

# Development mode
# Terminal 1:
cd backend && python3 main.py

# Terminal 2:
cd frontend && npm run dev

# Build frontend
cd frontend && npm run build

# Docker
docker-compose up -d
```

## Project URLs

| Service | URL | Description |
|---------|-----|-------------|
| Production | http://localhost:8000 | Full application |
| Dev Frontend | http://localhost:5173 | Vite dev server |
| API Docs | http://localhost:8000/docs | Swagger UI |
| ReDoc | http://localhost:8000/redoc | Alternative API docs |

## API Endpoints Quick Reference

```bash
# Create session
POST /api/sessions/create
Body: {"platform": "大众点评"}

# List sessions
GET /api/sessions/list

# Get session
GET /api/sessions/{id}

# Delete session
DELETE /api/sessions/{id}

# Generate title
POST /api/sessions/{id}/generate-title

# Generate comment
POST /api/sessions/{id}/generate-comment
Form: message=text, images=file[]

# Get guide
GET /api/guide
```

## File Locations

| Item | Location |
|------|----------|
| Backend entry | `backend/main.py` |
| API routes | `backend/api/routes.py` |
| Session manager | `backend/services/session_manager.py` |
| Bedrock service | `backend/services/bedrock_service.py` |
| Strategies | `backend/strategies/comment_strategy.py` |
| Frontend entry | `frontend/src/main.js` |
| Session list | `frontend/src/views/SessionList.vue` |
| Session detail | `frontend/src/views/SessionDetail.vue` |
| Data storage | `data/{session_id}/` |
| Built frontend | `dist/` |

## Environment Variables

```bash
# AWS Configuration
export AWS_DEFAULT_REGION=us-east-1
export AWS_ACCESS_KEY_ID=your_key_id
export AWS_SECRET_ACCESS_KEY=your_secret_key

# Or use .env file (copy from .env.example)
cp .env.example .env
# Edit .env with your values
```

## Common Tasks

### Add a New Platform

1. **Backend**: Edit `backend/strategies/comment_strategy.py`
   ```python
   class NewPlatformStrategy(CommentStrategy):
       def get_platform_name(self) -> str:
           return "新平台"
       
       def get_comment_prompt(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
           # Implement prompt logic
           pass
       
       def get_title_prompt(self, user_message: str) -> str:
           # Implement title prompt
           pass
   
   # Add to factory function
   def get_strategy(platform: str) -> CommentStrategy:
       strategies = {
           # ... existing platforms
           "新平台": NewPlatformStrategy(),
       }
       # ...
   ```

2. **Frontend**: Edit `frontend/src/views/SessionList.vue`
   ```vue
   <el-option label="新平台 (New Platform)" value="新平台" />
   ```

3. **Guide**: Update `backend/api/routes.py` in `get_guide()` function

### Change AWS Region

Edit `backend/services/bedrock_service.py`:
```python
def __init__(self, region_name: str = "us-west-2"):  # Change default
```

### Add New API Endpoint

1. Add route in `backend/api/routes.py`:
   ```python
   @router.get("/new-endpoint")
   async def new_endpoint():
       # Implementation
       return {"message": "success"}
   ```

2. Add API client method in `frontend/src/api/index.js`:
   ```javascript
   newEndpoint() {
     return api.get('/new-endpoint')
   }
   ```

3. Use in component:
   ```javascript
   import api from '@/api'
   
   const result = await api.newEndpoint()
   ```

### Modify Comment Length

Edit strategy in `backend/strategies/comment_strategy.py`:
```python
def get_comment_prompt(self, user_message: str, conversation_history: List[Dict[str, Any]]) -> str:
    return f"""...
    - Length should be 200-500 characters  # Change this
    ..."""
```

### Change Upload Limits

Edit `backend/api/routes.py`:
```python
MAX_IMAGES = 30  # Change from 20
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # Change from 5MB to 10MB
```

## Troubleshooting

### Issue: Port 8000 already in use
```bash
# Find process
lsof -i :8000
# Kill process
kill -9 <PID>
```

### Issue: Module not found
```bash
cd backend
pip3 install -r requirements.txt
```

### Issue: npm install fails
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Issue: AWS credentials not working
```bash
# Test credentials
aws sts get-caller-identity

# Check Bedrock access
aws bedrock list-foundation-models --region us-east-1
```

### Issue: Frontend not loading
```bash
# Rebuild
cd frontend
npm run build

# Check dist exists
ls -la ../dist
```

### Issue: Images not displaying
```bash
# Check permissions
chmod 755 data/
chmod 644 data/*/session.json
chmod 644 data/*/images/*
```

## Code Patterns

### Backend: Add New Service

```python
# backend/services/new_service.py
import logging

logger = logging.getLogger(__name__)

class NewService:
    def __init__(self):
        logger.info("NewService initialized")
    
    def do_something(self, param):
        try:
            # Implementation
            logger.info(f"Did something with {param}")
            return result
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            raise
```

### Frontend: Add New View

```vue
<!-- frontend/src/views/NewView.vue -->
<template>
  <div class="new-view">
    <el-card>
      <h2>{{ title }}</h2>
      <p>{{ content }}</p>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import api from '@/api'

export default {
  name: 'NewView',
  setup() {
    const title = ref('')
    const content = ref('')
    
    const loadData = async () => {
      try {
        const response = await api.getData()
        title.value = response.data.title
        content.value = response.data.content
      } catch (error) {
        console.error('Error loading data:', error)
      }
    }
    
    onMounted(() => {
      loadData()
    })
    
    return {
      title,
      content
    }
  }
}
</script>

<style scoped>
.new-view {
  padding: 20px;
}
</style>
```

### Frontend: Add to Router

```javascript
// frontend/src/router/index.js
import NewView from '@/views/NewView.vue'

const routes = [
  // ... existing routes
  {
    path: '/new',
    name: 'NewView',
    component: NewView
  }
]
```

## Testing Shortcuts

### Quick API Test
```bash
# Create session
curl -X POST http://localhost:8000/api/sessions/create \
  -H "Content-Type: application/json" \
  -d '{"platform":"大众点评"}'

# List sessions
curl http://localhost:8000/api/sessions/list

# Get session
curl http://localhost:8000/api/sessions/1

# Generate comment
curl -X POST http://localhost:8000/api/sessions/1/generate-comment \
  -F "message=测试评论" \
  -F "images=@test.jpg"
```

### Check Logs
```bash
# Development
# Backend logs appear in terminal

# Production (systemd)
sudo journalctl -u commentcraft -f

# Docker
docker logs -f commentcraft
```

### Monitor AWS Usage
```bash
# AWS CLI
aws ce get-cost-and-usage \
  --time-period Start=2024-01-01,End=2024-01-31 \
  --granularity MONTHLY \
  --metrics BlendedCost \
  --filter file://filter.json

# Or check AWS Console → Cost Explorer
```

## Performance Tips

1. **Backend**
   - Use multiple Uvicorn workers: `uvicorn main:app --workers 4`
   - Or use Gunicorn: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app`

2. **Frontend**
   - Build with: `npm run build` (optimized production build)
   - Use CDN for Element Plus in production

3. **AWS**
   - Choose region closest to users
   - Monitor Bedrock throttling limits
   - Use appropriate model (Sonnet vs Haiku for speed/cost trade-off)

4. **File Storage**
   - Clean up old sessions periodically
   - Consider moving to S3 for scale
   - Implement image compression

## Git Workflow

```bash
# Setup
git init
git add .
git commit -m "Initial commit"
git remote add origin <repo-url>
git push -u origin main

# Daily workflow
git add .
git commit -m "Description of changes"
git push

# Create feature branch
git checkout -b feature/new-feature
# ... make changes
git add .
git commit -m "Add new feature"
git push -u origin feature/new-feature
```

## Deployment Checklist

- [ ] Update dependencies: `pip install -U -r requirements.txt` and `npm update`
- [ ] Run tests (when available)
- [ ] Build frontend: `npm run build`
- [ ] Set environment variables
- [ ] Configure AWS credentials
- [ ] Test AWS Bedrock access
- [ ] Set up SSL/TLS (production)
- [ ] Configure firewall
- [ ] Set up monitoring
- [ ] Configure backups for data/
- [ ] Update documentation
- [ ] Test in production environment

## Useful VS Code Extensions

- Python (ms-python.python)
- Pylance (ms-python.vscode-pylance)
- Volar (Vue.volar)
- ESLint (dbaeumer.vscode-eslint)
- Prettier (esbenp.prettier-vscode)
- REST Client (humao.rest-client)

## Keyboard Shortcuts (Development)

### Backend (Terminal)
- `Ctrl+C` - Stop server
- `Ctrl+Z` - Suspend (use `fg` to resume)

### Frontend (Browser)
- `Ctrl+Shift+I` - Open DevTools
- `Ctrl+Shift+C` - Inspect element
- `Ctrl+R` - Reload
- `Ctrl+Shift+R` - Hard reload

### Vite Dev Server
- Hot Module Replacement (HMR) automatic
- Press `r` to restart server
- Press `u` to show server URL
- Press `o` to open in browser
- Press `q` to quit

## Documentation Files

| File | Purpose |
|------|---------|
| README.md | Project overview and setup |
| API.md | Complete API documentation |
| DEPLOYMENT.md | Deployment instructions |
| TESTING.md | Testing procedures |
| ARCHITECTURE.md | System architecture |
| PROJECT_SUMMARY.md | Project summary |
| QUICK_REFERENCE.md | This file - quick reference |

## Support Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Vue.js Docs**: https://vuejs.org/
- **Element Plus**: https://element-plus.org/
- **AWS Bedrock**: https://docs.aws.amazon.com/bedrock/
- **Claude API**: https://docs.anthropic.com/

## Contact & Issues

For issues or questions:
1. Check application logs
2. Review documentation
3. Test AWS credentials and permissions
4. Check GitHub issues (if repository exists)

---

**Last Updated**: 2024-01-04
**Version**: 1.0.0
