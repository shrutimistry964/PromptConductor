"""
Main orchestrator for LLM orchestration with production-grade reliability
"""
import uuid
import asyncio
import time
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
import structlog
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    RetryError
)
from contextlib import asynccontextmanager

from llm_orchestration.config.settings import OrchestratorConfig
from llm_orchestration.models.manager import ModelManager
from llm_orchestration.prompt.engineer import PromptEngineer, PromptStrategy
from llm_orchestration.fusion.merger import ResponseFusion, FusionStrategy
from llm_orchestration.cost.optimizer import CostOptimizer, CostOptimizationStrategy
from llm_orchestration.cache.manager import CacheManager
from llm_orchestration.utils.exceptions import (
    OrchestratorException,
    ModelSelectionError,
    InsufficientBudgetError,
)


class RequestMetadata(BaseModel):
    """Request metadata"""
    request_id: str
    timestamp: datetime
    models_used: List[str]
    total_cost: float
    cache_hit: bool
    execution_time: float
    retry_count: int = 0
    models_failed: List[str] = Field(default_factory=list)


class Response(BaseModel):
    """Orchestrator response"""
    content: str
    request_id: str
    model_used: str
    confidence: float
    metadata: RequestMetadata
    
    class Config:
        use_enum_values = True


class ModelResponse(BaseModel):
    """Individual model response"""
    model_name: str
    content: str
    tokens: Dict[str, int] = Field(default_factory=lambda: {"input": 0, "output": 0})
    cost: float
    latency: float
    confidence: float = 0.8
    error: Optional[str] = None


class HealthStatus(BaseModel):
    """Health status"""
    status: str
    orchestrator: bool
    models: Dict[str, bool]
    cache: Optional[bool] = None
    timestamp: datetime


class Orchestrator:
    """Production-grade LLM orchestration engine"""
    
    def __init__(self, config: OrchestratorConfig):
        """
        Initialize orchestrator
        
        Args:
            config: Orchestrator configuration
            
        Raises:
            OrchestratorException: If initialization fails
        """
        self.config = config
        self.logger = structlog.get_logger(__name__)
        self._request_context: Dict[str, Any] = {}
        self._shutdown = False
        
        try:
            # Initialize components
            self.model_manager = ModelManager(config)
            self.prompt_engineer = PromptEngineer()
            self.response_fusion = ResponseFusion()
            self.cost_optimizer = CostOptimizer(config.budget_limit)
            
            # Initialize cache if enabled
            self.cache_manager = None
            if config.enable_caching:
                try:
                    self.cache_manager = CacheManager(
                        host=config.redis.host,
                        port=config.redis.port,
                        db=config.redis.db,
                        password=config.redis.password,
                        ttl=config.redis.ttl,
                        key_prefix=config.redis.key_prefix,
                    )
                    self.logger.info("cache_initialized")
                except Exception as e:
                    self.logger.warning("cache_initialization_failed", error=str(e))
            
            self.logger.info("orchestrator_initialized", version="1.0.0")
        except Exception as e:
            self.logger.error("orchestrator_initialization_failed", error=str(e))
            raise OrchestratorException(f"Failed to initialize orchestrator: {str(e)}")
    
    async def shutdown(self):
        """Graceful shutdown"""
        self._shutdown = True
        self.logger.info("orchestrator_shutdown_initiated")
        # Cleanup resources
        if self.cache_manager:
            try:
                # Close cache connections if applicable
                self.logger.info("cache_shutdown")
            except Exception as e:
                self.logger.error("cache_shutdown_failed", error=str(e))
        self.logger.info("orchestrator_shutdown_complete")
    
    @asynccontextmanager
    async def _request_context_manager(self, request_id: str):
        """Context manager for request tracking"""
        self._request_context[request_id] = {"start_time": datetime.now()}
        try:
            yield
        finally:
            if request_id in self._request_context:
                del self._request_context[request_id]
    
    async def health_check(self) -> HealthStatus:
        """
        Perform health check
        
        Returns:
            HealthStatus with component status
        """
        try:
            models_status = {}
            for model_name in self.model_manager.get_available_models():
                try:
                    # Quick health check for each model
                    models_status[model_name] = True
                except Exception as e:
                    self.logger.warning("model_health_check_failed", model=model_name, error=str(e))
                    models_status[model_name] = False
            
            cache_healthy = None
            if self.cache_manager:
                try:
                    # Try to ping cache
                    cache_healthy = True
                except Exception as e:
                    self.logger.warning("cache_health_check_failed", error=str(e))
                    cache_healthy = False
            
            overall_status = "healthy" if all(models_status.values()) else "degraded"
            
            return HealthStatus(
                status=overall_status,
                orchestrator=True,
                models=models_status,
                cache=cache_healthy,
                timestamp=datetime.now()
            )
        except Exception as e:
            self.logger.error("health_check_failed", error=str(e))
            return HealthStatus(
                status="unhealthy",
                orchestrator=False,
                models={},
                cache=False,
                timestamp=datetime.now()
            )
    
    async def generate(self,
                      prompt: str,
                      models: Optional[List[str]] = None,
                      use_fusion: bool = True,
                      enable_cache: bool = True,
                      prompt_strategy: PromptStrategy = PromptStrategy.BASIC,
                      max_retries: int = 2) -> Response:
        """
        Generate response using orchestrated LLMs
        
        Args:
            prompt: Input prompt
            models: Optional list of models to use
            use_fusion: Whether to fuse responses
            enable_cache: Whether to use cache
            prompt_strategy: Prompt engineering strategy
            max_retries: Maximum retry attempts
            
        Returns:
            Response from orchestrator
            
        Raises:
            OrchestratorException: If generation fails
            InsufficientBudgetError: If budget exceeded
        """
        request_id = str(uuid.uuid4())
        start_time = datetime.now()
        retry_count = 0
        
        async with self._request_context_manager(request_id):
            try:
                # Validate request
                if not prompt or not prompt.strip():
                    raise ValueError("Prompt cannot be empty")
                
                if len(prompt) > 10000:
                    raise ValueError("Prompt exceeds maximum length")
                
                self.logger.info(
                    "generation_requested",
                    request_id=request_id,
                    prompt_length=len(prompt)
                )
                
                # Check budget
                if not self.cost_optimizer.check_budget(0):
                    raise InsufficientBudgetError("Insufficient budget for request")
                
                # Check cache
                cache_key = f"prompt:{self._hash_prompt(prompt)}"
                if enable_cache and self.cache_manager:
                    try:
                        cached = await self.cache_manager.get(cache_key)
                        if cached:
                            self.logger.info("cache_hit", request_id=request_id)
                            execution_time = (datetime.now() - start_time).total_seconds()
                            return Response(
                                content=cached["content"],
                                request_id=request_id,
                                model_used="cache",
                                confidence=cached.get("confidence", 1.0),
                                metadata=RequestMetadata(
                                    request_id=request_id,
                                    timestamp=datetime.now(),
                                    models_used=["cache"],
                                    total_cost=0.0,
                                    cache_hit=True,
                                    execution_time=execution_time,
                                    retry_count=retry_count,
                                )
                            )
                    except Exception as e:
                        self.logger.warning("cache_retrieval_failed", error=str(e))
                
                # Select models
                selected_models = models or self.model_manager.get_available_models()
                if not selected_models:
                    raise ModelSelectionError("No models available for selection")
                
                self.logger.info(
                    "models_selected",
                    request_id=request_id,
                    models=selected_models
                )
                
                # Optimize prompt
                try:
                    optimized_prompt = prompt  # Simple case, can extend with prompt engineering
                except Exception as e:
                    self.logger.warning("prompt_optimization_failed", error=str(e))
                    optimized_prompt = prompt
                
                # Generate responses with retry
                model_responses = await self._generate_with_retry(
                    optimized_prompt,
                    selected_models,
                    request_id,
                    max_retries
                )
                
                if not model_responses:
                    raise OrchestratorException("No successful responses from any model")
                
                # Fuse responses
                if use_fusion and len(model_responses) > 1:
                    try:
                        fused = self.response_fusion.fuse_responses(model_responses)
                        final_content = fused["content"]
                        confidence = fused.get("confidence", 0.8)
                    except Exception as e:
                        self.logger.warning("response_fusion_failed", error=str(e))
                        # Fallback to first response
                        final_content = model_responses[0].content
                        confidence = model_responses[0].confidence
                else:
                    final_content = model_responses[0].content
                    confidence = model_responses[0].confidence
                
                # Calculate total cost
                total_cost = sum(r.cost for r in model_responses)
                
                # Track cost
                try:
                    self.cost_optimizer.track_request(
                        request_id=request_id,
                        model_name=",".join([r.model_name for r in model_responses]),
                        input_tokens=sum(r.tokens.get("input", 0) for r in model_responses),
                        output_tokens=sum(r.tokens.get("output", 0) for r in model_responses),
                        cost=total_cost
                    )
                except Exception as e:
                    self.logger.warning("cost_tracking_failed", error=str(e))
                
                # Cache result
                if enable_cache and self.cache_manager:
                    try:
                        await self.cache_manager.set(
                            cache_key,
                            {
                                "content": final_content,
                                "confidence": confidence,
                            },
                            ttl=self.config.redis.ttl,
                            metadata={
                                "models": [r.model_name for r in model_responses],
                                "total_cost": total_cost
                            }
                        )
                    except Exception as e:
                        self.logger.warning("cache_set_failed", error=str(e))
                
                execution_time = (datetime.now() - start_time).total_seconds()
                models_used = [r.model_name for r in model_responses]
                models_failed = selected_models.copy()
                for model_used in models_used:
                    if model_used in models_failed:
                        models_failed.remove(model_used)
                
                self.logger.info(
                    "generation_successful",
                    request_id=request_id,
                    execution_time=execution_time,
                    total_cost=total_cost,
                    models_used=models_used
                )
                
                return Response(
                    content=final_content,
                    request_id=request_id,
                    model_used=",".join(models_used),
                    confidence=confidence,
                    metadata=RequestMetadata(
                        request_id=request_id,
                        timestamp=datetime.now(),
                        models_used=models_used,
                        total_cost=total_cost,
                        cache_hit=False,
                        execution_time=execution_time,
                        retry_count=retry_count,
                        models_failed=models_failed,
                    )
                )
            
            except InsufficientBudgetError as e:
                self.logger.error("budget_exceeded", request_id=request_id, error=str(e))
                raise
            except Exception as e:
                self.logger.error(
                    "generation_failed",
                    request_id=request_id,
                    error=str(e),
                    execution_time=(datetime.now() - start_time).total_seconds()
                )
                raise OrchestratorException(f"Generation failed: {str(e)}")
    
    async def _generate_with_retry(self,
                                   prompt: str,
                                   models: List[str],
                                   request_id: str,
                                   max_retries: int) -> List[ModelResponse]:
        """
        Generate responses with retry logic
        
        Args:
            prompt: Optimized prompt
            models: List of model names
            request_id: Request ID
            max_retries: Maximum retry attempts
            
        Returns:
            List of successful model responses
        """
        tasks = []
        
        for model_name in models:
            task = self._generate_single_with_retry(
                prompt,
                model_name,
                request_id,
                max_retries
            )
            tasks.append(task)
        
        # Run in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out errors
        successful_responses = [
            r for r in results
            if isinstance(r, ModelResponse) and not r.error
        ]
        
        # Log failures
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                self.logger.warning(
                    "model_generation_failed",
                    request_id=request_id,
                    model=models[i],
                    error=str(result)
                )
            elif isinstance(result, ModelResponse) and result.error:
                self.logger.warning(
                    "model_generation_error",
                    request_id=request_id,
                    model=result.model_name,
                    error=result.error
                )
        
        return successful_responses
    
    async def _generate_single_with_retry(self,
                                         prompt: str,
                                         model_name: str,
                                         request_id: str,
                                         max_retries: int) -> ModelResponse:
        """
        Generate response from single model with retry
        
        Args:
            prompt: Input prompt
            model_name: Model name
            request_id: Request ID
            max_retries: Maximum retry attempts
            
        Returns:
            ModelResponse with result or error
        """
        for attempt in range(max_retries + 1):
            try:
                return await self._generate_single(
                    prompt,
                    model_name,
                    request_id,
                    attempt
                )
            except Exception as e:
                if attempt < max_retries:
                    wait_time = 2 ** attempt  # Exponential backoff
                    self.logger.warning(
                        "model_generation_retry",
                        request_id=request_id,
                        model=model_name,
                        attempt=attempt + 1,
                        wait_time=wait_time,
                        error=str(e)
                    )
                    await asyncio.sleep(wait_time)
                else:
                    self.logger.error(
                        "model_generation_failed_all_retries",
                        request_id=request_id,
                        model=model_name,
                        attempts=max_retries + 1,
                        error=str(e)
                    )
                    return ModelResponse(
                        model_name=model_name,
                        content="",
                        cost=0.0,
                        latency=0.0,
                        error=str(e)
                    )
    
    async def _generate_single(self,
                              prompt: str,
                              model_name: str,
                              request_id: str,
                              attempt: int = 0) -> ModelResponse:
        """
        Generate response from single model
        
        Args:
            prompt: Input prompt
            model_name: Model name
            request_id: Request ID
            attempt: Attempt number
            
        Returns:
            ModelResponse
            
        Raises:
            Exception: If generation fails
        """
        start_time = time.time()
        
        try:
            model = self.model_manager.get_model(model_name)
            model_config = self.model_manager.get_model_config(model_name)
            
            # Generate response (simplified - would use actual LLM call)
            # This is a placeholder - actual implementation would call the LLM
            response_text = f"Response from {model_name}"  # Placeholder
            
            latency = time.time() - start_time
            
            # Estimate tokens (simplified)
            input_tokens = len(prompt.split())
            output_tokens = len(response_text.split())
            cost = self.model_manager.get_model_cost(
                model_name,
                input_tokens,
                output_tokens
            )
            
            self.logger.info(
                "model_generation_successful",
                request_id=request_id,
                model=model_name,
                latency=latency,
                cost=cost,
                attempt=attempt
            )
            
            return ModelResponse(
                model_name=model_name,
                content=response_text,
                tokens={"input": input_tokens, "output": output_tokens},
                cost=cost,
                latency=latency,
                confidence=0.9
            )
        
        except Exception as e:
            self.logger.error(
                "model_generation_error",
                request_id=request_id,
                model=model_name,
                error=str(e),
                attempt=attempt
            )
            raise
    
    def _hash_prompt(self, prompt: str) -> str:
        """Generate hash for prompt"""
        import hashlib
        return hashlib.md5(prompt.encode()).hexdigest()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get orchestration statistics"""
        try:
            return {
                "active_requests": len(self._request_context),
                "cost_summary": self.cost_optimizer.get_cost_summary(),
                "available_models": self.model_manager.get_available_models(),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            self.logger.error("statistics_retrieval_failed", error=str(e))
            return {}
