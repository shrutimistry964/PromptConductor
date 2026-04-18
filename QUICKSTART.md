# Quick Start Guide

Get the LLM Orchestration Layer up and running in minutes!

## 🚀 5-Minute Setup

### Step 1: Install

```bash
# Clone repository
git clone https://github.com/example/llm-orchestration-layer.git
cd llm-orchestration-layer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install with all dependencies
pip install -e ".[dev,api]"
```

### Step 2: Configure

```bash
# Copy environment template
cp .env.example .env

# Add your API keys (edit .env)
# OPENAI_API_KEY=sk-...
# ANTHROPIC_API_KEY=sk-ant-...
```

### Step 3: Start Services

```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start API Server
python -m llm_orchestration.api.server

# Terminal 3: Use CLI or API
```

### Step 4: Make Your First Request

**Using cURL:**
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "What is machine learning?",
    "models": ["gpt-3.5-turbo"],
    "use_fusion": false
  }'
```

**Using Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/generate",
    json={
        "prompt": "What is machine learning?",
        "models": ["gpt-3.5-turbo"],
        "use_fusion": False
    }
)

print(response.json()["content"])
```

**Using CLI:**
```bash
llm-orchestration generate -p "What is machine learning?" -m gpt-3.5-turbo
```

## 📝 Common Tasks

### Generate Response from Multiple Models

```python
response = await orchestrator.generate(
    prompt="Explain quantum computing",
    models=["gpt-4", "claude-3-opus", "gpt-3.5-turbo"],
    use_fusion=True,  # Combine responses
    prompt_strategy="chain_of_thought"  # Enhanced reasoning
)

print(f"Response: {response.content}")
print(f"Confidence: {response.confidence:.1%}")
print(f"Cost: ${response.metadata.total_cost:.4f}")
```

### Check Budget Status

```bash
llm-orchestration cost/status
```

Or via API:
```bash
curl http://localhost:8000/cost/status
```

### List Available Models

```bash
llm-orchestration models
```

### Get Statistics

```bash
llm-orchestration stats
```

### Run Health Check

```bash
llm-orchestration health
```

### Export Metrics

```bash
llm-orchestration export-metrics --output metrics.json
```

## 🐳 Docker Quick Start

### One-Command Setup

```bash
# Start full stack (Redis + Orchestrator)
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Test in Docker

```bash
# Make request to containerized API
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello", "models": ["gpt-3.5-turbo"]}'
```

## 📚 Example Scripts

Run included examples:

```bash
# 1. Basic multi-model generation
python examples/example_basic.py

# 2. Prompt engineering strategies
python examples/example_prompt_engineering.py

# 3. Response fusion techniques
python examples/example_response_fusion.py

# 4. Cost tracking and optimization
python examples/example_cost_tracking.py

# 5. REST API usage
python examples/example_api.py
```

Or all at once:
```bash
make run-examples
```

## 🎯 Use Case Examples

### Use Case 1: Cost-Optimized Responses

```python
# Use cheapest models but fuse for quality
response = await orchestrator.generate(
    prompt="Generate a blog post about AI",
    models=["gpt-3.5-turbo", "claude-3-haiku"],  # Cheap models
    use_fusion=True,  # Combine for better quality
    prompt_strategy="chain_of_thought"
)
```

### Use Case 2: High-Quality Responses

```python
# Use best models
response = await orchestrator.generate(
    prompt="Solve complex algorithm problem",
    models=["gpt-4", "claude-3-opus"],  # Best models
    use_fusion=True,
    prompt_strategy="self_reflective"
)
```

### Use Case 3: Fast Responses

```python
# Use fastest models
fast_models = orchestrator.model_manager.get_models_by_capability("fast")
response = await orchestrator.generate(
    prompt="Quick factual question",
    models=fast_models,
    use_fusion=False
)
```

### Use Case 4: Cached Responses

```python
# Enable caching for repeated queries
response = await orchestrator.generate(
    prompt="What is AI?",
    enable_cache=True  # Use cache if available
)
```

## 🔍 Monitoring and Debugging

### Check if Everything Works

```bash
# Health check
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","orchestrator":{"orchestrator":true,"models":true,"cache":true}}
```

### View Logs

```bash
# API Server logs
tail -f logs/orchestrator.log

# Redis logs
redis-cli INFO

# Ray status
ray status
```

### Test Individual Components

```python
# Test models
models = orchestrator.model_manager.get_available_models()
print(f"Available: {models}")

# Test cache
cache_result = await orchestrator.cache_manager.get("test_key")
print(f"Cache working: {cache_result is None}")

# Test cost tracker
budget = orchestrator.cost_optimizer.get_budget_status()
print(f"Budget: ${budget['remaining']:.2f}")
```

## 🛠️ Troubleshooting

### API Won't Start

```bash
# Check if Redis is running
redis-cli ping  # Should return PONG

# Start Redis
redis-server

# Check if port 8000 is in use
lsof -i :8000

# Use different port
python -m llm_orchestration.api.server --port 8001
```

### Model API Errors

```bash
# Verify API keys
echo $OPENAI_API_KEY

# Test API directly
python -c "from langchain_openai import ChatOpenAI; ChatOpenAI().invoke('test')"
```

### Redis Connection Issues

```bash
# Test Redis connection
redis-cli ping

# Check Redis port
redis-cli -p 6380  # If using different port

# Start fresh Redis
redis-cli FLUSHALL
```

### Memory Issues

```bash
# Check memory usage
docker stats

# Increase Docker memory limit
# Edit docker-compose.yml: mem_limit: 4g
```

## 📈 Performance Tips

1. **Enable Caching**: Store frequent responses
   ```python
   response = await orchestrator.generate(..., enable_cache=True)
   ```

2. **Use Model Fusion**: Combine responses for better quality
   ```python
   response = await orchestrator.generate(..., use_fusion=True)
   ```

3. **Batch Requests**: Process multiple at once
   ```python
   tasks = [orchestrator.generate(p) for p in prompts]
   responses = await asyncio.gather(*tasks)
   ```

4. **Optimize Prompt Strategy**: Use appropriate strategy
   ```python
   # For complex reasoning
   strategy=PromptStrategy.CHAIN_OF_THOUGHT
   ```

5. **Monitor Costs**: Track and optimize spending
   ```python
   status = orchestrator.cost_optimizer.get_budget_status()
   ```

## 🚀 Next Steps

1. **Read Full Documentation**: See [README.md](README.md)
2. **Explore API**: See [docs/API.md](docs/API.md)
3. **Production Deployment**: See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)
4. **Development Setup**: See [DEVELOPMENT.md](DEVELOPMENT.md)
5. **Contributing**: See [CONTRIBUTING.md](CONTRIBUTING.md)

## 📞 Support

- **Documentation**: Full README and docs included
- **Examples**: 5 example scripts provided
- **Issues**: Check GitHub issues
- **Email**: support@example.com

## 🎓 Learning Path

1. **Beginner**: Run example_basic.py
2. **Intermediate**: Explore prompt engineering with example_prompt_engineering.py
3. **Advanced**: Implement custom fusion strategy
4. **Production**: Deploy with Docker and Kubernetes

## ✅ Checklist

- [x] Install dependencies
- [x] Set API keys in .env
- [x] Start Redis
- [x] Start API server
- [x] Make first request
- [x] Check health status
- [x] View statistics
- [x] Run examples
- [x] Read documentation
- [x] Deploy to production

---

**You're all set! Start orchestrating LLMs now! 🚀**
