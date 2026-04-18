"""
FastAPI REST API for LLM Orchestration Layer
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import structlog
from datetime import datetime

from llm_orchestration.config.settings import OrchestratorConfig, load_config
from llm_orchestration.core.orchestrator import Orchestrator
from llm_orchestration.utils.logging import setup_logging


# Setup logging
setup_logging()
logger = structlog.get_logger(__name__)


class GenerateRequest(BaseModel):
    """Generate request model"""
    prompt: str
    models: Optional[List[str]] = None
    use_fusion: bool = True
    prompt_strategy: str = "basic"


class GenerateResponse(BaseModel):
    """Generate response model"""
    content: str
    request_id: str
    model_used: str
    confidence: float
    execution_time: float
    total_cost: float
    cache_hit: bool


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    orchestrator: Dict[str, Any]
    timestamp: datetime


class StatsResponse(BaseModel):
    """Statistics response"""
    models: Dict[str, Any]
    cost: Dict[str, Any]
    timestamp: datetime


def create_app(config: Optional[OrchestratorConfig] = None) -> FastAPI:
    """
    Create FastAPI application
    
    Args:
        config: Optional orchestrator configuration
        
    Returns:
        FastAPI application
    """
    if config is None:
        config = load_config()
    
    app = FastAPI(
        title="LLM Orchestration Layer API",
        description="Production-grade API for orchestrating multiple LLMs",
        version="1.0.0",
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Initialize orchestrator
    orchestrator = Orchestrator(config)
    
    @app.on_event("startup")
    async def startup():
        """Startup event"""
        logger.info("api_startup")
        health = await orchestrator.health_check()
        if not health.get("orchestrator"):
            logger.error("orchestrator_unhealthy")
            raise Exception("Orchestrator initialization failed")
    
    @app.on_event("shutdown")
    async def shutdown():
        """Shutdown event"""
        logger.info("api_shutdown")
    
    @app.get("/health", response_model=HealthResponse)
    async def health_check():
        """Health check endpoint"""
        health = await orchestrator.health_check()
        return HealthResponse(
            status="healthy" if health.get("orchestrator") else "unhealthy",
            orchestrator=health,
            timestamp=datetime.now(),
        )
    
    @app.post("/generate", response_model=GenerateResponse)
    async def generate(request: GenerateRequest):
        """Generate response from LLMs"""
        try:
            response = await orchestrator.generate(
                prompt=request.prompt,
                models=request.models,
                use_fusion=request.use_fusion,
                prompt_strategy=request.prompt_strategy,
            )
            
            return GenerateResponse(
                content=response.content,
                request_id=response.request_id,
                model_used=response.model_used,
                confidence=response.confidence,
                execution_time=response.metadata.execution_time,
                total_cost=response.metadata.total_cost,
                cache_hit=response.metadata.cache_hit,
            )
        except Exception as e:
            logger.error("generation_failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/models")
    async def list_models():
        """List available models"""
        try:
            models = orchestrator.model_manager.get_available_models()
            return {
                "models": models,
                "count": len(models),
            }
        except Exception as e:
            logger.error("list_models_failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/models/{model_name}")
    async def get_model_info(model_name: str):
        """Get model information"""
        try:
            config = orchestrator.model_manager.get_model_config(model_name)
            return config.dict()
        except Exception as e:
            logger.error("get_model_info_failed", error=str(e))
            raise HTTPException(status_code=404, detail=str(e))
    
    @app.get("/stats", response_model=StatsResponse)
    async def get_stats():
        """Get orchestrator statistics"""
        try:
            stats = orchestrator.get_stats()
            return StatsResponse(
                models=stats["models"],
                cost=stats["cost"],
                timestamp=datetime.now(),
            )
        except Exception as e:
            logger.error("stats_failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/cost/summary")
    async def get_cost_summary(model: Optional[str] = Query(None)):
        """Get cost summary"""
        try:
            summary = orchestrator.cost_optimizer.get_cost_summary(model)
            return summary
        except Exception as e:
            logger.error("cost_summary_failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/cost/status")
    async def get_cost_status():
        """Get budget status"""
        try:
            status = orchestrator.cost_optimizer.get_budget_status()
            return status
        except Exception as e:
            logger.error("cost_status_failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/cache/clear")
    async def clear_cache():
        """Clear cache"""
        try:
            if orchestrator.cache_manager:
                count = await orchestrator.cache_manager.clear()
                return {"cleared": count}
            return {"cleared": 0}
        except Exception as e:
            logger.error("cache_clear_failed", error=str(e))
            raise HTTPException(status_code=500, detail=str(e))
    
    return app


def run_api(config: Optional[OrchestratorConfig] = None, 
            host: str = "0.0.0.0", 
            port: int = 8000):
    """
    Run API server
    
    Args:
        config: Optional orchestrator configuration
        host: Server host
        port: Server port
    """
    app = create_app(config)
    uvicorn.run(app, host=host, port=port)
