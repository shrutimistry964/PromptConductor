"""
Example 5: REST API Usage
"""
import requests
import json
import asyncio


async def api_example():
    """Demonstrate REST API usage"""
    
    BASE_URL = "http://localhost:8000"
    
    print("=" * 60)
    print("LLM Orchestration REST API Example")
    print("=" * 60)
    
    # Example 1: Health Check
    print("\n1. Health Check")
    print("-" * 60)
    try:
        response = requests.get(f"{BASE_URL}/health")
        health = response.json()
        print(f"Status: {health['status']}")
        print(f"Orchestrator: {health['orchestrator']}")
    except Exception as e:
        print(f"Error: {e}")
        return
    
    # Example 2: List Models
    print("\n2. List Available Models")
    print("-" * 60)
    try:
        response = requests.get(f"{BASE_URL}/models")
        models = response.json()
        print(f"Available Models: {models['count']}")
        for model in models['models']:
            print(f"  - {model}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 3: Get Model Info
    print("\n3. Get Model Information")
    print("-" * 60)
    try:
        response = requests.get(f"{BASE_URL}/models/gpt-4")
        model_info = response.json()
        print(f"Model: {model_info['name']}")
        print(f"Provider: {model_info['provider']}")
        print(f"Cost per 1K input: ${model_info['cost_per_1k_input']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 4: Generate Response
    print("\n4. Generate Response")
    print("-" * 60)
    try:
        payload = {
            "prompt": "What is machine learning?",
            "models": ["gpt-4"],
            "use_fusion": False,
            "prompt_strategy": "basic"
        }
        
        response = requests.post(
            f"{BASE_URL}/generate",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        result = response.json()
        print(f"Request ID: {result['request_id']}")
        print(f"Model Used: {result['model_used']}")
        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Execution Time: {result['execution_time']:.2f}s")
        print(f"Total Cost: ${result['total_cost']:.4f}")
        print(f"\nResponse:\n{result['content']}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 5: Get Statistics
    print("\n5. Get Statistics")
    print("-" * 60)
    try:
        response = requests.get(f"{BASE_URL}/stats")
        stats = response.json()
        print(f"Available Models: {stats['models']['available_models']}")
        print(f"Current Cost: ${stats['cost']['current_cost']:.2f}")
        print(f"Budget Remaining: ${stats['cost']['remaining']:.2f}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 6: Get Cost Summary
    print("\n6. Cost Summary")
    print("-" * 60)
    try:
        response = requests.get(f"{BASE_URL}/cost/summary")
        summary = response.json()
        print(f"Total Cost: ${summary['total_cost']:.4f}")
        print(f"Total Requests: {summary['request_count']}")
        print(f"Average Cost: ${summary['avg_cost']:.4f}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Example 7: Budget Status
    print("\n7. Budget Status")
    print("-" * 60)
    try:
        response = requests.get(f"{BASE_URL}/cost/status")
        status = response.json()
        print(f"Budget Limit: ${status['budget_limit']:.2f}")
        print(f"Current Cost: ${status['current_cost']:.2f}")
        print(f"Usage: {status['usage_percentage']:.1f}%")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 60)
    print("API Examples Complete")
    print("=" * 60)


if __name__ == "__main__":
    print("Make sure the API server is running: python -m llm_orchestration.api.server")
    print()
    asyncio.run(api_example())
