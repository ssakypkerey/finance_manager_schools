# Deployment Guide

## Local Development

### Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Run server
python run.py

# In another terminal, run tests
python test_api.py
```

Server will be available at `http://localhost:8000`

## Docker Deployment

### Build Docker Image

Create `Dockerfile` in project root:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY app ./app
COPY run.py .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/health')" || exit 1

# Run server
CMD ["python", "run.py", "--host", "0.0.0.0"]
```

### Build and Run
```bash
# Build image
docker build -t school-finance-api:latest .

# Run container
docker run -d \
  --name school-finance-api \
  -p 8000:8000 \
  -e DEBUG=False \
  school-finance-api:latest

# Check logs
docker logs school-finance-api

# Stop container
docker stop school-finance-api
```

### Docker Compose

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  api:
    build: .
    container_name: school-finance-api
    ports:
      - "8000:8000"
    environment:
      - DEBUG=False
      - APP_NAME=School Finance Dashboard
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 5s
    restart: unless-stopped

  # Optional: nginx reverse proxy
  nginx:
    image: nginx:latest
    container_name: school-finance-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
    restart: unless-stopped
```

Run with:
```bash
docker-compose up -d
```

## Cloud Deployment

### Heroku

1. Install Heroku CLI
2. Create `Procfile`:
```
web: python run.py --host 0.0.0.0 --port $PORT
```

3. Create `runtime.txt`:
```
python-3.11.0
```

4. Deploy:
```bash
heroku login
heroku create school-finance-api
git push heroku main
heroku logs --tail
```

### AWS (Elastic Container Service)

1. Create ECR repository
2. Build and push image:
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker tag school-finance-api:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/school-finance-api:latest

docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/school-finance-api:latest
```

3. Create ECS task definition with the image
4. Create ECS service with load balancer

### Google Cloud Run

1. Build image:
```bash
gcloud builds submit --tag gcr.io/<project-id>/school-finance-api
```

2. Deploy:
```bash
gcloud run deploy school-finance-api \
  --image gcr.io/<project-id>/school-finance-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Azure Container Instances

1. Build and push to Azure Container Registry:
```bash
az acr build --registry <registry-name> --image school-finance-api:latest .
```

2. Deploy:
```bash
az container create \
  --resource-group <group> \
  --name school-finance-api \
  --image <registry>.azurecr.io/school-finance-api:latest \
  --cpu 1 \
  --memory 1 \
  --port 8000 \
  --registry-login-server <registry>.azurecr.io \
  --registry-username <username> \
  --registry-password <password>
```

## Production Configuration

### Environment Variables

Create `.env.production`:
```bash
# Application
APP_NAME=School Finance Dashboard
DEBUG=False

# Server
HOST=0.0.0.0
PORT=8000

# CORS (restrict to your domains)
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com

# Logging
LOG_LEVEL=INFO
```

### CORS Configuration

Update `app/main.py` for production:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://app.yourdomain.com",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### Security Headers

Add security headers in `nginx.conf`:
```nginx
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "DENY" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "no-referrer-when-downgrade" always;
add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
```

### SSL/TLS

Use Let's Encrypt with Certbot:
```bash
certbot certonly --standalone -d yourdomain.com
```

Nginx configuration:
```nginx
server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    location / {
        proxy_pass http://api:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

## Monitoring

### Application Performance Monitoring

Add to `app/main.py` (using Sentry):
```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://your-sentry-dsn",
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
    environment="production"
)
```

### Logging Setup

Update logging configuration for production:
```python
import logging
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'logs/app.log',
    maxBytes=10485760,  # 10MB
    backupCount=10
)
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
handler.setFormatter(formatter)
logging.getLogger().addHandler(handler)
```

### Health Checks

Regular health monitoring:
```bash
# Kubernetes liveness probe
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 30

# Readiness probe
readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 10
```

## Scaling

### Load Balancing

Use Gunicorn for production:
```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
```

Update `Dockerfile`:
```dockerfile
RUN pip install --no-cache-dir gunicorn

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "app.main:app"]
```

### Caching Strategy

Implement Redis caching for reports:
```python
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_report(expiry_seconds=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(school_id: str):
            cache_key = f"report:{school_id}"
            cached = redis_client.get(cache_key)

            if cached:
                return json.loads(cached)

            result = await func(school_id)
            redis_client.setex(cache_key, expiry_seconds, json.dumps(result))

            return result
        return wrapper
    return decorator
```

## Backup and Recovery

### Database Configuration

For persistent storage, consider adding:
```python
# PostgreSQL for storing school configurations
from sqlalchemy import create_engine

DATABASE_URL = "postgresql://user:password@localhost/school_finance"
engine = create_engine(DATABASE_URL)
```

### Backup Schedule

Daily backup of `schools.json`:
```bash
#!/bin/bash
# backup.sh
BACKUP_DIR=/backups/school-finance
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cp /app/schools.json $BACKUP_DIR/schools_$DATE.json

# Keep only last 30 days
find $BACKUP_DIR -mtime +30 -delete
```

Schedule with cron:
```bash
0 2 * * * /path/to/backup.sh
```

## Troubleshooting

### Common Issues

**Issue**: 502 Bad Gateway
- Check if API is running: `docker logs school-finance-api`
- Verify network connectivity
- Check memory and CPU usage

**Issue**: Request timeout
- Increase timeout in load balancer
- Check Google Sheets API rate limits
- Add caching for frequently accessed reports

**Issue**: High memory usage
- Check for memory leaks in async operations
- Limit concurrent requests with max_connections
- Implement pagination for large datasets

### Debug Mode

Enable debug logging:
```bash
LOG_LEVEL=DEBUG python run.py
```

Check API connectivity:
```bash
curl -v http://localhost:8000/health
```

Test Google Sheets access:
```python
import httpx
url = "https://docs.google.com/spreadsheets/d/SHEET_ID/gviz/tq?tqx=out:csv&gid=GID"
response = httpx.get(url)
print(response.text[:500])
```

## Performance Optimization

1. **Enable gzip compression** in nginx
2. **Use CDN** for static assets
3. **Implement database indexing** for school lookups
4. **Cache Google Sheets responses** for 5-10 minutes
5. **Use connection pooling** for database
6. **Monitor API response times** and optimize slow queries

## Maintenance

### Regular Tasks

- **Weekly**: Check logs for errors
- **Monthly**: Review performance metrics
- **Quarterly**: Update dependencies
- **Annually**: Security audit

### Update Dependencies

```bash
pip list --outdated
pip install --upgrade -r requirements.txt
```

### Zero-downtime Deployment

Use blue-green deployment:
```bash
# Deploy to "green" environment
docker run -d --name school-finance-api-green ...

# Test green environment
curl http://green-api:8000/health

# Switch traffic to green
# Update load balancer configuration

# Stop blue environment
docker stop school-finance-api
docker rename school-finance-api-blue school-finance-api-old
docker rename school-finance-api-green school-finance-api
```
