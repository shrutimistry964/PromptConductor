"""
Distributed processing using Ray
"""
import ray
from typing import List, Dict, Any, Optional
import structlog
from llm_orchestration.config.settings import RayConfig, OrchestratorConfig
from llm_orchestration.utils.exceptions import DistributedProcessingError


class RayDistributor:
    """Manages distributed processing with Ray"""
    
    def __init__(self, config: RayConfig):
        """
        Initialize Ray distributor
        
        Args:
            config: Ray configuration
        """
        self.config = config
        self.logger = structlog.get_logger(__name__)
        
        if config.enabled:
            self._initialize_ray()
    
    def _initialize_ray(self):
        """Initialize Ray cluster"""
        try:
            if self.config.address:
                # Connect to existing cluster
                ray.init(address=self.config.address, ignore_reinit_error=True)
            else:
                # Start local cluster
                ray.init(
                    num_cpus=self.config.num_cpus,
                    object_store_memory=self.config.object_store_memory,
                    dashboard_port=self.config.dashboard_port,
                    ignore_reinit_error=True,
                )
            
            self.logger.info("ray_initialized", config=self.config.dict())
        except Exception as e:
            self.logger.error("ray_initialization_failed", error=str(e))
            raise DistributedProcessingError(f"Failed to initialize Ray: {str(e)}")
    
    def shutdown(self):
        """Shutdown Ray"""
        if self.config.enabled and ray.is_initialized():
            ray.shutdown()
            self.logger.info("ray_shutdown")
    
    @staticmethod
    def create_remote_task(func, *args, **kwargs):
        """
        Create remote task
        
        Args:
            func: Function to execute remotely
            *args: Arguments
            **kwargs: Keyword arguments
            
        Returns:
            Remote object reference
        """
        if not ray.is_initialized():
            raise DistributedProcessingError("Ray not initialized")
        
        return ray.remote(func).remote(*args, **kwargs)
    
    @staticmethod
    def get_result(ref):
        """
        Get result from remote task
        
        Args:
            ref: Object reference from remote task
            
        Returns:
            Result
        """
        if not ray.is_initialized():
            raise DistributedProcessingError("Ray not initialized")
        
        return ray.get(ref)
    
    @staticmethod
    def wait_for_results(refs, num_returns=None):
        """
        Wait for multiple remote tasks
        
        Args:
            refs: List of object references
            num_returns: Number of tasks to wait for
            
        Returns:
            Tuple of (ready_refs, remaining_refs)
        """
        if not ray.is_initialized():
            raise DistributedProcessingError("Ray not initialized")
        
        num_returns = num_returns or len(refs)
        return ray.wait(refs, num_returns=num_returns)
    
    def get_status(self) -> Dict[str, Any]:
        """Get Ray cluster status"""
        try:
            if not ray.is_initialized():
                return {"status": "not_initialized"}
            
            resources = ray.cluster_resources()
            return {
                "status": "running",
                "resources": resources,
                "nodes": len(ray.nodes()),
            }
        except Exception as e:
            self.logger.error("status_check_failed", error=str(e))
            return {"status": "error", "error": str(e)}


class ParallelTaskExecutor:
    """Executes tasks in parallel using Ray"""
    
    def __init__(self, distributor: RayDistributor):
        """
        Initialize executor
        
        Args:
            distributor: RayDistributor instance
        """
        self.distributor = distributor
        self.logger = structlog.get_logger(__name__)
    
    def execute_parallel(self, tasks: List[Dict[str, Any]]) -> List[Any]:
        """
        Execute tasks in parallel
        
        Args:
            tasks: List of tasks with 'func' and 'args' keys
            
        Returns:
            List of results
        """
        if not self.distributor.config.enabled:
            # Execute sequentially if Ray not enabled
            return [task["func"](*task.get("args", [])) for task in tasks]
        
        try:
            refs = []
            for task in tasks:
                ref = ray.remote(task["func"]).remote(*task.get("args", []))
                refs.append(ref)
            
            results = ray.get(refs)
            self.logger.info("tasks_executed", count=len(results))
            return results
        
        except Exception as e:
            self.logger.error("parallel_execution_failed", error=str(e))
            raise DistributedProcessingError(f"Failed to execute tasks: {str(e)}")
    
    def execute_with_timeout(self, tasks: List[Dict[str, Any]], 
                            timeout: int = 60) -> Dict[str, Any]:
        """
        Execute tasks with timeout
        
        Args:
            tasks: List of tasks
            timeout: Timeout in seconds
            
        Returns:
            Results and timeouts
        """
        if not self.distributor.config.enabled:
            return {
                "results": [task["func"](*task.get("args", [])) for task in tasks],
                "timed_out": []
            }
        
        try:
            refs = [ray.remote(task["func"]).remote(*task.get("args", [])) for task in tasks]
            
            remaining_refs = refs[:]
            results = {}
            
            while remaining_refs:
                ready_refs, remaining_refs = ray.wait(remaining_refs, timeout=timeout)
                
                for ref in ready_refs:
                    results[refs.index(ref)] = ray.get(ref)
                
                if remaining_refs:
                    self.logger.warning("tasks_timed_out", count=len(remaining_refs))
            
            return {
                "results": [results.get(i) for i in range(len(refs))],
                "timed_out": len(refs) - len(results),
            }
        
        except Exception as e:
            self.logger.error("timeout_execution_failed", error=str(e))
            raise
