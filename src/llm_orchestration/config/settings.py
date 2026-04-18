"""
Configuration management for LLM Orchestration Layer
"""
from typing import Optional, Dict, Any, List
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict
import os
from pathlib import Path


class ModelConfig(BaseSettings):
    """Configuration for individual model"""
    name: str
    provider: str  # openai, anthropic, huggingface, etc
    model_id: str
    api_key: Optional[str] = Field(default=None)
    max_tokens: int = Field(default=2048, ge=1, le=4096)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    cost_per_1k_input: float = Field(default=0.0, ge=0.0)  # in USD
    cost_per_1k_output: float = Field(default=0.0, ge=0.0)  # in USD
    timeout: int = Field(default=30, ge=5, le=300)
    enabled: bool = True
    weight: float = Field(default=1.0, ge=0.0, le=10.0)  # For weighted selection
    capabilities: List[str] = Field(default_factory=list)  # e.g., ["fast", "accurate", "cheap"]

    model_config = ConfigDict(env_prefix="MODEL_", case_sensitive=False)

    @field_validator('provider')
    @classmethod
    def validate_provider(cls, v: str) -> str:
        """Validate provider is supported"""
        valid_providers = {"openai", "anthropic", "huggingface", "local"}
        if v not in valid_providers:
            raise ValueError(f"Provider must be one of {valid_providers}, got {v}")
        return v


class RedisConfig(BaseSettings):
    """Redis configuration"""
    host: str = Field(default="localhost", description="Redis host")
    port: int = Field(default=6379, ge=1, le=65535, description="Redis port")
    db: int = Field(default=0, ge=0, le=15, description="Redis database number")
    password: Optional[str] = Field(default=None, description="Redis password")
    ssl: bool = Field(default=False, description="Use SSL connection")
    ttl: int = Field(default=3600, ge=60, le=86400, description="Default cache TTL in seconds")
    key_prefix: str = Field(default="llm_orch:", description="Prefix for cache keys")
    pool_size: int = Field(default=10, ge=1, le=100, description="Connection pool size")

    model_config = ConfigDict(env_prefix="REDIS_", case_sensitive=False)

    @field_validator('host')
    @classmethod
    def validate_host(cls, v: str) -> str:
        """Validate host is not empty"""
        if not v.strip():
            raise ValueError("Redis host cannot be empty")
        return v


class RayConfig(BaseSettings):
    """Ray distributed computing configuration"""
    enabled: bool = Field(default=True, description="Enable distributed processing")
    address: Optional[str] = Field(default=None, description="Ray cluster address")
    num_cpus: Optional[int] = Field(default=None, ge=1, description="Number of CPUs")
    object_store_memory: Optional[int] = Field(default=None, ge=1000000, description="Object store memory")
    dashboard_port: int = Field(default=8265, ge=1024, le=65535, description="Ray dashboard port")
    namespace: str = Field(default="llm_orchestration", description="Ray namespace")

    model_config = ConfigDict(env_prefix="RAY_", case_sensitive=False)


class OrchestratorConfig(BaseSettings):
    """Main orchestrator configuration"""
    models: Dict[str, ModelConfig] = Field(default_factory=dict)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    ray: RayConfig = Field(default_factory=RayConfig)
    
    # Orchestration settings
    selection_strategy: str = Field(
        default="cost_aware",
        description="Model selection strategy"
    )
    fusion_strategy: str = Field(
        default="voting",
        description="Response fusion strategy"
    )
    enable_caching: bool = Field(default=True, description="Enable response caching")
    enable_distributed: bool = Field(default=True, description="Enable distributed processing")
    max_parallel_requests: int = Field(default=5, ge=1, le=100, description="Max parallel requests")
    timeout_seconds: int = Field(default=60, ge=10, le=300, description="Request timeout")
    
    # Cost optimization
    budget_limit: float = Field(default=100.0, ge=0.0, description="Daily budget limit in USD")
    cost_optimization_enabled: bool = Field(default=True, description="Enable cost optimization")
    
    # Logging and monitoring
    log_level: str = Field(default="INFO", description="Log level")
    enable_monitoring: bool = Field(default=True, description="Enable monitoring")
    monitoring_interval: int = Field(default=60, ge=10, le=3600, description="Monitoring interval")
    
    # API settings
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, ge=1024, le=65535, description="API port")
    api_workers: int = Field(default=4, ge=1, le=16, description="Number of API workers")
    request_size_limit: int = Field(default=1024 * 1024, ge=1024, description="Max request size in bytes")
    
    # Security
    api_key_required: bool = Field(default=False, description="Require API key for requests")
    cors_origins: List[str] = Field(default_factory=list, description="CORS allowed origins")
    rate_limit_enabled: bool = Field(default=False, description="Enable rate limiting")
    rate_limit_requests: int = Field(default=100, ge=1, description="Requests per rate limit window")
    rate_limit_window: int = Field(default=60, ge=1, description="Rate limit window in seconds")

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        env_nested_delimiter="__"
    )

    @field_validator('selection_strategy')
    @classmethod
    def validate_selection_strategy(cls, v: str) -> str:
        """Validate selection strategy"""
        valid = {"cost_aware", "latency_aware", "quality_aware", "balanced", "random"}
        if v not in valid:
            raise ValueError(f"Selection strategy must be one of {valid}, got {v}")
        return v

    @field_validator('fusion_strategy')
    @classmethod
    def validate_fusion_strategy(cls, v: str) -> str:
        """Validate fusion strategy"""
        valid = {"voting", "averaging", "weighted", "ensemble", "majority"}
        if v not in valid:
            raise ValueError(f"Fusion strategy must be one of {valid}, got {v}")
        return v

    @field_validator('log_level')
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level"""
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in valid:
            raise ValueError(f"Log level must be one of {valid}, got {v}")
        return v.upper()

    @field_validator('models', mode='before')
    @classmethod
    def validate_models(cls, v: Dict[str, Any]) -> Dict[str, ModelConfig]:
        """Ensure at least one model is configured in production"""
        if isinstance(v, dict):
            return {k: ModelConfig(**val) if isinstance(val, dict) else val for k, val in v.items()}
        return v


def load_config(config_path: Optional[str] = None) -> OrchestratorConfig:
    """
    Load configuration from environment and optional file
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        OrchestratorConfig instance
        
    Raises:
        ValueError: If configuration is invalid
    """
    try:
        config = OrchestratorConfig()
        
        if config_path and os.path.exists(config_path):
            import json
            with open(config_path, 'r') as f:
                config_dict = json.load(f)
                config = OrchestratorConfig(**config_dict)
        
        return config
    except Exception as e:
        raise ValueError(f"Failed to load configuration: {str(e)}")


def get_default_models() -> Dict[str, ModelConfig]:
    """Get default model configurations"""
    return {
        "gpt-4": ModelConfig(
            name="gpt-4",
            provider="openai",
            model_id="gpt-4",
            cost_per_1k_input=0.03,
            cost_per_1k_output=0.06,
            capabilities=["accurate", "reasoning"],
            weight=2.0,
        ),
        "gpt-3.5-turbo": ModelConfig(
            name="gpt-3.5-turbo",
            provider="openai",
            model_id="gpt-3.5-turbo",
            cost_per_1k_input=0.0005,
            cost_per_1k_output=0.0015,
            capabilities=["fast", "cheap"],
            weight=1.0,
        ),
        "claude-3-opus": ModelConfig(
            name="claude-3-opus",
            provider="anthropic",
            model_id="claude-3-opus-20240229",
            cost_per_1k_input=0.015,
            cost_per_1k_output=0.075,
            capabilities=["accurate", "reasoning"],
            weight=1.5,
        ),
        "claude-3-haiku": ModelConfig(
            name="claude-3-haiku",
            provider="anthropic",
            model_id="claude-3-haiku-20240307",
            cost_per_1k_input=0.00025,
            cost_per_1k_output=0.00125,
            capabilities=["fast", "cheap"],
            weight=1.0,
        ),
    }
