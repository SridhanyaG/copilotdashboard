import os
import json
import logging
import time
from typing import Any, Optional, Dict
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class InMemoryCache:
    def __init__(self):
        self.default_ttl = int(os.getenv("CACHE_TTL", 3600))
        self._cache: Dict[str, Dict[str, Any]] = {}
        logger.info("Using in-memory cache")
    
    def is_available(self) -> bool:
        """Check if cache is available"""
        return True
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            if key in self._cache:
                item = self._cache[key]
                if time.time() < item['expires_at']:
                    return item['value']
                else:
                    # Expired, remove it
                    del self._cache[key]
            return None
        except Exception as e:
            logger.error(f"Error getting from cache: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        try:
            ttl = ttl or self.default_ttl
            expires_at = time.time() + ttl
            self._cache[key] = {
                'value': value,
                'expires_at': expires_at
            }
            return True
        except Exception as e:
            logger.error(f"Error setting cache: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache"""
        try:
            if key in self._cache:
                del self._cache[key]
            return True
        except Exception as e:
            logger.error(f"Error deleting from cache: {e}")
            return False
    
    async def clear_pattern(self, pattern: str) -> bool:
        """Clear all keys matching pattern"""
        try:
            keys_to_delete = [key for key in self._cache.keys() if pattern in key]
            for key in keys_to_delete:
                del self._cache[key]
            return True
        except Exception as e:
            logger.error(f"Error clearing cache pattern: {e}")
            return False
    
    def get_cache_stats(self) -> dict:
        """Get cache statistics"""
        try:
            # Clean expired entries
            current_time = time.time()
            expired_keys = [key for key, item in self._cache.items() if current_time >= item['expires_at']]
            for key in expired_keys:
                del self._cache[key]
            
            return {
                "status": "available",
                "total_keys": len(self._cache),
                "type": "in-memory"
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return {"status": "error", "error": str(e)}

# Alias for backward compatibility
RedisCache = InMemoryCache
