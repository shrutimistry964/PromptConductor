"""
Redis-based cache manager for LLM responses and metadata
"""
import json
import hashlib
from typing import Optional, Any, Dict
from datetime import datetime, timedelta
import redis
import structlog
from pydantic import BaseModel


class CacheEntry(BaseModel):
    """Cache entry model"""
    key: str
    value: Any
    created_at: datetime
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = {}


class CacheManager:
    """Manages caching with Redis"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, 
                 db: int = 0, password: Optional[str] = None, 
                 ttl: int = 3600, key_prefix: str = "llm_orch:"):
        """
        Initialize cache manager
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Redis password
            ttl: Default TTL in seconds
            key_prefix: Prefix for all keys
        """
        self.redis_client = redis.Redis(
            host=host, port=port, db=db, 
            password=password, decode_responses=True
        )
        self.ttl = ttl
        self.key_prefix = key_prefix
        self.logger = structlog.get_logger(__name__)
        
    def _make_key(self, key: str) -> str:
        """Create prefixed cache key"""
        return f"{self.key_prefix}{key}"
    
    def _hash_input(self, *args, **kwargs) -> str:
        """Generate hash for input arguments"""
        content = f"{str(args)}{str(sorted(kwargs.items()))}"
        return hashlib.md5(content.encode()).hexdigest()
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        try:
            prefixed_key = self._make_key(key)
            value = self.redis_client.get(prefixed_key)
            
            if value:
                self.logger.info("cache_hit", key=key)
                return json.loads(value)
            
            self.logger.info("cache_miss", key=key)
            return None
        except Exception as e:
            self.logger.error("cache_get_error", error=str(e), key=key)
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None,
                  metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Optional TTL override
            metadata: Optional metadata
            
        Returns:
            True if successful
        """
        try:
            prefixed_key = self._make_key(key)
            ttl = ttl or self.ttl
            
            cache_entry = CacheEntry(
                key=key,
                value=value,
                created_at=datetime.now(),
                expires_at=datetime.now() + timedelta(seconds=ttl),
                metadata=metadata or {}
            )
            
            self.redis_client.setex(
                prefixed_key,
                ttl,
                cache_entry.model_dump_json()
            )
            
            self.logger.info("cache_set", key=key, ttl=ttl)
            return True
        except Exception as e:
            self.logger.error("cache_set_error", error=str(e), key=key)
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete value from cache
        
        Args:
            key: Cache key
            
        Returns:
            True if successful
        """
        try:
            prefixed_key = self._make_key(key)
            deleted = self.redis_client.delete(prefixed_key)
            self.logger.info("cache_delete", key=key, deleted=deleted)
            return bool(deleted)
        except Exception as e:
            self.logger.error("cache_delete_error", error=str(e), key=key)
            return False
    
    async def clear(self, pattern: Optional[str] = None) -> int:
        """
        Clear cache entries
        
        Args:
            pattern: Optional pattern to match (e.g., "llm_orch:*")
            
        Returns:
            Number of keys deleted
        """
        try:
            pattern = pattern or f"{self.key_prefix}*"
            keys = self.redis_client.keys(pattern)
            
            if keys:
                deleted = self.redis_client.delete(*keys)
                self.logger.info("cache_clear", pattern=pattern, deleted=deleted)
                return deleted
            
            return 0
        except Exception as e:
            self.logger.error("cache_clear_error", error=str(e))
            return 0
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            info = self.redis_client.info()
            return {
                "used_memory": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "total_commands": info.get("total_commands_processed"),
            }
        except Exception as e:
            self.logger.error("cache_stats_error", error=str(e))
            return {}
    
    async def health_check(self) -> bool:
        """Check if Redis connection is healthy"""
        try:
            self.redis_client.ping()
            return True
        except Exception as e:
            self.logger.error("cache_health_check_failed", error=str(e))
            return False
