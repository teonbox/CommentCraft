# CommentCraft Deployment Guide

This guide covers deploying CommentCraft in different environments.

## Prerequisites

1. **Python 3.8+** with pip installed
2. **Node.js 16+** with npm installed
3. **AWS Account** with Bedrock access
4. **AWS Credentials** configured

## AWS Bedrock Setup

### 1. Enable Model Access

1. Log into AWS Console
2. Navigate to Amazon Bedrock
3. Go to "Model access" in the left sidebar
4. Request access to: **Anthropic Claude 3.5 Sonnet**
   - Model ID: `anthropic.claude-3-5-sonnet-20241022-v2:0`
5. Wait for approval (usually instant for most regions)

### 2. Configure AWS Credentials

Choose one of these methods:

#### Method A: IAM Role (Recommended for EC2/ECS)

Create an IAM role with this policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": "arn:aws:bedrock:*:*:model/anthropic.claude-3-5-sonnet-20241022-v2:0"
    }
  ]
}
```

Attach this role to your EC2 instance or ECS task.

#### Method B: Environment Variables

```bash
export AWS_ACCESS_KEY_ID=your_access_key_id
export AWS_SECRET_ACCESS_KEY=your_secret_access_key
export AWS_DEFAULT_REGION=us-east-1
```

#### Method C: AWS CLI Configuration

```bash
aws configure
```

## Installation

### 1. Clone/Download the Repository

```bash
cd /path/to/CommentCraft
```

### 2. Run Setup Script

```bash
./setup.sh
```

This will:
- Install Python dependencies
- Install Node.js dependencies
- Build the frontend
- Create necessary directories

### 3. Manual Setup (Alternative)

If the setup script fails:

```bash
# Backend
cd backend
pip3 install -r requirements.txt

# Frontend
cd ../frontend
npm install
npm run build

# Create data directory
cd ..
mkdir -p data
```

## Running the Application

### Production Mode (Recommended)

Start the application with the startup script:

```bash
./start.sh
```

Or manually:

```bash
cd backend
python3 main.py
```

The application will be available at:
- **Application**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Base URL**: http://localhost:8000/api

### Development Mode

For development with hot reload:

**Terminal 1 - Backend:**
```bash
cd backend
python3 main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Access:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000

## Deployment Options

### Option 1: Traditional Server (EC2, VM)

1. **Setup Server**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y  # Ubuntu/Debian
   # or
   sudo yum update -y  # CentOS/RHEL
   
   # Install Python 3.8+
   sudo apt install python3 python3-pip  # Ubuntu/Debian
   # or
   sudo yum install python3 python3-pip  # CentOS/RHEL
   
   # Install Node.js 16+
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   sudo apt install -y nodejs  # Ubuntu/Debian
   ```

2. **Deploy Application**
   ```bash
   cd /opt
   git clone <repository-url> CommentCraft
   cd CommentCraft
   ./setup.sh
   ```

3. **Create Systemd Service**
   
   Create `/etc/systemd/system/commentcraft.service`:
   
   ```ini
   [Unit]
   Description=CommentCraft API Service
   After=network.target
   
   [Service]
   Type=simple
   User=www-data
   WorkingDirectory=/opt/CommentCraft/backend
   Environment="PATH=/usr/local/bin:/usr/bin:/bin"
   Environment="AWS_DEFAULT_REGION=us-east-1"
   ExecStart=/usr/bin/python3 main.py
   Restart=always
   RestartSec=10
   
   [Install]
   WantedBy=multi-user.target
   ```
   
   Enable and start:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable commentcraft
   sudo systemctl start commentcraft
   sudo systemctl status commentcraft
   ```

4. **Setup Nginx (Optional)**
   
   Create `/etc/nginx/sites-available/commentcraft`:
   
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```
   
   Enable:
   ```bash
   sudo ln -s /etc/nginx/sites-available/commentcraft /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   ```

### Option 2: Docker (Recommended)

1. **Create Dockerfile**

   See the included `Dockerfile` in the repository.

2. **Build Image**
   ```bash
   docker build -t commentcraft:latest .
   ```

3. **Run Container**
   ```bash
   docker run -d \
     --name commentcraft \
     -p 8000:8000 \
     -e AWS_DEFAULT_REGION=us-east-1 \
     -e AWS_ACCESS_KEY_ID=your_key \
     -e AWS_SECRET_ACCESS_KEY=your_secret \
     -v $(pwd)/data:/app/data \
     commentcraft:latest
   ```

### Option 3: AWS ECS/Fargate

1. **Create Task Definition**
   - Container image: Your ECR image
   - Port mapping: 8000
   - Environment variables: AWS credentials (if not using task role)
   - Task role: IAM role with Bedrock permissions

2. **Create Service**
   - Launch type: Fargate or EC2
   - Desired tasks: 1+
   - Load balancer: Optional (ALB recommended)

3. **Configure Auto Scaling** (Optional)
   - Target tracking scaling policy
   - CPU/Memory thresholds

### Option 4: Serverless (AWS Lambda + API Gateway)

Note: This requires modifications due to Lambda's stateless nature.

1. **Modify for Lambda**
   - Use S3 for session storage instead of local files
   - Use API Gateway HTTP API
   - Adjust for cold starts

2. **Deploy with Serverless Framework**
   ```bash
   npm install -g serverless
   serverless deploy
   ```

## Monitoring & Maintenance

### Logs

**Systemd Service:**
```bash
sudo journalctl -u commentcraft -f
```

**Docker:**
```bash
docker logs -f commentcraft
```

**Application Logs:**
- Location: Console output (configured in `backend/utils/logging_config.py`)
- Format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`

### Health Check

```bash
curl http://localhost:8000/api/sessions/list
```

### Backup

Backup the `data/` directory regularly:

```bash
# Create backup
tar -czf commentcraft-data-$(date +%Y%m%d).tar.gz data/

# Restore backup
tar -xzf commentcraft-data-YYYYMMDD.tar.gz
```

### Updates

```bash
cd /path/to/CommentCraft
git pull
./setup.sh
sudo systemctl restart commentcraft  # if using systemd
```

## Security Considerations

1. **AWS Credentials**
   - Never commit credentials to git
   - Use IAM roles when possible
   - Rotate keys regularly

2. **Network Security**
   - Use HTTPS in production (nginx + Let's Encrypt)
   - Configure firewall rules
   - Limit API access if needed

3. **Data Protection**
   - Backup data directory regularly
   - Set appropriate file permissions
   - Consider encryption at rest

4. **Rate Limiting**
   - Consider adding rate limiting middleware
   - Use AWS WAF if deploying on AWS

## Troubleshooting

### Issue: Module Not Found

```bash
cd backend
pip3 install -r requirements.txt
```

### Issue: Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000
# Kill process
kill -9 <PID>
```

### Issue: AWS Credentials Not Working

```bash
# Test AWS credentials
aws sts get-caller-identity

# Check IAM permissions
aws bedrock list-foundation-models
```

### Issue: Frontend Not Loading

```bash
# Rebuild frontend
cd frontend
npm run build

# Check dist directory exists
ls -la ../dist
```

### Issue: Bedrock Access Denied

1. Check model access in AWS Console
2. Verify IAM permissions
3. Check AWS region (must match model availability)
4. Ensure correct model ID

## Performance Tuning

### 1. Increase Workers (Uvicorn)

Edit `backend/main.py`:

```python
uvicorn.run(
    "main:app",
    host="0.0.0.0",
    port=8000,
    workers=4,  # Add multiple workers
    log_level="info"
)
```

### 2. Use Gunicorn

```bash
pip3 install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

### 3. Enable Caching

Consider adding Redis for session caching in high-traffic scenarios.

### 4. CDN for Static Files

Serve `dist/` files from CloudFront or similar CDN.

## Cost Optimization

1. **AWS Bedrock**: Pay per request
   - Claude 3.5 Sonnet costs vary by region
   - Monitor usage in AWS Cost Explorer

2. **Infrastructure**:
   - Use t3.small or t3.medium for moderate traffic
   - Scale horizontally with load balancer
   - Use spot instances for dev/test environments

3. **Session Storage**:
   - Clean up old sessions periodically
   - Consider moving to S3 for long-term storage

## Support

For issues or questions:
1. Check application logs
2. Verify AWS credentials and permissions
3. Review API documentation at `/docs`
4. Check GitHub issues (if applicable)
