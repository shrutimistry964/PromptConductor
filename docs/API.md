# API Documentation

## Base URL
```
http://localhost:8000
```

## Health Check
**GET** `/health`

Check orchestrator health status.

**Response:**
```json
{
  "status": "healthy",
  "orchestrator": {
    "orchestrator": true,
    "models": true,
    "cache": true
  },
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

## Generate Response
**POST** `/generate`

Generate response from orchestrated LLMs.

**Request Body:**
```json
{
  "prompt": "What is machine learning?",
  "models": ["gpt-4", "claude-3-opus"],
  "use_fusion": true,
  "prompt_strategy": "chain_of_thought"
}
```

**Parameters:**
- `prompt` (string, required): Input prompt
- `models` (array, optional): List of model names to use
- `use_fusion` (boolean, optional): Fuse multiple responses (default: true)
- `prompt_strategy` (string, optional): Prompt optimization strategy
  - `basic` (default)
  - `chain_of_thought`
  - `few_shot`
  - `self_reflective`
  - `zero_shot`

**Response:**
```json
{
  "content": "Machine learning is...",
  "request_id": "abc123...",
  "model_used": "gpt-4,claude-3-opus",
  "confidence": 0.92,
  "execution_time": 2.34,
  "total_cost": 0.0234,
  "cache_hit": false
}
```

## List Models
**GET** `/models`

Get list of available models.

**Response:**
```json
{
  "models": ["gpt-4", "gpt-3.5-turbo", "claude-3-opus"],
  "count": 3
}
```

## Get Model Info
**GET** `/models/{model_name}`

Get information about a specific model.

**Response:**
```json
{
  "name": "gpt-4",
  "provider": "openai",
  "model_id": "gpt-4",
  "cost_per_1k_input": 0.03,
  "cost_per_1k_output": 0.06,
  "enabled": true,
  "weight": 2.0,
  "capabilities": ["accurate", "reasoning"]
}
```

## Get Statistics
**GET** `/stats`

Get orchestrator statistics.

**Response:**
```json
{
  "models": {
    "total_models": 4,
    "available_models": 4,
    "models": {
      "gpt-4": {
        "provider": "openai",
        "capabilities": ["accurate"],
        "weight": 2.0,
        "enabled": true
      }
    }
  },
  "cost": {
    "budget_limit": 100.0,
    "current_cost": 12.34,
    "remaining": 87.66,
    "usage_percentage": 12.3
  },
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

## Get Cost Summary
**GET** `/cost/summary?model=gpt-4`

Get cost summary, optionally filtered by model.

**Query Parameters:**
- `model` (string, optional): Filter by model name

**Response:**
```json
{
  "total_cost": 12.34,
  "request_count": 42,
  "avg_cost": 0.294,
  "total_tokens": 12500,
  "cost_per_token": 0.000987
}
```

## Get Budget Status
**GET** `/cost/status`

Get current budget status.

**Response:**
```json
{
  "budget_limit": 100.0,
  "current_cost": 12.34,
  "remaining": 87.66,
  "usage_percentage": 12.3,
  "last_reset": "2024-01-15T00:00:00"
}
```

## Clear Cache
**POST** `/cache/clear`

Clear all cached responses.

**Response:**
```json
{
  "cleared": 125
}
```

## Error Responses

All endpoints return appropriate HTTP status codes:

- `200`: Success
- `400`: Bad request
- `404`: Not found
- `500`: Server error

**Error Response Format:**
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Examples

### Using cURL

```bash
# Health check
curl http://localhost:8000/health

# List models
curl http://localhost:8000/models

# Generate response
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain AI",
    "models": ["gpt-4"],
    "use_fusion": false
  }'

# Get statistics
curl http://localhost:8000/stats

# Get budget status
curl http://localhost:8000/cost/status
```

### Using Python requests

```python
import requests

BASE_URL = "http://localhost:8000"

# Generate response
response = requests.post(
    f"{BASE_URL}/generate",
    json={
        "prompt": "What is AI?",
        "models": ["gpt-4"],
        "use_fusion": True
    }
)

result = response.json()
print(result['content'])
print(f"Cost: ${result['total_cost']:.4f}")
```

### Using Python async

```python
import aiohttp

async def generate():
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "http://localhost:8000/generate",
            json={
                "prompt": "What is AI?",
                "models": ["gpt-4"]
            }
        ) as resp:
            return await resp.json()
```

## Rate Limiting

Currently no rate limiting is implemented. For production, consider:
- API key-based rate limiting
- Per-IP rate limiting
- Per-model rate limiting

## Authentication

Currently no authentication is required. For production, implement:
- API key authentication
- OAuth 2.0
- JWT tokens

## CORS

CORS is enabled for all origins. For production, restrict to specific domains:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

## Webhooks

Implement webhooks for async notifications (future feature).

## Pagination

List endpoints support pagination (future feature):
- `?limit=10&offset=0`
- `?page=1&page_size=10`

## Versioning

API version: `1.0.0`

For future versions:
- `/v2/generate`
- Use Accept header: `Accept: application/vnd.llmorch.v1+json`
