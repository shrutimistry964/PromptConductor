# LLM Orchestration Layer Makefile

.PHONY: help install install-dev test test-cov lint format clean build docker docker-up docker-down

help:
	@echo "LLM Orchestration Layer - Available Commands"
	@echo "=============================================="
	@echo "make install          - Install project dependencies"
	@echo "make install-dev      - Install project with dev dependencies"
	@echo "make test             - Run tests"
	@echo "make test-cov         - Run tests with coverage"
	@echo "make lint             - Run linting checks"
	@echo "make format           - Format code with black and isort"
	@echo "make clean            - Clean build artifacts"
	@echo "make build            - Build distribution packages"
	@echo "make docker           - Build Docker image"
	@echo "make docker-up        - Start Docker containers"
	@echo "make docker-down      - Stop Docker containers"
	@echo "make api              - Start API server"
	@echo "make cli              - Show CLI help"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev,api,docs]"

test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=src/llm_orchestration --cov-report=html --cov-report=term

lint:
	flake8 src/ tests/
	mypy src/ --ignore-missing-imports
	pylint src/

format:
	black src/ tests/ examples/
	isort src/ tests/ examples/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ .eggs/ *.egg-info/
	rm -rf .pytest_cache/ .coverage htmlcov/
	rm -rf .ray/ logs/

build:
	python -m build

docker:
	docker build -t llm-orchestration:latest -f docker/Dockerfile .

docker-up:
	docker-compose -f docker/docker-compose.yml up -d

docker-down:
	docker-compose -f docker/docker-compose.yml down

api:
	python -m llm_orchestration.api.server

cli:
	python -m llm_orchestration.cli --help

run-examples:
	@echo "Running examples..."
	@echo "1. Basic Example"
	python examples/example_basic.py
	@echo "\n2. Prompt Engineering"
	python examples/example_prompt_engineering.py
	@echo "\n3. Response Fusion"
	python examples/example_response_fusion.py
	@echo "\n4. Cost Tracking"
	python examples/example_cost_tracking.py
