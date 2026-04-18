# Production Deployment Guide

This guide covers deploying the LLM Orchestration Layer to production environments.

## Pre-Deployment Checklist

### Infrastructure Requirements
- [ ] Redis instance (single or cluster)
- [ ] Kubernetes cluster or Docker host with sufficient resources
- [ ] Load balancer (optional, for horizontal scaling)
- [ ] Monitoring system (Prometheus/Datadog/New Relic)
- [ ] Log aggregation system (ELK/Splunk/Datadog)
- [ ] Secrets management (Vault/AWS Secrets Manager)

### Application Readiness
- [ ] All environment variables configured
- [ ] API keys for model providers secured
- [ ] CORS origins configured correctly
- [ ] Health checks verified
- [ ] Load testing completed
- [ ] Error handling tested
- [ ] Budget limits configured
- [ ] Cache TTL optimized for use case
- [ ] Rate limiting configured if needed
- [ ] API authentication enabled if needed

## Deployment Options

### Option 1: Docker Compose (Development/Small Scale)

```bash
# Set environment
export REDIS_PASSWORD=secure_password
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...

# Build images
docker-compose -f docker/docker-compose.yml build

# Start services
docker-compose -f docker/docker-compose.yml up -d

# Verify health
curl http://localhost:8000/health

# View logs
docker-compose -f docker/docker-compose.yml logs -f orchestrator
```

### Option 2: Kubernetes (Production Scale)

#### Create namespace
```bash
kubectl create namespace llm-orchestration
```

#### Create ConfigMap for configuration
```bash
kubectl create configmap llm-config \
  --from-literal=REDIS_HOST=redis.llm-orchestration.svc \
  --from-literal=API_WORKERS=4 \
  --from-literal=ENABLE_CACHING=true \
  -n llm-orchestration
```

#### Create Secret for API keys
```bash
kubectl create secret generic llm-secrets \
  --from-literal=OPENAI_API_KEY=sk-... \
  --from-literal=ANTHROPIC_API_KEY=sk-ant-... \
  --from-literal=REDIS_PASSWORD=secure_password \
  -n llm-orchestration
```

#### Deploy Redis (using Helm)
```bash
helm repo add bitnami https://charts.bitnami.com/bitnami
helm install redis bitnami/redis \
  --namespace llm-orchestration \
  --set auth.enabled=true \
  --set auth.password=secure_password \
  --set persistence.size=10Gi
```

#### Deploy LLM Orchestration (see k8s/deployment.yaml)
```bash
kubectl apply -f k8s/ -n llm-orchestration
```

### Option 3: AWS ECS/Fargate

#### Create ECR Repository
```bash
aws ecr create-repository --repository-name llm-orchestration --region us-east-1
```

#### Build and push image
```bash
docker build -t llm-orchestration:latest -f docker/Dockerfile .
docker tag llm-orchestration:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/llm-orchestration:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/llm-orchestration:latest
```

#### Create ElastiCache Redis cluster
```bash
aws elasticache create-cache-cluster \
  --cache-cluster-id llm-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1 \
  --region us-east-1
```

#### Create ECS Task Definition and Service
See `deployment/ecs/task-definition.json` and `deployment/ecs/service.json`

## Configuration for Production

### Environment Variables
```bash
# High availability
REDIS_POOL_SIZE=20
API_WORKERS=8
MAX_PARALLEL_REQUESTS=10

# Performance
REDIS_TTL=3600
ENABLE_CACHING=true
ENABLE_DISTRIBUTED=true

# Monitoring
ENABLE_MONITORING=true
LOG_LEVEL=INFO

# Security
API_KEY_REQUIRED=true
CORS_ORIGINS=["https://app.example.com"]
RATE_LIMIT_ENABLED=true
```

### Redis Configuration
```redis
# maxmemory-policy
maxmemory-policy allkeys-lru

# Persistence
save 900 1
save 300 10
save 60 10000

# Connection
tcp-backlog 1024
timeout 0
```

### Load Balancer Configuration
```nginx
# Example Nginx configuration
upstream llm_backend {
    server orchestrator:8000 max_fails=3 fail_timeout=30s;
    keepalive 32;
}

server {
    listen 80;
    server_name api.llm-orchestration.example.com;

    location /health {
        access_log off;
        proxy_pass http://llm_backend;
    }

    location / {
        proxy_pass http://llm_backend;
        proxy_http_version 1.1;
        proxy_set_header Connection "upgrade";
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

## Health Checks

### Readiness Check
```bash
curl -f http://localhost:8000/health || exit 1
```

### Liveness Check
```bash
curl -f http://localhost:8000/info || exit 1
```

## Monitoring

### Key Metrics
```bash
# Prometheus metrics endpoint (if implemented)
curl http://localhost:8000/metrics

# Statistics endpoint
curl http://localhost:8000/statistics
```

### Log Patterns to Monitor
```bash
# Errors
grep "ERROR" logs/orchestration.log

# Budget issues
grep "budget_exceeded" logs/orchestration.log

# Cache problems
grep "cache_" logs/orchestration.log

# Model failures
grep "model_generation_failed" logs/orchestration.log
```

## Scaling Strategies

### Horizontal Scaling
1. Add more API workers with load balancer
2. Scale Redis with cluster mode
3. Distribute model calls across multiple servers

### Vertical Scaling
1. Increase API_WORKERS based on CPU cores
2. Increase REDIS_POOL_SIZE for connection pooling
3. Increase container memory/CPU requests

## Troubleshooting

### Redis Connection Issues
```bash
# Test connection
redis-cli -h redis.example.com -p 6379 ping

# Check memory
redis-cli INFO memory

# Monitor commands
redis-cli MONITOR
```

### API Performance Issues
```bash
# Check active connections
curl http://localhost:8000/statistics

# Review logs for slow requests
grep "execution_time" logs/*.log | grep -E "execution_time.*[5-9]\.[0-9]|execution_time.*[0-9]{2}"

# Check model response times
grep "model_generation_successful" logs/*.log
```

### Budget Issues
```bash
# Check current spending
curl http://localhost:8000/statistics

# Review cost breakdown
grep "cost" logs/*.log

# Analyze model selection
grep "models_selected" logs/*.log
```

## Backup and Disaster Recovery

### Redis Backup
```bash
# Automatic backup
docker exec llm-orch-redis redis-cli BGSAVE

# Manual backup
redis-cli --rdb /backup/redis-$(date +%s).rdb
```

### Configuration Backup
```bash
# Backup config files
tar -czf config-backup-$(date +%s).tar.gz config/

# Store in secure location
aws s3 cp config-backup-*.tar.gz s3://backups/llm-orch/
```

## Performance Tuning

### Response Time Optimization
1. Enable caching (ENABLE_CACHING=true)
2. Adjust cache TTL based on data freshness
3. Use local models for latency-critical paths
4. Implement request batching

### Cost Optimization
1. Use cheaper models for simple queries
2. Implement model fallback strategies
3. Set appropriate budget limits
4. Monitor cost per request

### Throughput Optimization
1. Increase MAX_PARALLEL_REQUESTS
2. Scale Redis connection pool
3. Add more API workers
4. Implement request queuing

## Rollout Strategy

### Canary Deployment
```bash
# Deploy to 10% of traffic
kubectl set image deployment/llm-orchestrator \
  orchestrator=llm-orchestration:v1.0.1 \
  --record -n llm-orchestration

# Monitor metrics
kubectl get pods -n llm-orchestration -w

# Rollback if needed
kubectl rollout undo deployment/llm-orchestrator -n llm-orchestration
```

### Blue-Green Deployment
```bash
# Deploy green environment
kubectl apply -f k8s/deployment-green.yaml

# Switch traffic
kubectl patch service llm-api -n llm-orchestration \
  -p '{"spec":{"selector":{"environment":"green"}}}'

# Monitor and switch back if needed
```

## Maintenance

### Regular Tasks
- [ ] Monitor Redis memory usage
- [ ] Review and archive logs
- [ ] Check backup status
- [ ] Update dependencies monthly
- [ ] Review cost trends
- [ ] Test failover procedures

### Scheduled Maintenance
- [ ] Update to latest patch version (test first)
- [ ] Rotate API keys quarterly
- [ ] Review and update CORS origins
- [ ] Performance benchmarking
- [ ] Disaster recovery drills

## Support and Troubleshooting

For issues:
1. Check `/health` endpoint
2. Review recent logs
3. Verify environment variables
4. Check model provider status
5. Verify network connectivity
6. Contact support with logs and configuration details
