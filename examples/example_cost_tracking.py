"""
Example 4: Cost Tracking and Optimization
"""
from llm_orchestration.cost.optimizer import CostOptimizer, CostOptimizationStrategy
from datetime import datetime


def cost_tracking_example():
    """Demonstrate cost tracking and optimization"""
    
    optimizer = CostOptimizer(budget_limit=100.0)
    
    print("=" * 60)
    print("Cost Tracking and Optimization Example")
    print("=" * 60)
    
    # Simulate multiple requests
    print("\nSimulating requests...\n")
    
    requests = [
        ("request-1", "gpt-4", 500, 200, 0.025),
        ("request-2", "gpt-3.5", 300, 150, 0.0008),
        ("request-3", "claude-3", 400, 180, 0.015),
        ("request-4", "gpt-4", 600, 250, 0.030),
        ("request-5", "gpt-3.5", 250, 100, 0.0006),
    ]
    
    for req_id, model, input_tokens, output_tokens, cost in requests:
        metric = optimizer.track_request(req_id, model, input_tokens, output_tokens, cost)
        print(f"Request {req_id}: {model} - Cost: ${cost:.4f}")
    
    # Example 1: Budget Check
    print("\n" + "-" * 60)
    print("1. Budget Status")
    print("-" * 60)
    status = optimizer.get_budget_status()
    print(f"Budget Limit: ${status['budget_limit']:.2f}")
    print(f"Current Cost: ${status['current_cost']:.2f}")
    print(f"Remaining: ${status['remaining']:.2f}")
    print(f"Usage: {status['usage_percentage']:.1f}%")
    
    # Example 2: Cost Summary
    print("\n" + "-" * 60)
    print("2. Cost Summary")
    print("-" * 60)
    summary = optimizer.get_cost_summary()
    print(f"Total Cost: ${summary['total_cost']:.4f}")
    print(f"Total Requests: {summary['request_count']}")
    print(f"Average Cost per Request: ${summary['avg_cost']:.4f}")
    print(f"Total Tokens: {summary['total_tokens']}")
    print(f"Cost per 1K Tokens: ${summary['cost_per_token']:.4f}")
    
    # Example 3: Model Costs
    print("\n" + "-" * 60)
    print("3. Costs by Model")
    print("-" * 60)
    model_costs = optimizer.get_model_costs()
    for model, data in model_costs.items():
        print(f"{model}:")
        print(f"  Total Cost: ${data['cost']:.4f}")
        print(f"  Requests: {data['requests']}")
        print(f"  Total Tokens: {data['tokens']}")
    
    # Example 4: Model Selection
    print("\n" + "-" * 60)
    print("4. Model Selection Strategies")
    print("-" * 60)
    
    available_models = {
        "gpt-4": 0.95,
        "gpt-3.5": 0.75,
        "claude-3": 0.90,
    }
    
    strategies = [
        ("Cost-First", CostOptimizationStrategy.COST_FIRST),
        ("Cost-Balanced", CostOptimizationStrategy.COST_BALANCED),
        ("Quality-First", CostOptimizationStrategy.QUALITY_FIRST),
    ]
    
    for name, strategy in strategies:
        selected = optimizer.select_optimal_model(available_models, strategy)
        print(f"{name}: {selected}")
    
    # Example 5: Budget Enforcement
    print("\n" + "-" * 60)
    print("5. Budget Enforcement")
    print("-" * 60)
    
    small_optimizer = CostOptimizer(budget_limit=0.01)
    
    if small_optimizer.check_budget(0.02):
        print("✓ Within budget")
    else:
        print("✗ Budget exceeded - would be rejected")
    
    # Example 6: Export Metrics
    print("\n" + "-" * 60)
    print("6. Export Metrics")
    print("-" * 60)
    
    export_path = "/tmp/metrics.json"
    optimizer.export_metrics(export_path)
    print(f"✓ Metrics exported to {export_path}")


if __name__ == "__main__":
    cost_tracking_example()
