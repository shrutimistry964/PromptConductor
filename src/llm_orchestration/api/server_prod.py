"""
Production-grade FastAPI REST API for LLM Orchestration Layer
"""
import time
import uuid
from fastapi import (
    FastAPI, HTTPException, Request, Depends, Query,
    status, Header
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZIPMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
import uvicorn
import structlog
from functools import lru_cache

from llm_orchestration.config.settings import OrchestratorConfig, load_config
from llm_orchestration.core.orchestrator import Orchestrator, PromptStrategy
from llm_orchestration.utils.logging import setup_logging
from llm_orchestration.utils.exceptions import (
    OrchestratorException,
    InsufficientBudgetError,
)


# Setup logging
setup_logging()
logger = structlog.get_logger(__name__)


# ============ Request/Response Models ============

class GenerateRequest(BaseModel):
    """Generate request model with validation"""
    prompt: str = Field(..., min_length=1, max_length=10000, description="Input prompt")
    models: Optional[List[str]] = Field(None, description="List of models to use")
    use_fusion: bool = Field(True, description="Whether to fuse responses")
    enable_cache: bool = Field(True, description="Whether to cache results")
    prompt_strategy: str = Field("basic", description="Prompt engineering strategy")
    max_retries: int = Field(2, ge=0, le=5, description="Maximum retries")
    
    @validator('prompt')
    def validate_prompt(cls, v):
        """Validate prompt is not just whitespace"""
        if not v.strip():
            raise ValueError("Prompt cannot be empty or whitespace")
        return v.strip()


class GenerateResponse(BaseModel):
    """Generate response model"""
    content: str
    request_id: str
    model_used: str
    confidence: float
    execution_time: float
    total_cost: float
    cache_hit: bool
    timestamp: datetime


class HealthResponse(BaseModel):
    """Health check response"""
    status: str  # healthy, degraded, unhealthy
    version: str
    timestamp: datetime
    components: Dict[str, Any]


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: str
    request_id: Optional[str]
    timestamp: datetime


class ModelInfo(BaseModel):
    """Model information"""
    name: str
    provider: str
    model_id: str
    enabled: bool
    capabilities: List[str]
    cost_per_1k_input: float
    cost_per_1k_output: float
    weight: float


class StatisticsResponse(BaseModel):
    """Statistics response"""
    active_requests: int
    available_models: List[str]
    total_cost: float
    timestamp: datetime


# ============ Dependency Injection ============

def get_config() -> OrchestratorConfig:
    """Get cached configuration"""
    return _get_config()


@lru_cache(maxsize=1)
def _get_config() -> OrchestratorConfig:
    """Load and cache configuration"""
    return load_config()


# ============ Middleware ============

async def add_request_id(request: Request, call_next):
    """Add request ID to all requests"""
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id
    
    # Add request timing
    request.state.start_time = time.time()
    
    response = await call_next(request)
    
    # Add request duration to response headers
    duration = time.time() - request.state.start_time
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = str(duration)
    
    return response


async def validate_api_key(
    x_api_key: Optional[str] = Header(None),
    config: OrchestratorConfig = Depends(get_config)
):
    """Validate API key if required"""
    if config.api_key_required and not x_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required"
        )
    return True


# ============ Exception Handlers ============

async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "unhandled_exception",
        request_id=request_id,
        error=str(exc),
        exc_type=type(exc).__name__
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "detail": str(exc),
            "request_id": request_id,
            "timestamp": datetime.now().isoformat(),
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation exceptions"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning(
        "validation_error",
        request_id=request_id,
        errors=exc.errors()
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": exc.errors(),
            "request_id": request_id,
            "timestamp": datetime.now().isoformat(),
        }
    )


# ============ App Factory ============

def create_app(config: Optional[OrchestratorConfig] = None) -> FastAPI:
    """
    Create and configure FastAPI application
    
    Args:
        config: Optional orchestrator configuration
        
    Returns:
        Configured FastAPI application
    """
    if config is None:
        config = load_config()
    
    app = FastAPI(
        title="LLM Orchestration Layer API",
        description="Production-grade API for orchestrating multiple LLMs",
        version="1.0.0",
        docs_url="/docs",
        openapi_url="/openapi.json",
    )
    
    # Add middleware
    
    # 1. Request timing and ID middleware
    app.middleware("http")(add_request_id)
    
    # 2. Trusted hosts middleware
    trusted_hosts = config.cors_origins if config.cors_origins else ["*"]
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=trusted_hosts)
    
    # 3. CORS middleware with restricted origins
    cors_origins = config.cors_origins if config.cors_origins else ["*"]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-API-Key", "X-Request-ID"],
        max_age=600,
    )
    
    # 4. GZIP compression middleware
    app.add_middleware(GZIPMiddleware, minimum_size=1000)
    
    # Add exception handlers
    app.add_exception_handler(Exception, general_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    
    # Initialize orchestrator
    orchestrator: Optional[Orchestrator] = None
    
    # ============ Lifecycle Events ============
    
    @app.on_event("startup")
    async def startup():
        """Initialize on startup"""
        nonlocal orchestrator
        logger.info("api_startup", config={"host": config.api_host, "port": config.api_port})
        
        try:
            orchestrator = Orchestrator(config)
            health = await orchestrator.health_check()
            
            if health.status == "unhealthy":
                logger.error("orchestrator_startup_failed", health=health.dict())
                raise Exception("Orchestrator failed health check")
            
            logger.info("api_startup_complete")
        except Exception as e:
            logger.error("api_startup_failed", error=str(e))
            raise
    
    @app.on_event("shutdown")
    async def shutdown():
        """Cleanup on shutdown"""
        logger.info("api_shutdown")
        
        if orchestrator:
            try:
                await orchestrator.shutdown()
            except Exception as e:
                logger.error("orchestrator_shutdown_error", error=str(e))
        
        logger.info("api_shutdown_complete")
    
    # ============ Health & Info Endpoints ============
    
    @app.get("/health", response_model=HealthResponse)
    async def health_check():
        """
        Health check endpoint
        
        Returns:
            HealthResponse with component status
        """
        if orchestrator is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Orchestrator not initialized"
            )
        
        try:
            health = await orchestrator.health_check()
            
            return HealthResponse(
                status=health.status,
                version="1.0.0",
                timestamp=datetime.now(),
                components={
                    "orchestrator": health.orchestrator,
                    "cache": health.cache,
                    "models": health.models,
                }
            )
        except Exception as e:
            logger.error("health_check_failed", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Health check failed"
            )
    
    @app.get("/info")
    async def info():
        """Get API information"""
        return {
            "name": "LLM Orchestration Layer API",
            "version": "1.0.0",
            "docs": "/docs",
            "openapi": "/openapi.json",
        }
    
    # ============ Model Endpoints ============
    
    @app.get("/models", response_model=List[ModelInfo])
    async def list_models():
        """
        List available models
        
        Returns:
            List of available models
        """
        if orchestrator is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Orchestrator not initialized"
            )
        
        try:
            models = []
            for model_name in orchestrator.model_manager.get_available_models():
                config_obj = orchestrator.model_manager.get_model_config(model_name)
                models.append(
                    ModelInfo(
                        name=model_name,
                        provider=config_obj.provider,
                        model_id=config_obj.model_id,
                        enabled=config_obj.enabled,
                        capabilities=config_obj.capabilities,
                        cost_per_1k_input=config_obj.cost_per_1k_input,
                        cost_per_1k_output=config_obj.cost_per_1k_output,
                        weight=config_obj.weight,
                    )
                )
            
            return models
        except Exception as e:
            logger.error("list_models_failed", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to list models"
            )
    
    @app.get("/models/{model_name}", response_model=ModelInfo)
    async def get_model_info(model_name: str):
        """
        Get specific model information
        
        Args:
            model_name: Name of the model
            
        Returns:
            Model information
        """
        if orchestrator is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Orchestrator not initialized"
            )
        
        try:
            config_obj = orchestrator.model_manager.get_model_config(model_name)
            
            return ModelInfo(
                name=model_name,
                provider=config_obj.provider,
                model_id=config_obj.model_id,
                enabled=config_obj.enabled,
                capabilities=config_obj.capabilities,
                cost_per_1k_input=config_obj.cost_per_1k_input,
                cost_per_1k_output=config_obj.cost_per_1k_output,
                weight=config_obj.weight,
            )
        except Exception as e:
            logger.error("get_model_failed", model=model_name, error=str(e))
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model not found: {model_name}"
            )
    
    # ============ Generation Endpoint ============
    
    @app.post("/generate", response_model=GenerateResponse)
    async def generate(
        request: GenerateRequest,
        api_key_valid: bool = Depends(validate_api_key),
    ):
        """
        Generate response from orchestrated LLMs
        
        Args:
            request: Generate request
            api_key_valid: API key validation result
            
        Returns:
            GenerateResponse with content and metadata
        """
        if orchestrator is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Orchestrator not initialized"
            )
        
        request_id = str(uuid.uuid4())
        
        try:
            logger.info(
                "generation_request_received",
                request_id=request_id,
                prompt_length=len(request.prompt),
                models=request.models
            )
            
            # Convert prompt strategy string to enum
            try:
                prompt_strategy = PromptStrategy[request.prompt_strategy.upper()]
            except KeyError:
                prompt_strategy = PromptStrategy.BASIC
            
            # Generate response
            response = await orchestrator.generate(
                prompt=request.prompt,
                models=request.models,
                use_fusion=request.use_fusion,
                enable_cache=request.enable_cache,
                prompt_strategy=prompt_strategy,
                max_retries=request.max_retries,
            )
            
            logger.info(
                "generation_request_completed",
                request_id=request_id,
                execution_time=response.metadata.execution_time,
                total_cost=response.metadata.total_cost,
            )
            
            return GenerateResponse(
                content=response.content,
                request_id=response.request_id,
                model_used=response.model_used,
                confidence=response.confidence,
                execution_time=response.metadata.execution_time,
                total_cost=response.metadata.total_cost,
                cache_hit=response.metadata.cache_hit,
                timestamp=datetime.now(),
            )
        
        except InsufficientBudgetError as e:
            logger.warning("budget_exceeded", request_id=request_id, error=str(e))
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="Insufficient budget for request"
            )
        except OrchestratorException as e:
            logger.error("orchestration_error", request_id=request_id, error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Orchestration failed: {str(e)}"
            )
        except Exception as e:
            logger.error("generation_failed", request_id=request_id, error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Generation failed"
            )
    
    # ============ Statistics Endpoint ============
    
    @app.get("/statistics", response_model=StatisticsResponse)
    async def get_statistics():
        """
        Get orchestration statistics
        
        Returns:
            Statistics about current operations
        """
        if orchestrator is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Orchestrator not initialized"
            )
        
        try:
            stats = orchestrator.get_statistics()
            
            return StatisticsResponse(
                active_requests=stats.get("active_requests", 0),
                available_models=stats.get("available_models", []),
                total_cost=stats.get("cost_summary", {}).get("total_cost", 0.0),
                timestamp=datetime.now(),
            )
        except Exception as e:
            logger.error("statistics_failed", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve statistics"
            )
    
    return app


def main():
    """Main entry point"""
    config = load_config()
    app = create_app(config)
    
    logger.info(
        "starting_api_server",
        host=config.api_host,
        port=config.api_port,
        workers=config.api_workers
    )
    
    uvicorn.run(
        app,
        host=config.api_host,
        port=config.api_port,
        workers=config.api_workers,
        log_level=config.log_level.lower(),
    )


if __name__ == "__main__":
    main()
