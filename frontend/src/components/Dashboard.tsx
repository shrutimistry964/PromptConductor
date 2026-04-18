'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { useToast } from '@/components/ui/use-toast';
import { 
  Brain, 
  Activity, 
  DollarSign, 
  Database, 
  Zap, 
  RefreshCw,
  Send,
  CheckCircle2,
  XCircle,
  Clock,
  TrendingUp,
  Moon,
  Sun,
  Menu,
  X,
  ChevronRight,
  Sparkles,
  BarChart3,
  Settings,
  Globe,
  Cpu,
  Shield,
  Zap as Bolt
} from 'lucide-react';
import { apiClient, ModelInfo, GenerateRequest, HealthResponse } from '@/lib/api';

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('generate');
  const [prompt, setPrompt] = useState('');
  const [selectedModels, setSelectedModels] = useState<string[]>([]);
  const [useFusion, setUseFusion] = useState(true);
  const [promptStrategy, setPromptStrategy] = useState('basic');
  const [response, setResponse] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [loadingData, setLoadingData] = useState(true);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [stats, setStats] = useState<any>(null);
  const [costStatus, setCostStatus] = useState<any>(null);
  const [darkMode, setDarkMode] = useState(true);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const { toast } = useToast();

  useEffect(() => {
    fetchAllData();
  }, []);

  const fetchAllData = async () => {
    setLoadingData(true);
    try {
      await Promise.all([
        fetchModels(),
        fetchHealth(),
        fetchStats(),
        fetchCostStatus()
      ]);
    } catch (error) {
      toast({
        title: "Error loading data",
        description: "Failed to fetch initial data",
        variant: "destructive"
      });
    } finally {
      setLoadingData(false);
    }
  };

  const fetchModels = async () => {
    try {
      const data = await apiClient.getModels();
      setModels(data);
      if (data.length > 0 && selectedModels.length === 0) {
        setSelectedModels([data[0].name]);
      }
    } catch (error) {
      toast({
        title: "Failed to fetch models",
        description: "Unable to load available models",
        variant: "destructive"
      });
    }
  };

  const fetchHealth = async () => {
    try {
      const data = await apiClient.getHealth();
      setHealth(data);
    } catch (error) {
      toast({
        title: "Health check failed",
        description: "Unable to connect to backend",
        variant: "destructive"
      });
    }
  };

  const fetchStats = async () => {
    try {
      const data = await apiClient.getStatistics();
      setStats(data);
    } catch (error) {
      console.error('Failed to fetch stats:', error);
    }
  };

  const fetchCostStatus = async () => {
    try {
      const data = await apiClient.getCostStatus();
      setCostStatus(data);
    } catch (error) {
      console.error('Failed to fetch cost status:', error);
    }
  };

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      toast({
        title: "Empty prompt",
        description: "Please enter a prompt to generate",
        variant: "destructive"
      });
      return;
    }
    
    setLoading(true);
    setResponse(null);
    
    try {
      const request: GenerateRequest = {
        prompt,
        models: selectedModels,
        use_fusion: useFusion,
        enable_cache: true,
        prompt_strategy: promptStrategy,
        max_retries: 2,
      };
      
      const result = await apiClient.generate(request);
      setResponse(result);
      fetchStats();
      fetchCostStatus();
      toast({
        title: "Generation successful",
        description: "Response generated successfully"
      });
    } catch (error: any) {
      console.error('Generation failed:', error);
      setResponse({ error: 'Failed to generate response' });
      toast({
        title: "Generation failed",
        description: error.message || "Failed to generate response",
        variant: "destructive"
      });
    } finally {
      setLoading(false);
    }
  };

  const toggleModel = (modelName: string) => {
    setSelectedModels(prev => 
      prev.includes(modelName) 
        ? prev.filter(m => m !== modelName)
        : [...prev, modelName]
    );
  };

  return (
    <div className={`min-h-screen transition-colors duration-300 ${darkMode ? 'bg-gray-950' : 'bg-gray-50'}`}>
      {/* Animated Background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className={`absolute inset-0 ${darkMode ? 'bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-gray-900 via-gray-950 to-gray-950' : 'bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-blue-50 via-white to-white'}`} />
        <div className="absolute top-0 left-1/4 w-96 h-96 bg-purple-500/10 rounded-full blur-3xl animate-pulse" />
        <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl animate-pulse delay-1000" />
      </div>

      {/* Sidebar */}
      <aside className={`fixed left-0 top-0 h-full z-40 transition-all duration-300 ${sidebarOpen ? 'w-64' : 'w-20'} ${darkMode ? 'bg-gray-900/95 backdrop-blur-xl border-r border-gray-800' : 'bg-white/95 backdrop-blur-xl border-r border-gray-200'}`}>
        <div className="p-4">
          <div className="flex items-center space-x-3">
            <div className={`p-2 rounded-xl bg-gradient-to-br from-purple-500 to-blue-500 shadow-lg ${!sidebarOpen && 'mx-auto'}`}>
              <Brain className={`h-6 w-6 text-white ${!sidebarOpen && 'h-8 w-8'}`} />
            </div>
            {sidebarOpen && (
              <motion.div 
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                className="flex-1"
              >
                <h1 className={`font-bold ${darkMode ? 'text-white' : 'text-gray-900'}`}>LLM Orchestration</h1>
                <p className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Production-grade</p>
              </motion.div>
            )}
          </div>
        </div>

        <nav className="mt-8 px-3 space-y-2">
          {[
            { id: 'generate', icon: Sparkles, label: 'Generate' },
            { id: 'models', icon: Cpu, label: 'Models' },
            { id: 'statistics', icon: BarChart3, label: 'Statistics' },
            { id: 'cost', icon: DollarSign, label: 'Cost' },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`w-full flex items-center space-x-3 px-4 py-3 rounded-xl transition-all duration-200 ${
                activeTab === item.id 
                  ? 'bg-gradient-to-r from-purple-500/20 to-blue-500/20 text-purple-400' 
                  : darkMode 
                    ? 'text-gray-400 hover:bg-gray-800 hover:text-white' 
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              } ${!sidebarOpen && 'justify-center'}`}
            >
              <item.icon className={`w-5 h-5 ${!sidebarOpen && 'w-6 h-6'}`} />
              {sidebarOpen && (
                <span className="font-medium">{item.label}</span>
              )}
              {activeTab === item.id && sidebarOpen && (
                <ChevronRight className="w-4 h-4 ml-auto" />
              )}
            </button>
          ))}
        </nav>

        <div className="absolute bottom-4 left-0 right-0 px-3">
          <button
            onClick={() => setDarkMode(!darkMode)}
            className={`w-full flex items-center justify-center space-x-3 px-4 py-3 rounded-xl transition-all duration-200 ${
              darkMode 
                ? 'bg-gray-800 text-gray-300 hover:bg-gray-700' 
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            } ${!sidebarOpen && 'justify-center'}`}
          >
            {darkMode ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            {sidebarOpen && <span className="font-medium">Toggle Theme</span>}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className={`transition-all duration-300 ${sidebarOpen ? 'ml-64' : 'ml-20'}`}>
        {/* Header */}
        <header className={`sticky top-0 z-30 backdrop-blur-xl border-b ${darkMode ? 'bg-gray-900/80 border-gray-800' : 'bg-white/80 border-gray-200'}`}>
          <div className="container mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => setSidebarOpen(!sidebarOpen)}
                  className={`p-2 rounded-lg transition-colors ${darkMode ? 'hover:bg-gray-800 text-gray-400' : 'hover:bg-gray-100 text-gray-600'}`}
                >
                  {sidebarOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
                </button>
                <div>
                  <h2 className={`text-xl font-bold ${darkMode ? 'text-white' : 'text-gray-900'}`}>{activeTab.charAt(0).toUpperCase() + activeTab.slice(1)}</h2>
                  <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Manage your LLM operations</p>
                </div>
              </div>
              <div className="flex items-center space-x-4">
                <Badge 
                  variant={health?.status === 'healthy' ? 'default' : 'destructive'}
                  className={`px-4 py-2 ${
                    health?.status === 'healthy' 
                      ? 'bg-gradient-to-r from-green-500/20 to-emerald-500/20 text-green-400 border-green-500/30' 
                      : 'bg-gradient-to-r from-red-500/20 to-rose-500/20 text-red-400 border-red-500/30'
                  }`}
                >
                  {health?.status === 'healthy' ? <CheckCircle2 className="w-3 h-3 mr-1" /> : <XCircle className="w-3 h-3 mr-1" />}
                  {health?.status || 'Unknown'}
                </Badge>
                <Button 
                  variant="outline" 
                  size="sm" 
                  onClick={() => { fetchHealth(); fetchStats(); fetchCostStatus(); }}
                  className={`relative overflow-hidden ${darkMode ? 'bg-gray-800 border-gray-700 text-gray-300 hover:bg-gray-700' : 'bg-white border-gray-300 text-gray-700 hover:bg-gray-50'}`}
                >
                  <RefreshCw className="w-4 h-4 mr-2" />
                  Refresh
                </Button>
              </div>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <div className="container mx-auto px-6 py-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >

          {activeTab === 'generate' && (
            <div className="space-y-6">
              <div className="grid lg:grid-cols-2 gap-6">
                {/* Input Section */}
                <motion.div
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.1 }}
                >
                  <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                    <CardHeader>
                      <CardTitle className={`flex items-center gap-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                        <Sparkles className="w-5 h-5 text-purple-500" />
                        Generate Response
                      </CardTitle>
                      <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                        Enter your prompt and configure model settings
                      </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <div>
                        <label className={`text-sm font-medium mb-2 block ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>Prompt</label>
                        <Textarea
                          placeholder="Enter your prompt here..."
                          value={prompt}
                          onChange={(e) => setPrompt(e.target.value)}
                          rows={6}
                          className={`resize-none ${darkMode ? 'bg-gray-800 border-gray-700 text-white placeholder-gray-500' : 'bg-gray-50 border-gray-300'}`}
                        />
                      </div>

                      <div>
                        <label className={`text-sm font-medium mb-2 block ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>Models</label>
                        <div className="flex flex-wrap gap-2">
                          {loadingData ? (
                            <>
                              <Skeleton className="h-8 w-24" />
                              <Skeleton className="h-8 w-24" />
                              <Skeleton className="h-8 w-24" />
                            </>
                          ) : (
                            models.map((model) => (
                              <motion.div
                                key={model.name}
                                whileHover={{ scale: 1.05 }}
                                whileTap={{ scale: 0.95 }}
                              >
                                <Badge
                                  variant={selectedModels.includes(model.name) ? 'default' : 'outline'}
                                  className={`cursor-pointer px-4 py-2 ${
                                    selectedModels.includes(model.name)
                                      ? 'bg-gradient-to-r from-purple-500 to-blue-500 text-white border-0'
                                      : darkMode
                                        ? 'border-gray-700 text-gray-400 hover:border-purple-500 hover:text-purple-400'
                                        : 'border-gray-300 text-gray-600 hover:border-purple-500 hover:text-purple-600'
                                  }`}
                                  onClick={() => toggleModel(model.name)}
                                >
                                  {model.name}
                                </Badge>
                              </motion.div>
                            ))
                          )}
                        </div>
                      </div>

                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className={`text-sm font-medium mb-2 block ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>Prompt Strategy</label>
                          <Select value={promptStrategy} onValueChange={setPromptStrategy}>
                            <SelectTrigger className={darkMode ? 'bg-gray-800 border-gray-700 text-white' : ''}>
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="basic">Basic</SelectItem>
                              <SelectItem value="chain_of_thought">Chain of Thought</SelectItem>
                              <SelectItem value="few_shot">Few Shot</SelectItem>
                              <SelectItem value="self_reflective">Self Reflective</SelectItem>
                            </SelectContent>
                          </Select>
                        </div>
                        <div className="flex items-center space-x-2 pt-6">
                          <input
                            type="checkbox"
                            id="fusion"
                            checked={useFusion}
                            onChange={(e) => setUseFusion(e.target.checked)}
                            className="rounded"
                          />
                          <label htmlFor="fusion" className={`text-sm font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>Use Response Fusion</label>
                        </div>
                      </div>

                      <Button 
                        onClick={handleGenerate} 
                        disabled={loading || !prompt.trim()}
                        className="w-full bg-gradient-to-r from-purple-500 to-blue-500 hover:from-purple-600 hover:to-blue-600 text-white border-0 shadow-lg shadow-purple-500/25"
                      >
                        {loading ? (
                          <>
                            <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                            Generating...
                          </>
                        ) : (
                          <>
                            <Send className="w-4 h-4 mr-2" />
                            Generate
                          </>
                        )}
                      </Button>
                    </CardContent>
                  </Card>
                </motion.div>

                {/* Response Section */}
                <motion.div
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.2 }}
                >
                  <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                    <CardHeader>
                      <CardTitle className={`flex items-center gap-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                        <Bolt className="w-5 h-5 text-yellow-500" />
                        Response
                      </CardTitle>
                      <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                        Generated response and metadata
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      {loading ? (
                        <div className="space-y-4">
                          <Skeleton className="h-32 w-full" />
                          <div className="grid grid-cols-2 gap-4">
                            <Skeleton className="h-4 w-full" />
                            <Skeleton className="h-4 w-full" />
                            <Skeleton className="h-4 w-full" />
                            <Skeleton className="h-4 w-full" />
                          </div>
                        </div>
                      ) : response ? (
                        response.error ? (
                          <div className="text-red-500 bg-red-500/10 p-4 rounded-lg border border-red-500/20">
                            {response.error}
                          </div>
                        ) : (
                          <div className="space-y-4">
                            <div className={`p-4 rounded-lg border-2 ${darkMode ? 'bg-gray-800/50 border-gray-700' : 'bg-gray-100 border-gray-300'}`}>
                              <p className={`text-sm whitespace-pre-wrap ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>{response.content}</p>
                            </div>
                            <div className="grid grid-cols-2 gap-4 text-sm">
                              {[
                                { label: 'Model', value: response.model_used },
                                { label: 'Confidence', value: `${(response.confidence * 100).toFixed(1)}%` },
                                { label: 'Execution Time', value: `${response.execution_time.toFixed(2)}s` },
                                { label: 'Cost', value: `$${response.total_cost.toFixed(4)}` },
                                { label: 'Cache Hit', value: response.cache_hit ? 'Yes' : 'No' },
                                { label: 'Request ID', value: response.request_id },
                              ].map((item) => (
                                <div key={item.label} className={`p-3 rounded-lg ${darkMode ? 'bg-gray-800/50' : 'bg-gray-100'}`}>
                                  <span className={`block text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{item.label}</span>
                                  <span className={`font-medium ${darkMode ? 'text-white' : 'text-gray-900'}`}>{item.value}</span>
                                </div>
                              ))}
                            </div>
                          </div>
                        )
                      ) : (
                        <div className={`text-center py-12 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                          <motion.div
                            initial={{ scale: 0.8, opacity: 0 }}
                            animate={{ scale: 1, opacity: 1 }}
                            transition={{ delay: 0.3 }}
                          >
                            <Brain className="w-16 h-16 mx-auto mb-4 opacity-30" />
                            <p>Enter a prompt and click Generate to see results</p>
                          </motion.div>
                        </div>
                      )}
                    </CardContent>
                  </Card>
                </motion.div>
              </div>
            </div>
          )}

          {activeTab === 'models' && (
            <div className="space-y-6">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
              >
                <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                  <CardHeader>
                    <CardTitle className={`flex items-center gap-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      <Cpu className="w-5 h-5 text-blue-500" />
                      Available Models
                    </CardTitle>
                    <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                      Manage and view available LLM models
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    {loadingData ? (
                      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                        {[1, 2, 3, 4, 5, 6].map((i) => (
                          <Card key={i} className={darkMode ? 'bg-gray-800 border-gray-700' : ''}>
                            <CardHeader>
                              <Skeleton className="h-6 w-3/4" />
                              <Skeleton className="h-4 w-1/2" />
                            </CardHeader>
                            <CardContent className="space-y-2">
                              <Skeleton className="h-4 w-full" />
                              <Skeleton className="h-4 w-full" />
                              <Skeleton className="h-4 w-full" />
                            </CardContent>
                          </Card>
                        ))}
                      </div>
                    ) : (
                      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                        {models.map((model, index) => (
                          <motion.div
                            key={model.name}
                            initial={{ opacity: 0, scale: 0.9 }}
                            animate={{ opacity: 1, scale: 1 }}
                            transition={{ delay: index * 0.05 }}
                            whileHover={{ scale: 1.02, y: -4 }}
                          >
                            <Card className={`border-2 ${darkMode ? 'bg-gray-800/50 border-gray-700 hover:border-purple-500/50' : 'bg-gray-50 border-gray-200 hover:border-purple-500/50'} transition-all duration-300`}>
                              <CardHeader>
                                <CardTitle className={`text-lg ${darkMode ? 'text-white' : 'text-gray-900'}`}>{model.name}</CardTitle>
                                <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>{model.provider}</CardDescription>
                              </CardHeader>
                              <CardContent className="space-y-2">
                                {[
                                  { label: 'Model ID', value: model.model_id },
                                  { label: 'Input Cost', value: `$${model.cost_per_1k_input}/1K` },
                                  { label: 'Output Cost', value: `$${model.cost_per_1k_output}/1K` },
                                  { label: 'Weight', value: model.weight },
                                ].map((item) => (
                                  <div key={item.label} className="flex justify-between text-sm">
                                    <span className={darkMode ? 'text-gray-400' : 'text-gray-500'}>{item.label}:</span>
                                    <span className={`font-medium ${darkMode ? 'text-white' : 'text-gray-900'}`}>{item.value}</span>
                                  </div>
                                ))}
                                <div className="flex flex-wrap gap-1 mt-2">
                                  {model.capabilities.map((cap) => (
                                    <Badge key={cap} variant="secondary" className={`text-xs ${darkMode ? 'bg-gray-700 text-gray-300' : ''}`}>
                                      {cap}
                                    </Badge>
                                  ))}
                                </div>
                                <Badge 
                                  variant={model.enabled ? 'default' : 'destructive'} 
                                  className={`mt-2 ${model.enabled ? 'bg-gradient-to-r from-green-500 to-emerald-500' : ''}`}
                                >
                                  {model.enabled ? 'Enabled' : 'Disabled'}
                                </Badge>
                              </CardContent>
                            </Card>
                          </motion.div>
                        ))}
                      </div>
                    )}
                  </CardContent>
                </Card>
              </motion.div>
            </div>
          )}

          {activeTab === 'statistics' && (
            <div className="space-y-6">
              <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4">
                {[
                  { title: 'Active Requests', value: stats?.active_requests || 0, icon: Activity, color: 'from-blue-500 to-cyan-500' },
                  { title: 'Available Models', value: stats?.available_models?.length || 0, icon: Brain, color: 'from-purple-500 to-pink-500' },
                  { title: 'Total Cost', value: `$${(stats?.total_cost || 0).toFixed(2)}`, icon: DollarSign, color: 'from-green-500 to-emerald-500' },
                  { title: 'System Status', value: health?.status || 'Unknown', icon: CheckCircle2, color: 'from-yellow-500 to-orange-500' },
                ].map((stat, index) => (
                  <motion.div
                    key={stat.title}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className={`text-sm font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{stat.title}</CardTitle>
                        <stat.icon className={`h-4 w-4 bg-gradient-to-r ${stat.color} bg-clip-text text-transparent`} />
                      </CardHeader>
                      <CardContent>
                        <div className={`text-2xl font-bold ${darkMode ? 'text-white' : 'text-gray-900'}`}>{stat.value}</div>
                      </CardContent>
                    </Card>
                  </motion.div>
                ))}
              </div>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                  <CardHeader>
                    <CardTitle className={`flex items-center gap-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      <Shield className="w-5 h-5 text-green-500" />
                      Health Status
                    </CardTitle>
                    <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                      Detailed component health information
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    {health ? (
                      <div className="space-y-4">
                        {[
                          { label: 'Orchestrator', status: health.components.orchestrator },
                          { label: 'Cache', status: health.components.cache },
                          { label: 'Models', status: Object.keys(health.components.models || {}).length + ' configured' },
                        ].map((item, index) => (
                          <motion.div
                            key={item.label}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: index * 0.1 }}
                            className={`flex items-center justify-between p-4 rounded-xl border-2 ${darkMode ? 'bg-gray-800/50 border-gray-700' : 'bg-gray-100 border-gray-300'}`}
                          >
                            <span className={`font-medium ${darkMode ? 'text-white' : 'text-gray-900'}`}>{item.label}</span>
                            <Badge variant={typeof item.status === 'boolean' ? (item.status ? 'default' : 'destructive') : 'secondary'} className={typeof item.status === 'boolean' && item.status ? 'bg-gradient-to-r from-green-500 to-emerald-500' : ''}>
                              {typeof item.status === 'boolean' ? (item.status ? 'Healthy' : 'Unhealthy') : item.status}
                            </Badge>
                          </motion.div>
                        ))}
                      </div>
                    ) : (
                      <div className={`text-center py-8 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                        Loading health status...
                      </div>
                    )}
                  </CardContent>
                </Card>
              </motion.div>
            </div>
          )}

          {activeTab === 'cost' && (
            <div className="space-y-6">
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                {[
                  { title: 'Current Cost', value: `$${(costStatus?.current_cost || 0).toFixed(2)}`, icon: DollarSign, color: 'from-green-500 to-emerald-500' },
                  { title: 'Remaining Budget', value: `$${(costStatus?.remaining || 0).toFixed(2)}`, icon: TrendingUp, color: 'from-blue-500 to-cyan-500' },
                  { title: 'Budget Used', value: `${(costStatus?.percentage_used || 0).toFixed(1)}%`, icon: Clock, color: 'from-purple-500 to-pink-500' },
                ].map((stat, index) => (
                  <motion.div
                    key={stat.title}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                  >
                    <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className={`text-sm font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{stat.title}</CardTitle>
                        <stat.icon className={`h-4 w-4 bg-gradient-to-r ${stat.color} bg-clip-text text-transparent`} />
                      </CardHeader>
                      <CardContent>
                        <div className={`text-2xl font-bold ${darkMode ? 'text-white' : 'text-gray-900'}`}>{stat.value}</div>
                      </CardContent>
                    </Card>
                  </motion.div>
                ))}
              </div>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                  <CardHeader>
                    <CardTitle className={`flex items-center gap-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      <BarChart3 className="w-5 h-5 text-purple-500" />
                      Cost by Model
                    </CardTitle>
                    <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                      Detailed cost breakdown per model
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      {Object.entries(costStatus?.model_costs || {}).map(([model, cost], index) => (
                        <motion.div
                          key={model}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: index * 0.05 }}
                          className={`flex items-center justify-between p-4 rounded-xl border-2 ${darkMode ? 'bg-gray-800/50 border-gray-700' : 'bg-gray-100 border-gray-300'}`}
                        >
                          <span className={`font-medium ${darkMode ? 'text-white' : 'text-gray-900'}`}>{model}</span>
                          <span className={`font-bold bg-gradient-to-r from-green-500 to-emerald-500 bg-clip-text text-transparent`}>${(cost as number).toFixed(4)}</span>
                        </motion.div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className={`border-2 ${darkMode ? 'bg-gray-900/50 border-gray-800' : 'bg-white/80 border-gray-200'} backdrop-blur-xl`}>
                  <CardHeader>
                    <CardTitle className={`flex items-center gap-2 ${darkMode ? 'text-white' : 'text-gray-900'}`}>
                      <Database className="w-5 h-5 text-blue-500" />
                      Cache Management
                    </CardTitle>
                    <CardDescription className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                      Clear cached responses to free up memory
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <Button 
                      variant="outline" 
                      onClick={async () => {
                        await apiClient.clearCache();
                        toast({
                          title: "Cache cleared",
                          description: "Cache has been cleared successfully"
                        });
                      }}
                      className={`border-2 ${darkMode ? 'border-gray-700 text-gray-300 hover:bg-gray-800' : 'border-gray-300 text-gray-700 hover:bg-gray-100'}`}
                    >
                      <Database className="w-4 h-4 mr-2" />
                      Clear Cache
                    </Button>
                  </CardContent>
                </Card>
              </motion.div>
            </div>
          )}
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}
