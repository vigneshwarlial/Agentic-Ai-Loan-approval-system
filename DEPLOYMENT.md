# 🚀 Deployment Guide

Complete guide to deploy your Loan Approval System to production.

## Prerequisites

- Python 3.8+
- Anthropic API Key
- Chosen deployment platform account (see options below)
- Git (recommended)

---

## Option 1: Streamlit Cloud (Easiest)

### Setup
1. Push code to GitHub
2. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
3. Click "New app"
4. Select your repository and branch
5. Set environment variables:
   - `ANTHROPIC_API_KEY`

### Deployment
```bash
git push origin main
# Streamlit automatically deploys on push
```

**Pros**: No infrastructure, automatic updates, free tier available
**Cons**: Limited customization, Streamlit pricing for high usage

---

## Option 2: Docker (Recommended for Flexibility)

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8501

# Environment
ENV PYTHONUNBUFFERED=1

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Create docker-compose.yml

```yaml
version: '3.8'

services:
  loan-app:
    build: .
    ports:
      - "8501:8501"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - ./applications.json:/app/applications.json
    restart: unless-stopped
```

### Deploy

```bash
# Build image
docker build -t loan-approval:latest .

# Run locally
docker run -p 8501:8501 -e ANTHROPIC_API_KEY=your_key_here

# Or use docker-compose
docker-compose up -d
```

---

## Option 3: Heroku

### Setup

1. Install Heroku CLI
2. Create `Procfile`:
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

3. Create `runtime.txt`:
```
python-3.9.16
```

### Deploy

```bash
# Create app
heroku create loan-approval-system

# Set environment variable
heroku config:set ANTHROPIC_API_KEY=your_key_here

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

---

## Option 4: AWS (Scalable)

### Option 4A: AWS Lightsail

```bash
# Create instance
aws lightsail create-instances \
  --instance-name loan-app \
  --availability-zone us-east-1a \
  --blueprint-id ubuntu_22_04

# SSH into instance
ssh -i key.pem ubuntu@instance-ip

# Install Docker
sudo apt-get update
sudo apt-get install docker.io -y

# Clone and deploy
git clone <your-repo>
cd loan-approval-system
docker-compose up -d
```

### Option 4B: AWS Lambda + API Gateway

See [API_INTEGRATION.md](API_INTEGRATION.md) for Lambda setup.

### Option 4C: ECS (Elastic Container Service)

```bash
# Create ECR repository
aws ecr create-repository --repository-name loan-approval

# Build and push
docker build -t loan-approval:latest .
docker tag loan-approval:latest <account-id>.dkr.ecr.<region>.amazonaws.com/loan-approval:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/loan-approval:latest

# Deploy to ECS (via console or CLI)
```

---

## Option 5: Google Cloud Run

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/<PROJECT-ID>/loan-approval

# Deploy
gcloud run deploy loan-approval \
  --image gcr.io/<PROJECT-ID>/loan-approval \
  --platform managed \
  --region us-central1 \
  --set-env-vars ANTHROPIC_API_KEY=your_key_here
```

---

## Option 6: Azure App Service

```bash
# Create resource group
az group create --name loan-rg --location eastus

# Create App Service plan
az appservice plan create --name loan-plan --resource-group loan-rg --sku B1 --is-linux

# Create app
az webapp create --name loan-app --resource-group loan-rg --plan loan-plan --runtime "PYTHON:3.9"

# Deploy from GitHub/local
az webapp up --name loan-app --resource-group loan-rg --runtime "python:3.9"

# Set environment
az webapp config appsettings set --name loan-app --resource-group loan-rg \
  --settings ANTHROPIC_API_KEY=your_key_here
```

---

## Option 7: DigitalOcean App Platform

1. Go to DigitalOcean App Platform
2. Create new app
3. Connect GitHub repository
4. Configure:
   - Runtime: Python 3.9
   - Build: `pip install -r requirements.txt`
   - Run: `streamlit run app.py --server.port 8080 --server.address 0.0.0.0`
5. Add environment variable: `ANTHROPIC_API_KEY`
6. Deploy

---

## Option 8: Railway

```bash
# Install Railway CLI
curl -fsSL https://railway.app/install.sh | bash

# Login
railway login

# Initialize project
railway init

# Link to GitHub
railway link

# Deploy
railway up
```

---

## Production Checklist

### Before Deployment
- [ ] All dependencies in requirements.txt
- [ ] Environment variables configured
- [ ] .env file in .gitignore
- [ ] Tests passing (python test_system.py)
- [ ] Database configured (if not using JSON)
- [ ] Error handling in place
- [ ] Logging configured

### After Deployment
- [ ] Health check endpoint verified
- [ ] Sample request works
- [ ] Monitoring configured
- [ ] Logs accessible
- [ ] Backup strategy in place
- [ ] Scaling rules set (if auto-scaling)
- [ ] SSL/HTTPS enabled

---

## Configuration for Production

### Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=your_key_here

# Optional
LOG_LEVEL=INFO
DEBUG=False
WORKERS=4
TIMEOUT=30
```

### Streamlit Configuration

Create `.streamlit/config.toml`:

```toml
[server]
port = 8501
headless = true
enableXsrfProtection = true
enableCORS = false

[logger]
level = "info"

[client]
showErrorDetails = false

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

---

## Monitoring & Logging

### CloudWatch (AWS)

```python
import logging
import watchtower

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
logger.addHandler(watchtower.CloudWatchLogHandler())
```

### Datadog

```python
from datadog import initialize, api

options = {
    'api_key': os.getenv('DATADOG_API_KEY'),
    'app_key': os.getenv('DATADOG_APP_KEY')
}
initialize(**options)
```

### Application Performance Monitoring

```python
from sentry_sdk import init as sentry_init

sentry_init(
    dsn=os.getenv('SENTRY_DSN'),
    traces_sample_rate=1.0
)
```

---

## Database Migration (From JSON to SQL)

### PostgreSQL Setup

```python
import psycopg2
from psycopg2.extras import Json

conn = psycopg2.connect(os.getenv('DATABASE_URL'))
cur = conn.cursor()

# Create tables
cur.execute('''
    CREATE TABLE applications (
        id SERIAL PRIMARY KEY,
        application_id VARCHAR(50) UNIQUE,
        applicant_data JSONB,
        decision JSONB,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

conn.commit()
cur.close()
conn.close()
```

---

## Scaling Strategies

### Horizontal Scaling (Multiple Instances)

Use with load balancer:
- AWS Elastic Load Balancer
- Google Cloud Load Balancing
- Azure Load Balancer
- NGINX (on-premise)

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Increase worker processes
- Increase connection pool sizes

### Caching

```python
import redis

cache = redis.Redis(host=os.getenv('REDIS_HOST'), port=6379)

# Cache analysis results
cache.setex(
    f"analysis:{app_id}",
    3600,  # 1 hour TTL
    json.dumps(decision)
)
```

---

## Security in Production

### API Key Protection

```python
import secrets

# Generate API key for external users
api_key = secrets.token_urlsafe(32)

# Verify in middleware
def verify_api_key(key):
    return key == os.getenv('EXTERNAL_API_KEY')
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/analyze")
@limiter.limit("10/minute")
async def analyze():
    pass
```

### HTTPS/SSL

```bash
# Use Let's Encrypt for free SSL
certbot certonly --standalone -d yourdomain.com

# Configure in your web server
```

---

## Backup & Disaster Recovery

### Automated Backups

```bash
# Daily backup script
0 2 * * * /usr/local/bin/backup.sh

# In backup.sh
#!/bin/bash
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql
aws s3 cp backup_$(date +%Y%m%d).sql s3://your-bucket/backups/
```

### Restore Procedure

```bash
# Download from S3
aws s3 cp s3://your-bucket/backups/backup_20240702.sql .

# Restore to database
psql $DATABASE_URL < backup_20240702.sql
```

---

## Cost Optimization

| Platform | Pricing | Recommendation |
|----------|---------|-----------------|
| Streamlit Cloud | Free-$300/month | Best for quick deployment |
| Heroku | $7-$2000/month | Good balance |
| AWS Lightsail | $3.5-$20/month | Budget-friendly |
| Google Cloud Run | $0.0000002/request | Pay-as-you-go |
| Azure App Service | $7-$100/month | Enterprise option |
| DigitalOcean | $5-$50/month | Developer-friendly |

---

## Troubleshooting Deployment

### App won't start
```bash
# Check logs
docker logs container-id
# or
heroku logs --tail
# or
gcloud run logs read
```

### Environment variables not set
```bash
# Verify
echo $ANTHROPIC_API_KEY
# or
heroku config
# or
gcloud run services describe loan-app --region=us-central1
```

### Performance issues
1. Check server resources
2. Monitor API latency
3. Increase worker count
4. Add caching layer
5. Scale horizontally

### Database connection errors
1. Verify connection string
2. Check firewall rules
3. Verify credentials
4. Check network connectivity

---

## Maintenance

### Regular Tasks

Daily:
- Monitor error logs
- Check API usage
- Review performance metrics

Weekly:
- Backup database
- Update dependencies
- Review cost reports

Monthly:
- Security audit
- Capacity planning
- User feedback review

---

## Rollback Procedure

### Git-based Rollback
```bash
# Revert to previous version
git revert HEAD
git push

# Redeploy automatically (most platforms)
```

### Manual Rollback
```bash
# Heroku
heroku releases
heroku rollback v5

# AWS
aws elasticbeanstalk swap-environment-cnames
```

---

## Support

For deployment questions:
- Check platform-specific documentation
- Review logs for error messages
- Consult Streamlit docs: docs.streamlit.io
- Check Claude API docs: docs.anthropic.com

---

**Choose the option that best fits your needs:**
- **Quick & Easy**: Streamlit Cloud
- **Full Control**: Docker + your platform
- **Scalable**: AWS, Google Cloud, or Azure
- **Simple**: Heroku or DigitalOcean

Good luck with your deployment! 🚀
