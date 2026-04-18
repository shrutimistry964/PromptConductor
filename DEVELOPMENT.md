# Development and Testing Guide

## Development Setup

### Prerequisites
- Python 3.10 or higher
- pip or poetry for dependency management
- Docker and Docker Compose (optional, for containerized development)

### Initial Setup

```bash
# Clone repository
git clone https://github.com/example/llm-orchestration-layer.git
cd llm-orchestration-layer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install in development mode
make install-dev

# Copy environment template
cp .env.example .env
# Edit .env with your API keys and settings
```

## Running Tests

### Unit Tests
```bash
# Run all tests
make test

# Run specific test file
pytest tests/test_orchestration.py -v

# Run specific test
pytest tests/test_orchestration.py::TestCostOptimizer::test_track_request -v
```

### Test Coverage
```bash
# Generate coverage report
make test-cov

# View HTML coverage report
open htmlcov/index.html
```

### Async Tests
```bash
# Tests use pytest-asyncio
pytest tests/ -v
```

## Code Quality

### Linting
```bash
# Run all linters
make lint

# Individual linters
flake8 src/
mypy src/ --ignore-missing-imports
pylint src/
```

### Code Formatting
```bash
# Format all code
make format

# Black
black src/ tests/ examples/

# isort
isort src/ tests/ examples/
```

### Type Checking
```bash
mypy src/ --ignore-missing-imports
```

## Local Development

### Running API Server Locally
```bash
# With Redis running locally
make api

# Or manually
python -m llm_orchestration.api.server --host 0.0.0.0 --port 8000
```

### Running CLI
```bash
python -m llm_orchestration.cli --help

# Generate response
python -m llm_orchestration.cli generate -p "Your prompt" -m gpt-4

# Check stats
python -m llm_orchestration.cli stats

# Health check
python -m llm_orchestration.cli health
```

### Running Examples
```bash
# Run all examples
make run-examples

# Or individually
python examples/example_basic.py
python examples/example_prompt_engineering.py
python examples/example_response_fusion.py
python examples/example_cost_tracking.py
```

## Docker Development

### Build Docker Image
```bash
make docker
```

### Run with Docker Compose
```bash
# Start all services (Redis + Orchestrator)
make docker-up

# View logs
docker-compose logs -f orchestrator

# Run CLI in container
docker-compose exec orchestrator python -m llm_orchestration.cli stats

# Stop services
make docker-down
```

### Debug in Container
```bash
docker-compose exec orchestrator bash
python -c "from llm_orchestration import Orchestrator; print('Import OK')"
```

## Project Structure

```
llm-orchestration-layer/
├── src/llm_orchestration/           # Main package
│   ├── core/                        # Core orchestrator
│   ├── models/                      # Model management
│   ├── prompt/                      # Prompt engineering
│   ├── fusion/                      # Response fusion
│   ├── cost/                        # Cost optimization
│   ├── cache/                       # Caching layer
│   ├── distributed/                 # Ray integration
│   ├── api/                         # FastAPI server
│   ├── config/                      # Configuration
│   ├── utils/                       # Utilities
│   └── cli.py                       # CLI interface
├── tests/                           # Test suite
├── examples/                        # Example scripts
├── docker/                          # Docker files
├── docs/                            # Documentation
├── pyproject.toml                   # Project config
├── requirements.txt                 # Dependencies
├── Makefile                         # Development tasks
└── README.md                        # Project README
```

## Adding New Features

### Adding a New Model Provider

1. Create provider adapter in `src/llm_orchestration/models/providers/`
2. Extend `ModelManager.create_model()` method
3. Add configuration in `src/llm_orchestration/config/settings.py`
4. Add tests in `tests/`
5. Update documentation

### Adding a New Prompt Strategy

1. Add to `PromptStrategy` enum
2. Implement in `PromptEngineer` class
3. Add tests
4. Update examples

### Adding a New Fusion Strategy

1. Add to `FusionStrategy` enum
2. Implement fusion method in `ResponseFusion` class
3. Add tests
4. Update documentation

## Debugging

### Enable Debug Logging
```bash
LOG_LEVEL=DEBUG python -m llm_orchestration.api.server
```

### Debug with Debugger
```bash
python -m pdb -c continue -m llm_orchestration.api.server
```

### Ray Debugging
```bash
# Check Ray cluster status
ray status

# View Ray dashboard
# Open: http://localhost:8265

# Get Ray logs
ray logs orchestrator
```

### Redis Debugging
```bash
# Connect to Redis CLI
redis-cli

# Check keys
redis-cli KEYS "llm_orch:*"

# Get value
redis-cli GET "llm_orch:key"

# Monitor
redis-cli MONITOR
```

## Performance Profiling

### Memory Profiling
```bash
pip install memory-profiler
python -m memory_profiler examples/example_basic.py
```

### Time Profiling
```bash
pip install py-spy
py-spy record -o profile.svg -- python examples/example_basic.py
```

## Continuous Integration

### Pre-commit Hooks
```bash
# Install pre-commit
pip install pre-commit

# Setup hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Release Process

### Versioning
Uses semantic versioning (MAJOR.MINOR.PATCH)

### Build Distribution
```bash
make build
```

### Publish to PyPI
```bash
twine upload dist/*
```

## Common Issues

### Redis Connection Failed
```bash
# Start Redis locally
redis-server

# Or using Docker
docker run -d -p 6379:6379 redis:7-alpine
```

### Ray Cluster Issues
```bash
# Reset Ray
ray stop
ray start --head

# Or clear completely
ray stop --force
```

### API Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

## Contributing Guidelines

1. Create feature branch: `git checkout -b feature/feature-name`
2. Make changes and add tests
3. Run linting and formatting
4. Commit with clear messages
5. Push and create pull request

## Performance Tips

1. **Use Model Fusion**: Multiple models provide better results
2. **Enable Caching**: Significant speedup for repeated queries
3. **Use Ray**: Parallelize requests across cores
4. **Batch Requests**: Process multiple requests efficiently
5. **Monitor Costs**: Use cost tracking to identify expensive patterns

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [Ray Documentation](https://docs.ray.io/)
- [Redis Documentation](https://redis.io/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)
