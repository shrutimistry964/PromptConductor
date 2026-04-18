"""
Exceptions for LLM Orchestration Layer
"""

class OrchestratorException(Exception):
    """Base exception for orchestrator"""
    pass

class ModelSelectionError(OrchestratorException):
    """Raised when model selection fails"""
    pass

class PromptEngineeringError(OrchestratorException):
    """Raised when prompt engineering fails"""
    pass

class ResponseFusionError(OrchestratorException):
    """Raised when response fusion fails"""
    pass

class CostOptimizationError(OrchestratorException):
    """Raised when cost optimization fails"""
    pass

class CacheError(OrchestratorException):
    """Raised when cache operations fail"""
    pass

class DistributedProcessingError(OrchestratorException):
    """Raised when distributed processing fails"""
    pass

class ConfigurationError(OrchestratorException):
    """Raised when configuration is invalid"""
    pass

class ModelNotFoundError(ModelSelectionError):
    """Raised when requested model is not found"""
    pass

class InsufficientBudgetError(CostOptimizationError):
    """Raised when insufficient budget for request"""
    pass
