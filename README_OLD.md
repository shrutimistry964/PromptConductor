# LLM Orchestration Layer

Production-grade framework for orchestrating multiple LLMs with intelligent model selection, prompt engineering pipeline, response fusion, and cost optimization.

## Features

### 🎯 Core Capabilities
- **Multi-LLM Orchestration**: Manage and coordinate multiple language models from different providers
- **Intelligent Model Selection**: Automatic model selection based on cost, latency, or quality
- **Prompt Engineering Pipeline**: Optimize prompts with chain-of-thought, few-shot, and self-reflective strategies
- **Response Fusion**: Combine responses from multiple models using voting, averaging, or weighted strategies
- **Cost Optimization**: Track and optimize LLM usage costs with budget management
- **Distributed Processing**: Leverage Ray for parallel request processing
- **Intelligent Caching**: Redis-based response caching to reduce API calls

### 🔧 Technical Stack
- **Python 3.10+**: Modern Python with type hints
- **LangChain**: Unified interface for LLM interactions
- **Ray**: Distributed computing framework
- **Redis**: Caching and state management
- **FastAPI**: Production-ready REST API
- **Docker**: Containerization for easy deployment

## Installation

### From Source

```bash
git clone https://github.com/example/llm-orchestration-layer.git
cd llm-orchestration-layer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -e ".[dev,api]"
```

### Using Docker

```bash
docker build -t llm-orchestration:latest -f docker/Dockerfile .
docker-compose -f docker/docker-compose.yml up
```

## Quick Start

### Basic Usage

```python
import asyncio
from llm_orchestration import Orchestrator
from llm_orchestration.config.settings import load_config

async def main():
    # Load configuration
    config = load_config()
    
    # Initialize orchestrator
    orchestrator = Orchestrator(config)
    
    # Generate response
    response = await orchestrator.generate(
        prompt="What is artificial intelligence?",
        models=["gpt-4", "claude-3-opus"],
        use_fusion=True,
    )
    
    print(f"Response: {response.content}")
    print(f"Cost: ${response.metadata.total_cost:.4f}")
    print(f"Execution Time: {response.metadata.execution_time:.2f}s")

asyncio.run(main())
```

### Using the CLI

```bash
# Generate response
llm-orchestration generate -p "Explain quantum computing" -m gpt-4 -m claude-3-opus

# List available models
llm-orchestration models

# Check statistics
llm-orchestration stats

# Check health
llm-orchestration health

# Start API server
llm-orchestration server --host 0.0.0.0 --port 8000
```

### Using the REST API

```bash
# Start server
python -m llm_orchestration.api.server

# Make request
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain neural networks",
    "models": ["gpt-4"],
    "use_fusion": false
  }'

# Check health
curl http://localhost:8000/health

# Get models
curl http://localhost:8000/models

# Get stats
curl http://localhost:8000/stats
```

## Configuration

### Environment Variables

Create a `.env` file:

```bash
cp .env.example .env
```

Edit with your settings:

```env
# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_TTL=3600

# Ray
RAY_ENABLED=true
RAY_NUM_CPUS=4

# Models
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Orchestration
SELECTION_STRATEGY=cost_aware
FUSION_STRATEGY=voting
BUDGET_LIMIT=100.0
```

### Configuration File

Create `config.json`:

```json
{
  "models": {
    "gpt-4": {
      "provider": "openai",
      "model_id": "gpt-4",
      "cost_per_1k_input": 0.03,
      "cost_per_1k_output": 0.06,
      "enabled": true
    }
  },
  "selection_strategy": "cost_aware",
  "fusion_strategy": "voting",
  "budget_limit": 100.0
}
```

## Architecture

```
┌─────────────────────────────────────────┐
│     User Application / API Client       │
└────────────────┬────────────────────────┘
                 │
         ┌───────▼────────┐
         │  Orchestrator  │
         └───────┬────────┘
                 │
    ┌────────────┼────────────┐
    │            │            │
    ▼            ▼            ▼
┌────────┐  ┌───────────┐  ┌──────────┐
│ Models │  │   Prompt  │  │ Response │
│Manager │  │ Engineer  │  │ Fusion   │
└────────┘  └───────────┘  └──────────┘
    │            │            │
    └────────────┼────────────┘
                 │
         ┌───────▼────────┐
         │  Cache Layer   │
         │  (Redis)       │
         └─────────────────┘
                 │
    ┌────────────┼────────────┐
    │            │            │
    ▼            ▼            ▼
 ┌─────┐  ┌──────────┐  ┌─────────┐
 │Cost │  │Distributed│  │Monitoring│
 │Mgmt │  │Processing │  │& Logging │
 │     │  │  (Ray)   │  │          │
 └─────┘  └──────────┘  └─────────┘
```

## Key Modules

### Core Orchestrator
- **Orchestrator**: Main orchestration engine managing the entire flow
- **ModelManager**: Manages multiple LLM instances and their configurations
- **CostOptimizer**: Tracks costs and optimizes budget spending

### Prompt Engineering
- **PromptEngineer**: Implements various prompt optimization strategies
- Strategies: Basic, Chain-of-Thought, Few-Shot, Self-Reflective

### Response Processing
- **ResponseFusion**: Combines responses from multiple models
- Fusion strategies: Voting, Averaging, Weighted, Ensemble, Consensus

### Infrastructure
- **CacheManager**: Redis-based response caching
- **RayDistributor**: Distributed processing coordination
- **ConfigManager**: Centralized configuration management

## Model Selection Strategies

### 1. Cost-Aware (Default)
Prioritizes cheaper models while maintaining quality threshold

```python
response = await orchestrator.generate(
    prompt="Query",
    models=["gpt-3.5-turbo", "gpt-4"]  # Chooses cheaper model first
)
```

### 2. Quality-First
Prioritizes model accuracy and capabilities

```python
optimizer.select_optimal_model(
    models={"gpt-4": 0.95, "gpt-3.5": 0.75},
    strategy=CostOptimizationStrategy.QUALITY_FIRST
)
```

### 3. Latency-First
Optimizes for response speed

```python
optimizer.select_optimal_model(
    models=available_models,
    strategy=CostOptimizationStrategy.LATENCY_FIRST
)
```

## Prompt Engineering Strategies

### Chain-of-Thought
Guides models through step-by-step reasoning:

```python
optimization = prompt_engineer.optimize_prompt(
    prompt="Complex reasoning query",
    strategy=PromptStrategy.CHAIN_OF_THOUGHT
)
```

### Few-Shot Learning
Provides examples for better performance:

```python
optimization = prompt_engineer.optimize_prompt(
    prompt="Answer this like the examples",
    strategy=PromptStrategy.FEW_SHOT,
    context={
        "examples": [
            {"question": "Q1", "answer": "A1"},
            {"question": "Q2", "answer": "A2"},
        ]
    }
)
```

## Response Fusion Strategies

### Voting
Majority vote for agreement:

```python
fused = response_fusion.fuse(
    responses=[...],
    strategy=FusionStrategy.VOTING
)
```

### Weighted
Models weighted by quality scores:

```python
fused = response_fusion.fuse(
    responses=[...],
    strategy=FusionStrategy.WEIGHTED,
    model_weights={"gpt-4": 2.0, "gpt-3.5": 1.0}
)
```

## Cost Tracking

### Real-time Monitoring

```python
# Check budget status
status = orchestrator.cost_optimizer.get_budget_status()
print(f"Used: ${status['current_cost']:.2f}")
print(f"Remaining: ${status['remaining']:.2f}")

# Get model costs
model_costs = orchestrator.cost_optimizer.get_model_costs()
print(model_costs)

# Export metrics
orchestrator.cost_optimizer.export_metrics("metrics.json")
```

### Budget Enforcement

```python
try:
    response = await orchestrator.generate(prompt)
except InsufficientBudgetError:
    print("Budget limit exceeded")
```

## Advanced Features

### Distributed Processing with Ray

```python
from llm_orchestration.distributed.processor import RayDistributor

distributor = RayDistributor(config.ray)

# Execute tasks in parallel
tasks = [
    {"func": model1.invoke, "args": [prompt]},
    {"func": model2.invoke, "args": [prompt]},
]

results = executor.execute_parallel(tasks)
```

### Custom Prompt Templates

```python
engineer = PromptEngineer()

# Create custom template
template = engineer.create_prompt_template(
    "qa_template",
    "Q: {question}\nProvide a detailed answer.\nA:",
    ["question"]
)

# Use template
prompt = engineer.format_prompt("qa_template", question="Your question")
```

### Health Checks

```python
health = await orchestrator.health_check()
print(health)  # {'orchestrator': True, 'cache': True, 'models': True}
```

## Testing

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src/llm_orchestration

# Run specific test
pytest tests/test_orchestration.py::TestCostOptimizer -v
```

## Performance Optimization

### 1. Enable Caching
```python
response = await orchestrator.generate(prompt, enable_cache=True)
```

### 2. Use Model Fusion
Multiple models provide better results than single model

### 3. Optimize Prompt Strategy
Chain-of-thought improves quality but increases tokens

### 4. Leverage Ray Parallelization
Distribute requests across cores

### 5. Set Appropriate Timeouts
```python
config.timeout_seconds = 30
```

## Monitoring and Logging

Structured logging with JSON output:

```bash
LOG_LEVEL=INFO python -m llm_orchestration.api.server
```

Example log entry:
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "level": "info",
  "event": "response_generated",
  "model_name": "gpt-4",
  "cost": 0.0123,
  "execution_time": 2.5
}
```

## Production Deployment

### Docker Compose (Recommended)

```bash
# Start full stack
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose logs -f orchestrator

# Stop services
docker-compose down
```

### Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl logs -f deployment/llm-orchestrator
```

### Environment Configuration

```yaml
# docker-compose.override.yml for production
services:
  orchestrator:
    environment:
      - LOG_LEVEL=WARNING
      - ENABLE_MONITORING=true
      - BUDGET_LIMIT=1000.0
```

## Troubleshooting

### Redis Connection Issues
```bash
redis-cli ping  # Should return PONG
redis-cli INFO  # Check server status
```

### Ray Cluster Not Starting
```bash
ray status  # Check Ray status
ray start --head  # Start Ray cluster manually
```

### Model API Key Errors
- Verify API keys in `.env` file
- Check provider account status and quotas
- Ensure models are enabled in configuration

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes and add tests
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

- Documentation: [https://docs.example.com](https://docs.example.com)
- Issues: [GitHub Issues](https://github.com/example/llm-orchestration-layer/issues)
- Email: support@example.com

## Roadmap

- [ ] Support for more model providers (Cohere, Together AI)
- [ ] Advanced ensemble methods (stacking, blending)
- [ ] Real-time cost analytics dashboard
- [ ] A/B testing framework
- [ ] Model fine-tuning pipeline
- [ ] Advanced RAG integration
- [ ] Multi-language support
- [ ] GraphQL API

## Acknowledgments

Built with LangChain, Ray, and FastAPI

---

**Made with ❤️ for the LLM community**
