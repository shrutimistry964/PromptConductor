import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface GenerateRequest {
  prompt: string;
  models?: string[];
  use_fusion?: boolean;
  enable_cache?: boolean;
  prompt_strategy?: string;
  max_retries?: number;
}

export interface GenerateResponse {
  content: string;
  request_id: string;
  model_used: string;
  confidence: number;
  execution_time: number;
  total_cost: number;
  cache_hit: boolean;
  timestamp: string;
}

export interface ModelInfo {
  name: string;
  provider: string;
  model_id: string;
  enabled: boolean;
  capabilities: string[];
  cost_per_1k_input: number;
  cost_per_1k_output: number;
  weight: number;
}

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
  components: {
    orchestrator: any;
    cache: any;
    models: any;
  };
}

export interface StatisticsResponse {
  active_requests: number;
  available_models: string[];
  total_cost: number;
  timestamp: string;
}

export const apiClient = {
  async generate(request: GenerateRequest): Promise<GenerateResponse> {
    const response = await api.post('/generate', request);
    return response.data;
  },

  async getModels(): Promise<ModelInfo[]> {
    const response = await api.get('/models');
    return response.data;
  },

  async getModel(modelName: string): Promise<ModelInfo> {
    const response = await api.get(`/models/${modelName}`);
    return response.data;
  },

  async getHealth(): Promise<HealthResponse> {
    const response = await api.get('/health');
    return response.data;
  },

  async getStatistics(): Promise<StatisticsResponse> {
    const response = await api.get('/statistics');
    return response.data;
  },

  async getCostSummary(model?: string): Promise<any> {
    const params = model ? { model } : {};
    const response = await api.get('/cost/summary', { params });
    return response.data;
  },

  async getCostStatus(): Promise<any> {
    const response = await api.get('/cost/status');
    return response.data;
  },

  async clearCache(): Promise<any> {
    const response = await api.post('/cache/clear');
    return response.data;
  },
};
