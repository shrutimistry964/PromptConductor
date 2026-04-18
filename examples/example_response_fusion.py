"""
Example 3: Response Fusion Strategies
"""
from llm_orchestration.fusion.merger import ResponseFusion, FusionStrategy


def response_fusion_example():
    """Demonstrate response fusion strategies"""
    
    fusion = ResponseFusion()
    
    # Sample responses from multiple models
    responses = [
        {
            "content": "Machine learning is a subset of AI that enables systems to learn from data.",
            "model": "gpt-3.5",
            "confidence": 0.85,
        },
        {
            "content": "Machine learning is a branch of artificial intelligence focused on learning patterns from data.",
            "model": "gpt-4",
            "confidence": 0.92,
        },
        {
            "content": "ML enables computers to learn and improve from experience without explicit programming.",
            "model": "claude",
            "confidence": 0.88,
        },
    ]
    
    print("=" * 60)
    print("Response Fusion Strategies Example")
    print("=" * 60)
    
    print("\nInput Responses:")
    for i, resp in enumerate(responses, 1):
        print(f"{i}. [{resp['model']}] {resp['content']}")
        print(f"   Confidence: {resp['confidence']:.0%}")
    
    # Example 1: Voting
    print("\n" + "-" * 60)
    print("1. Voting Fusion Strategy")
    print("-" * 60)
    voting_result = fusion.fuse(responses, strategy=FusionStrategy.VOTING)
    print(f"Selected Response: {voting_result.content}")
    print(f"Confidence: {voting_result.confidence:.1%}")
    print(f"Metadata: {voting_result.metadata}")
    
    # Example 2: Averaging
    print("\n" + "-" * 60)
    print("2. Averaging Fusion Strategy")
    print("-" * 60)
    averaging_result = fusion.fuse(responses, strategy=FusionStrategy.AVERAGING)
    print(f"Selected Response: {averaging_result.content}")
    print(f"Confidence: {averaging_result.confidence:.1%}")
    
    # Example 3: Weighted
    print("\n" + "-" * 60)
    print("3. Weighted Fusion Strategy")
    print("-" * 60)
    weights = {
        "gpt-3.5": 1.0,
        "gpt-4": 2.0,  # Higher weight for better model
        "claude": 1.5,
    }
    weighted_result = fusion.fuse(
        responses,
        strategy=FusionStrategy.WEIGHTED,
        model_weights=weights
    )
    print(f"Selected Response: {weighted_result.content}")
    print(f"Confidence: {weighted_result.confidence:.1%}")
    print(f"Weights Used: {weights}")
    
    # Example 4: Ensemble
    print("\n" + "-" * 60)
    print("4. Ensemble Fusion Strategy")
    print("-" * 60)
    ensemble_result = fusion.fuse(responses, strategy=FusionStrategy.ENSEMBLE)
    print(f"Combined Responses:\n{ensemble_result.content}")
    print(f"Average Confidence: {ensemble_result.confidence:.1%}")
    
    # Example 5: Ranking
    print("\n" + "-" * 60)
    print("5. Response Ranking")
    print("-" * 60)
    ranked = fusion.rank_responses(responses)
    print("Ranked by Quality:")
    for i, resp in enumerate(ranked, 1):
        print(f"{i}. [{resp['model']}] Confidence: {resp['confidence']:.0%}")


if __name__ == "__main__":
    response_fusion_example()
