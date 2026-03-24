import json
import logging
import asyncio
from typing import Any, Callable, Optional
from functools import wraps

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

from config import settings

logger = logging.getLogger(__name__)

class SmartCache:
    """
    Enterprise-grade caching layer. 
    Attempts to connect to Redis. If Redis is down or unavailable, 
    it falls safely back to a local Python dictionary acting as an in-memory cache,
    ensuring the application never crashes.
    """
    def __init__(self):
        self.redis_client = None
        self.local_cache = {}
        
        if REDIS_AVAILABLE and settings.REDIS_URL:
            try:
                # Setup Async Redis Client
                self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
            except Exception as e:
                logger.warning(f"Failed to initialize Redis client: {e}. Falling back to local memory cache.")
                self.redis_client = None

    async def get(self, key: str) -> Optional[Any]:
        if self.redis_client:
            try:
                val = await self.redis_client.get(key)
                return json.loads(val) if val else None
            except Exception as e:
                pass # Redis might be down temporarily, fallback to local
        
        # Local Fallback
        entry = self.local_cache.get(key)
        if entry:
            if asyncio.get_event_loop().time() > entry['expires_at']:
                del self.local_cache[key]
                return None
            return entry['value']
        return None

    async def set(self, key: str, value: Any, ttl_seconds: int = 3600):
        if self.redis_client:
            try:
                await self.redis_client.setex(key, ttl_seconds, json.dumps(value))
                return
            except Exception as e:
                pass # Fallback to local
                
        # Local Fallback
        self.local_cache[key] = {
            'value': value,
            'expires_at': asyncio.get_event_loop().time() + ttl_seconds
        }

smart_cache = SmartCache()

def with_cache(prefix: str, ttl_seconds: int = 3600):
    """
    Decorator to automatically cache asynchronous API functions.
    Requires the first parameter of the function to be a unique identifier or the function to have simple string/int args.
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Create a deterministic cache key based on function arguments
            key_parts = [prefix]
            for arg in args:
                if hasattr(arg, 'dict'): # Pydantic model
                    key_parts.append(str(arg.dict()))
                else:
                    key_parts.append(str(arg))
            for k, v in sorted(kwargs.items()):
                key_parts.append(f"{k}:{v}")
                
            cache_key = ":".join(key_parts).replace(" ", "_")
            
            # 1. Try Cache
            cached_result = await smart_cache.get(cache_key)
            if cached_result is not None:
                # Add a flag to let the system know it was a lightning-fast cache hit
                if isinstance(cached_result, dict):
                    cached_result['_cache_hit'] = True
                return cached_result
                
            # 2. Execute Function
            result = await func(*args, **kwargs)
            
            # 3. Save to Cache
            # Convert Pydantic models to dict for easy JSON serialization in Redis
            to_cache = result.dict() if hasattr(result, 'dict') else result
            await smart_cache.set(cache_key, to_cache, ttl_seconds)
            
            return result
        return wrapper
    return decorator
