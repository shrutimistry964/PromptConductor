"""
Response fusion and merging strategies
"""
from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel
import structlog
import numpy as np
from collections import Counter


class FusionStrategy(str, Enum):
    """Response fusion strategies"""
    VOTING = "voting"  # Majority voting
    AVERAGING = "averaging"  # Average scores/rankings
    WEIGHTED = "weighted"  # Weighted by model quality
    ENSEMBLE = "ensemble"  # ML-based ensemble
    CONSENSUS = "consensus"  # Requires agreement


class FusedResponse(BaseModel):
    """Fused response combining multiple models"""
    content: str
    confidence: float
    strategy: FusionStrategy
    model_responses: List[Dict[str, Any]]
    metadata: Dict[str, Any] = {}


class ResponseFusion:
    """Fuses responses from multiple models"""
    
    def __init__(self):
        """Initialize response fusion"""
        self.logger = structlog.get_logger(__name__)
    
    def fuse(self, responses: List[Dict[str, Any]], 
             strategy: FusionStrategy = FusionStrategy.VOTING,
             model_weights: Optional[Dict[str, float]] = None) -> FusedResponse:
        """
        Fuse multiple responses
        
        Args:
            responses: List of responses from different models
            strategy: Fusion strategy to use
            model_weights: Optional weights for each model
            
        Returns:
            FusedResponse with combined result
        """
        if not responses:
            raise ValueError("No responses to fuse")
        
        if strategy == FusionStrategy.VOTING:
            return self._voting_fusion(responses)
        elif strategy == FusionStrategy.AVERAGING:
            return self._averaging_fusion(responses)
        elif strategy == FusionStrategy.WEIGHTED:
            return self._weighted_fusion(responses, model_weights or {})
        elif strategy == FusionStrategy.ENSEMBLE:
            return self._ensemble_fusion(responses)
        elif strategy == FusionStrategy.CONSENSUS:
            return self._consensus_fusion(responses)
        else:
            raise ValueError(f"Unknown strategy: {strategy}")
    
    def _voting_fusion(self, responses: List[Dict[str, Any]]) -> FusedResponse:
        """Majority voting fusion"""
        contents = [r.get("content", "") for r in responses]
        
        # Simple voting: most common response
        counter = Counter(contents)
        most_common = counter.most_common(1)[0]
        
        confidence = most_common[1] / len(responses)
        
        return FusedResponse(
            content=most_common[0],
            confidence=confidence,
            strategy=FusionStrategy.VOTING,
            model_responses=responses,
            metadata={"votes": dict(counter)}
        )
    
    def _averaging_fusion(self, responses: List[Dict[str, Any]]) -> FusedResponse:
        """Averaging-based fusion"""
        # Extract scores if available
        scores = [r.get("score", 0.5) for r in responses]
        avg_score = np.mean(scores)
        
        # Use response from highest-scoring model
        best_idx = np.argmax(scores)
        content = responses[best_idx].get("content", "")
        
        return FusedResponse(
            content=content,
            confidence=float(avg_score),
            strategy=FusionStrategy.AVERAGING,
            model_responses=responses,
            metadata={"avg_score": float(avg_score), "scores": scores}
        )
    
    def _weighted_fusion(self, responses: List[Dict[str, Any]], 
                         model_weights: Dict[str, float]) -> FusedResponse:
        """Weighted fusion based on model quality"""
        total_weight = 0
        weighted_responses = []
        
        for response in responses:
            model_name = response.get("model", "unknown")
            weight = model_weights.get(model_name, 1.0)
            weighted_responses.append({
                "content": response.get("content", ""),
                "weight": weight,
            })
            total_weight += weight
        
        # Select response with highest weight
        if weighted_responses:
            best = max(weighted_responses, key=lambda x: x["weight"])
            confidence = best["weight"] / total_weight if total_weight > 0 else 0
            
            return FusedResponse(
                content=best["content"],
                confidence=confidence,
                strategy=FusionStrategy.WEIGHTED,
                model_responses=responses,
                metadata={"weights": model_weights, "total_weight": total_weight}
            )
        
        raise ValueError("No valid responses for weighted fusion")
    
    def _ensemble_fusion(self, responses: List[Dict[str, Any]]) -> FusedResponse:
        """Ensemble-based fusion using simple averaging"""
        # For now, use average of all responses (can be enhanced with ML)
        confidences = [r.get("confidence", 0.5) for r in responses]
        avg_confidence = np.mean(confidences)
        
        # Combine content
        contents = [r.get("content", "") for r in responses]
        combined_content = "\n---\n".join([
            f"Model {i+1}: {content}"
            for i, content in enumerate(contents)
        ])
        
        return FusedResponse(
            content=combined_content,
            confidence=float(avg_confidence),
            strategy=FusionStrategy.ENSEMBLE,
            model_responses=responses,
            metadata={"avg_confidence": float(avg_confidence)}
        )
    
    def _consensus_fusion(self, responses: List[Dict[str, Any]]) -> FusedResponse:
        """Consensus-based fusion requiring agreement"""
        contents = [r.get("content", "") for r in responses]
        
        # Check for consensus (>70% agreement)
        counter = Counter(contents)
        most_common = counter.most_common(1)[0]
        agreement_ratio = most_common[1] / len(responses)
        
        if agreement_ratio < 0.7:
            self.logger.warning(
                "consensus_not_reached",
                agreement_ratio=agreement_ratio
            )
        
        return FusedResponse(
            content=most_common[0],
            confidence=agreement_ratio,
            strategy=FusionStrategy.CONSENSUS,
            model_responses=responses,
            metadata={"agreement_ratio": agreement_ratio}
        )
    
    def rank_responses(self, responses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Rank responses by quality
        
        Args:
            responses: List of responses
            
        Returns:
            Ranked responses
        """
        def score_response(response: Dict[str, Any]) -> float:
            score = 0.0
            
            # Length bonus (not too short or long)
            content_len = len(response.get("content", "").split())
            if 50 < content_len < 500:
                score += 0.3
            
            # Confidence score
            score += response.get("confidence", 0.5) * 0.4
            
            # Model weight
            score += response.get("weight", 1.0) / 10.0 * 0.3
            
            return score
        
        return sorted(responses, key=score_response, reverse=True)
