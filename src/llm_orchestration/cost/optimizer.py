"""
Cost optimization and tracking
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from enum import Enum
from pydantic import BaseModel
import structlog
from llm_orchestration.utils.exceptions import InsufficientBudgetError


class CostMetric(BaseModel):
    """Cost tracking metric"""
    timestamp: datetime
    model_name: str
    input_tokens: int
    output_tokens: int
    cost: float
    request_id: str


class CostOptimizationStrategy(str, Enum):
    """Cost optimization strategies"""
    COST_FIRST = "cost_first"  # Always use cheapest model
    COST_BALANCED = "cost_balanced"  # Balance cost and quality
    QUALITY_FIRST = "quality_first"  # Prioritize quality
    LATENCY_FIRST = "latency_first"  # Prioritize speed


class CostOptimizer:
    """Manages cost tracking and optimization"""
    
    def __init__(self, budget_limit: float = 100.0):
        """
        Initialize cost optimizer
        
        Args:
            budget_limit: Daily budget limit in USD
        """
        self.budget_limit = budget_limit
        self.current_cost = 0.0
        self.metrics: List[CostMetric] = []
        self.logger = structlog.get_logger(__name__)
        self.last_reset = datetime.now()
    
    def track_request(self, request_id: str, model_name: str,
                      input_tokens: int, output_tokens: int,
                      cost: float) -> CostMetric:
        """
        Track request cost
        
        Args:
            request_id: Request ID
            model_name: Model used
            input_tokens: Input token count
            output_tokens: Output token count
            cost: Request cost in USD
            
        Returns:
            CostMetric instance
        """
        metric = CostMetric(
            timestamp=datetime.now(),
            model_name=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            request_id=request_id,
        )
        
        self.metrics.append(metric)
        self.current_cost += cost
        
        self.logger.info(
            "cost_tracked",
            request_id=request_id,
            model_name=model_name,
            cost=cost,
            total_cost=self.current_cost
        )
        
        return metric
    
    def check_budget(self, estimated_cost: float = 0.0) -> bool:
        """
        Check if request fits in budget
        
        Args:
            estimated_cost: Estimated cost of request
            
        Returns:
            True if within budget
        """
        total = self.current_cost + estimated_cost
        
        if total > self.budget_limit:
            self.logger.warning(
                "budget_exceeded",
                current_cost=self.current_cost,
                estimated_cost=estimated_cost,
                budget_limit=self.budget_limit
            )
            return False
        
        return True
    
    def enforce_budget(self, estimated_cost: float = 0.0) -> None:
        """
        Enforce budget limit
        
        Args:
            estimated_cost: Estimated cost
            
        Raises:
            InsufficientBudgetError: If budget exceeded
        """
        if not self.check_budget(estimated_cost):
            raise InsufficientBudgetError(
                f"Budget limit ({self.budget_limit}) would be exceeded. "
                f"Current: {self.current_cost}, Estimated: {estimated_cost}"
            )
    
    def get_cost_summary(self, model_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get cost summary
        
        Args:
            model_name: Optional model to filter
            
        Returns:
            Cost summary dictionary
        """
        metrics = self.metrics
        if model_name:
            metrics = [m for m in metrics if m.model_name == model_name]
        
        if not metrics:
            return {
                "total_cost": 0.0,
                "request_count": 0,
                "avg_cost": 0.0,
                "total_tokens": 0,
            }
        
        total_cost = sum(m.cost for m in metrics)
        total_tokens = sum(m.input_tokens + m.output_tokens for m in metrics)
        
        return {
            "total_cost": total_cost,
            "request_count": len(metrics),
            "avg_cost": total_cost / len(metrics),
            "total_tokens": total_tokens,
            "cost_per_token": total_cost / total_tokens if total_tokens > 0 else 0,
        }
    
    def get_model_costs(self) -> Dict[str, Dict[str, Any]]:
        """Get costs broken down by model"""
        model_costs = {}
        
        for metric in self.metrics:
            if metric.model_name not in model_costs:
                model_costs[metric.model_name] = {
                    "cost": 0.0,
                    "requests": 0,
                    "tokens": 0,
                }
            
            model_costs[metric.model_name]["cost"] += metric.cost
            model_costs[metric.model_name]["requests"] += 1
            model_costs[metric.model_name]["tokens"] += (
                metric.input_tokens + metric.output_tokens
            )
        
        return model_costs
    
    def get_budget_status(self) -> Dict[str, Any]:
        """Get budget status"""
        remaining = self.budget_limit - self.current_cost
        usage_percentage = (self.current_cost / self.budget_limit * 100) if self.budget_limit > 0 else 0
        
        return {
            "budget_limit": self.budget_limit,
            "current_cost": self.current_cost,
            "remaining": remaining,
            "usage_percentage": usage_percentage,
            "last_reset": self.last_reset.isoformat(),
        }
    
    def select_optimal_model(self, available_models: Dict[str, float],
                            strategy: CostOptimizationStrategy = CostOptimizationStrategy.COST_BALANCED) -> str:
        """
        Select optimal model based on cost
        
        Args:
            available_models: Dict of model name -> quality score
            strategy: Selection strategy
            
        Returns:
            Selected model name
        """
        if strategy == CostOptimizationStrategy.COST_FIRST:
            return min(available_models.keys(), key=lambda m: self._get_model_cost(m))
        elif strategy == CostOptimizationStrategy.QUALITY_FIRST:
            return max(available_models.keys(), key=lambda m: available_models[m])
        elif strategy == CostOptimizationStrategy.COST_BALANCED:
            return self._select_balanced(available_models)
        else:
            return next(iter(available_models.keys()))
    
    def _select_balanced(self, available_models: Dict[str, float]) -> str:
        """Select model balancing cost and quality"""
        best_model = None
        best_score = -1
        
        for model, quality in available_models.items():
            cost = self._get_model_cost(model)
            # Score: higher is better (quality more important, but consider cost)
            score = quality - (cost * 0.1)
            if score > best_score:
                best_score = score
                best_model = model
        
        return best_model or next(iter(available_models.keys()))
    
    def _get_model_cost(self, model_name: str) -> float:
        """Get average cost for model"""
        costs = self.get_model_costs()
        if model_name in costs and costs[model_name]["requests"] > 0:
            return costs[model_name]["cost"] / costs[model_name]["requests"]
        return 0.0
    
    def reset_daily_budget(self) -> None:
        """Reset daily budget tracking"""
        self.current_cost = 0.0
        self.metrics = []
        self.last_reset = datetime.now()
        self.logger.info("budget_reset", timestamp=self.last_reset.isoformat())
    
    def export_metrics(self, filepath: str) -> None:
        """
        Export metrics to file
        
        Args:
            filepath: Path to export file
        """
        import json
        
        data = {
            "summary": self.get_cost_summary(),
            "budget_status": self.get_budget_status(),
            "model_costs": self.get_model_costs(),
            "metrics": [
                {
                    "timestamp": m.timestamp.isoformat(),
                    "model_name": m.model_name,
                    "cost": m.cost,
                    "tokens": m.input_tokens + m.output_tokens,
                }
                for m in self.metrics
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.logger.info("metrics_exported", filepath=filepath)
