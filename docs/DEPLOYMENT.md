# Deployment Guide

## Prerequisites

- Python 3.10+
- Redis 7.0+
- Docker and Docker Compose (for containerized deployment)
- API keys for LLM providers (OpenAI, Anthropic, etc.)

## Local Development Deployment

### 1. Setup Environment

```bash
# Clone repository
git clone https://github.com/example/llm-orchestration-layer.git
cd llm-orchestration-layer

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e ".[dev,api]"
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit with your settings
nano .env
# Add API keys: OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.
```

### 3. Start Services

```bash
# Start Redis
redis-server

# In another terminal, start API server
python -m llm_orchestration.api.server
```

### 4. Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# List models
curl http://localhost:8000/models
```

## Docker Deployment

### 1. Build Image

```bash
docker build -t llm-orchestration:latest -f docker/Dockerfile .
```

### 2. Run with Docker Compose

```bash
# Start services
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose logs -f orchestrator

# Stop services
docker-compose down
```

### 3. Environment Configuration

Edit `docker/.env` or `docker-compose.override.yml`:

```yaml
services:
  orchestrator:
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - BUDGET_LIMIT=1000.0
      - LOG_LEVEL=INFO
```

## Production Deployment

### 1. Cloud Platforms

#### AWS ECS

```bash
# Create ECR repository
aws ecr create-repository --repository-name llm-orchestration

# Push image
docker tag llm-orchestration:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/llm-orchestration:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/llm-orchestration:latest

# Deploy with CloudFormation or Terraform
terraform apply
```

#### Google Cloud Run

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/llm-orchestration

# Deploy
gcloud run deploy llm-orchestration \
  --image gcr.io/PROJECT_ID/llm-orchestration \
  --platform managed \
  --region us-central1 \
  --set-env-vars OPENAI_API_KEY=$OPENAI_API_KEY
```

#### Azure Container Instances

```bash
# Push to ACR
az acr build --registry llmorch --image llm-orchestration:latest .

# Deploy
az container create \
  --resource-group llm-orch \
  --name orchestrator \
  --image llmorch.azurecr.io/llm-orchestration:latest \
  --environment-variables OPENAI_API_KEY=$OPENAI_API_KEY
```

### 2. Kubernetes Deployment

```bash
# Create namespace
kubectl create namespace llm-orchestration

# Create ConfigMap for configuration
kubectl create configmap llm-config \
  --from-file=config.json \
  -n llm-orchestration

# Create Secret for API keys
kubectl create secret generic llm-secrets \
  --from-literal=openai_api_key=$OPENAI_API_KEY \
  -n llm-orchestration

# Deploy
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# Check status
kubectl get pods -n llm-orchestration
kubectl get svc -n llm-orchestration
```

### 3. Performance Optimization

#### Redis Persistence

```yaml
# docker-compose.yml
redis:
  volumes:
    - redis_data:/data
  command: redis-server --appendonly yes
```

#### Auto-scaling

```bash
# Kubernetes HPA
kubectl autoscale deployment orchestrator \
  --min=3 --max=10 \
  --cpu-percent=80 \
  -n llm-orchestration
```

#### Load Balancing

```nginx
# Nginx configuration
upstream orchestrator {
    server orchestrator-1:8000;
    server orchestrator-2:8000;
    server orchestrator-3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://orchestrator;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Monitoring and Logging

### Application Monitoring

```bash
# Enable application monitoring
LOG_LEVEL=INFO ENABLE_MONITORING=true python -m llm_orchestration.api.server
```

### Export Metrics

```python
# Export metrics for external monitoring
from llm_orchestration import Orchestrator

orchestrator = Orchestrator(config)
orchestrator.cost_optimizer.export_metrics("metrics.json")
```

### Logging Stack (ELK)

```yaml
# docker-compose.yml with ELK
services:
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.0.0
    environment:
      - discovery.type=single-node
  
  logstash:
    image: docker.elastic.co/logstash/logstash:8.0.0
    volumes:
      - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf
  
  kibana:
    image: docker.elastic.co/kibana/kibana:8.0.0
    ports:
      - "5601:5601"
```

### Metrics Export (Prometheus)

```python
# Add Prometheus metrics
from prometheus_client import Counter, Histogram

generation_count = Counter('llm_generation_total', 'Total generations')
generation_time = Histogram('llm_generation_seconds', 'Generation time')

@app.get("/metrics")
def metrics():
    return generate_latest()
```

## Security

### API Security

```python
# Add authentication
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/generate")
async def generate(request: GenerateRequest, credentials: HTTPAuthCredentials = Depends(security)):
    # Verify token
    pass
```

### Secrets Management

```bash
# Use environment variables
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."

# Or use secrets manager
aws secretsmanager get-secret-value --secret-id llm-orchestration
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/generate")
@limiter.limit("100/minute")
async def generate(request: GenerateRequest):
    pass
```

## Backup and Recovery

### Database Backup

```bash
# Backup Redis
redis-cli BGSAVE
redis-cli --rdb /backup/redis.rdb

# Restore
redis-cli --rdb /backup/redis.rdb
```

### Configuration Backup

```bash
# Backup configurations
tar -czf backup-config.tar.gz docker/ config/

# Restore
tar -xzf backup-config.tar.gz
```

## Health Checks

### Endpoint Health

```bash
# Configure health check endpoint
curl http://localhost:8000/health

# Add to deployment config
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 30
```

## Troubleshooting

### Common Issues

1. **Redis Connection Refused**
   ```bash
   redis-cli ping  # Check if Redis is running
   redis-server    # Start Redis
   ```

2. **Model API Errors**
   ```bash
   # Verify API keys
   echo $OPENAI_API_KEY
   
   # Test connection
   python -c "from langchain_openai import ChatOpenAI; ChatOpenAI().invoke('test')"
   ```

3. **Memory Issues**
   ```bash
   # Monitor memory
   docker stats
   
   # Increase Docker memory limit
   # Edit docker-compose.yml: mem_limit: 4g
   ```

4. **Slow Responses**
   ```bash
   # Check Ray status
   ray status
   
   # Check Redis latency
   redis-cli --latency
   ```

## Maintenance

### Regular Updates

```bash
# Update dependencies
pip install --upgrade -r requirements.txt

# Rebuild Docker image
docker build -t llm-orchestration:latest .

# Push to registry
docker push your-registry/llm-orchestration:latest
```

### Database Maintenance

```bash
# Clear old cache entries
redis-cli EVAL "return redis.call('del', unpack(redis.call('keys', 'llm_orch:*')))" 0

# Vacuum database
redis-cli DBSIZE
redis-cli FLUSHDB  # Be careful!
```

### Log Rotation

```bash
# Configure logrotate
/var/log/llm-orchestration/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 nobody nobody
}
```

## Support

- Documentation: https://docs.example.com
- Issues: https://github.com/example/llm-orchestration-layer/issues
- Email: support@example.com
