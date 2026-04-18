"""
Example 1: Basic Multi-Model Generation
"""
import asyncio
from llm_orchestration import Orchestrator
from llm_orchestration.config.settings import load_config, OrchestratorConfig, ModelConfig


async def basic_example():
    """Generate response using multiple models"""
    
    # Create configuration
    config = OrchestratorConfig(
        models={
            "gpt-3.5": ModelConfig(
                name="gpt-3.5",
                provider="openai",
                model_id="gpt-3.5-turbo",
                cost_per_1k_input=0.0015,
                cost_per_1k_output=0.002,
                enabled=True,
            ),
            "gpt-4": ModelConfig(
                name="gpt-4",
                provider="openai",
                model_id="gpt-4",
                cost_per_1k_input=0.03,
                cost_per_1k_output=0.06,
                enabled=True,
                weight=2.0,
            ),
        },
        selection_strategy="cost_aware",
        fusion_strategy="voting",
        budget_limit=100.0,
    )
    
    # Initialize orchestrator
    orchestrator = Orchestrator(config)
    
    # Generate response
    response = await orchestrator.generate(
        prompt="Explain quantum computing in simple terms",
        models=["gpt-3.5", "gpt-4"],
        use_fusion=True,
    )
    
    print("=" * 60)
    print("Basic Multi-Model Generation Example")
    print("=" * 60)
    print(f"\nPrompt: Explain quantum computing in simple terms\n")
    print(f"Response:\n{response.content}\n")
    print(f"Request ID: {response.request_id}")
    print(f"Models Used: {response.model_used}")
    print(f"Confidence: {response.confidence:.1%}")
    print(f"Execution Time: {response.metadata.execution_time:.2f}s")
    print(f"Total Cost: ${response.metadata.total_cost:.4f}")
    print(f"Cache Hit: {response.metadata.cache_hit}")


if __name__ == "__main__":
    asyncio.run(basic_example())
