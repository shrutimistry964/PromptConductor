"""
Model manager for handling multiple LLMs
"""
from typing import Dict, List, Optional, Any
from enum import Enum
import structlog
from llm_orchestration.config.settings import ModelConfig, OrchestratorConfig
from llm_orchestration.utils.exceptions import ModelNotFoundError, ModelSelectionError
from langchain_core.language_models.llm import LLM
from langchain_openai import ChatOpenAI, OpenAI
from langchain_anthropic import ChatAnthropic


class ModelProvider(str, Enum):
    """Supported model providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    HUGGINGFACE = "huggingface"
    LOCAL = "local"


class ModelManager:
    """Manages multiple LLMs and their configurations"""
    
    def __init__(self, config: OrchestratorConfig):
        """
        Initialize model manager
        
        Args:
            config: Orchestrator configuration
        """
        self.config = config
        self.models: Dict[str, LLM] = {}
        self.model_configs: Dict[str, ModelConfig] = config.models
        self.logger = structlog.get_logger(__name__)
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize all configured models"""
        for model_name, model_config in self.model_configs.items():
            if model_config.enabled:
                try:
                    model = self._create_model(model_config)
                    self.models[model_name] = model
                    self.logger.info("model_initialized", name=model_name, provider=model_config.provider)
                except Exception as e:
                    self.logger.error("model_initialization_failed", name=model_name, error=str(e))
    
    def _create_model(self, config: ModelConfig) -> LLM:
        """
        Create LLM instance based on provider
        
        Args:
            config: Model configuration
            
        Returns:
            LLM instance
        """
        if config.provider == ModelProvider.OPENAI:
            return ChatOpenAI(
                model_name=config.model_id,
                api_key=config.api_key,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                request_timeout=config.timeout,
            )
        elif config.provider == ModelProvider.ANTHROPIC:
            return ChatAnthropic(
                model_name=config.model_id,
                api_key=config.api_key,
                temperature=config.temperature,
                max_tokens=config.max_tokens,
                timeout=config.timeout,
            )
        else:
            raise ValueError(f"Unsupported provider: {config.provider}")
    
    def get_model(self, model_name: str) -> LLM:
        """
        Get model by name
        
        Args:
            model_name: Name of the model
            
        Returns:
            LLM instance
            
        Raises:
            ModelNotFoundError: If model not found
        """
        if model_name not in self.models:
            raise ModelNotFoundError(f"Model not found: {model_name}")
        return self.models[model_name]
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return list(self.models.keys())
    
    def get_models_by_capability(self, capability: str) -> List[str]:
        """
        Get models with specific capability
        
        Args:
            capability: Capability name (e.g., "fast", "accurate")
            
        Returns:
            List of model names
        """
        return [
            name for name, config in self.model_configs.items()
            if config.enabled and capability in config.capabilities
        ]
    
    def get_model_config(self, model_name: str) -> ModelConfig:
        """
        Get model configuration
        
        Args:
            model_name: Name of the model
            
        Returns:
            Model configuration
            
        Raises:
            ModelNotFoundError: If model not found
        """
        if model_name not in self.model_configs:
            raise ModelNotFoundError(f"Model not found: {model_name}")
        return self.model_configs[model_name]
    
    def get_model_cost(self, model_name: str, 
                       input_tokens: int = 0, 
                       output_tokens: int = 0) -> float:
        """
        Calculate cost for model usage
        
        Args:
            model_name: Name of the model
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Cost in USD
        """
        config = self.get_model_config(model_name)
        input_cost = (input_tokens / 1000) * config.cost_per_1k_input
        output_cost = (output_tokens / 1000) * config.cost_per_1k_output
        return input_cost + output_cost
    
    def update_model(self, model_name: str, **kwargs):
        """
        Update model configuration
        
        Args:
            model_name: Name of the model
            **kwargs: Configuration updates
        """
        if model_name not in self.model_configs:
            raise ModelNotFoundError(f"Model not found: {model_name}")
        
        config = self.model_configs[model_name]
        for key, value in kwargs.items():
            if hasattr(config, key):
                setattr(config, key, value)
        
        self.logger.info("model_updated", name=model_name, updates=kwargs)
    
    def enable_model(self, model_name: str):
        """Enable a model"""
        self.update_model(model_name, enabled=True)
        self.models[model_name] = self._create_model(self.model_configs[model_name])
    
    def disable_model(self, model_name: str):
        """Disable a model"""
        self.update_model(model_name, enabled=False)
        if model_name in self.models:
            del self.models[model_name]
    
    def get_model_stats(self) -> Dict[str, Any]:
        """Get statistics about available models"""
        return {
            "total_models": len(self.model_configs),
            "available_models": len(self.models),
            "models": {
                name: {
                    "provider": config.provider,
                    "capabilities": config.capabilities,
                    "weight": config.weight,
                    "enabled": config.enabled,
                }
                for name, config in self.model_configs.items()
            }
        }
