# Deployment Patterns

## Deployment Best Practices for InsightCR

### Docker Configuration

#### Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY data/ ./data/
COPY seed/ ./seed/

ENV PYTHONUNBUFFERED=1

EXPOSE 8501

CMD ["streamlit", "run", "src/app.py", "--server.port=8501"]
```

#### docker-compose.yml
```yaml
version: '3.8'

services:
  insightcr:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
    environment:
      - DB_PATH=/app/data/insightcr.db
    restart: unless-stopped
```

### Environment Configuration

#### Environment Variables
```bash
# .env file
DB_PATH=data/insightcr.db
DATA_PATH=data/
LOG_LEVEL=INFO
```

#### Config Loading
```python
import os
from dataclasses import dataclass

@dataclass
class Config:
    """Application configuration."""
    db_path: str
    data_path: str
    log_level: str
    
    @classmethod
    def from_env(cls) -> 'Config':
        return cls(
            db_path=os.getenv('DB_PATH', 'data/insightcr.db'),
            data_path=os.getenv('DATA_PATH', 'data/'),
            log_level=os.getenv('LOG_LEVEL', 'INFO')
        )
```

### Deployment Scripts

#### deploy.sh
```bash
#!/bin/bash
set -e

echo "Starting deployment..."

# Build Docker image
docker build -t insightcr:latest .

# Stop existing container
docker stop insightcr || true
docker rm insightcr || true

# Run new container
docker run -d \
  --name insightcr \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  insightcr:latest

echo "Deployment complete!"
```

#### rollback.sh
```bash
#!/bin/bash
set -e

echo "Rolling back to previous version..."

# Get previous image tag
PREVIOUS_TAG=$(git describe --tags --abbrev=0^)

docker build -t insightcr:previous -f Dockerfile.previous .
docker stop insightcr || true
docker rm insightcr || true

docker run -d \
  --name insightcr \
  -p 8501:8501 \
  insightcr:previous

echo "Rollback complete!"
```

### Health Checks

#### Streamlit Health Endpoint
```python
import streamlit as st

@app.route('/health')
def health_check():
    """Health check endpoint."""
    try:
        conn = sqlite3.connect(os.getenv('DB_PATH'))
        conn.execute("SELECT 1")
        conn.close()
        return {"status": "healthy"}, 200
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}, 500
```

### Backup Procedures

#### Database Backup Script
```bash
#!/bin/bash
BACKUP_DIR="backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

cp data/insightcr.db "$BACKUP_DIR/insightcr_$DATE.db"

# Keep only last 7 backups
ls -t $BACKUP_DIR/insightcr_*.db | tail -n +8 | xargs -r rm

echo "Backup created: insightcr_$DATE.db"
```

### Monitoring

#### Health Monitoring Script
```bash
#!/bin/bash
HEALTH_URL="http://localhost:8501/health"

response=$(curl -s -o /dev/null -w "%{http_code}" $HEALTH_URL)

if [ "$response" = "200" ]; then
    echo "Service is healthy"
else
    echo "Service is unhealthy - HTTP $response"
    # Send alert
fi
```

### Deployment Checklist

- [ ] All tests pass
- [ ] Code coverage ≥ 80%
- [ ] Docker image builds successfully
- [ ] Environment variables configured
- [ ] Database initialized
- [ ] Health check endpoint working
- [ ] Backup procedure tested
- [ ] Rollback procedure documented
- [ ] Deployment logged
