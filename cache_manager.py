import time
import hashlib
import json
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

class CacheManager:
    """
    Simple in-memory cache with TTL support
    Can be easily replaced with Redis for production
    """
    
    def __init__(self, default_ttl: int = 300):  # 5 minutes default
        self.cache = {}
        self.default_ttl = default_ttl
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'evictions': 0
        }
    
    def _generate_key(self, query: str, **kwargs) -> str:
        """Generate cache key from query and parameters"""
        key_data = {'query': query.lower().strip(), **kwargs}
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, query: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Get cached result"""
        key = self._generate_key(query, **kwargs)
        
        if key in self.cache:
            entry = self.cache[key]
            if time.time() < entry['expires_at']:
                self.stats['hits'] += 1
                return entry['data']
            else:
                # Expired, remove it
                del self.cache[key]
                self.stats['evictions'] += 1
        
        self.stats['misses'] += 1
        return None
    
    def set(self, query: str, data: Dict[str, Any], ttl: Optional[int] = None, **kwargs) -> None:
        """Cache result with TTL"""
        key = self._generate_key(query, **kwargs)
        ttl = ttl or self.default_ttl
        
        self.cache[key] = {
            'data': data,
            'expires_at': time.time() + ttl,
            'created_at': time.time()
        }
        self.stats['sets'] += 1
    
    def clear(self) -> None:
        """Clear all cached data"""
        self.cache.clear()
        self.stats = {'hits': 0, 'misses': 0, 'sets': 0, 'evictions': 0}
    
    def cleanup_expired(self) -> int:
        """Remove expired entries and return count"""
        now = time.time()
        expired_keys = [
            key for key, entry in self.cache.items() 
            if now >= entry['expires_at']
        ]
        
        for key in expired_keys:
            del self.cache[key]
            self.stats['evictions'] += 1
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = (self.stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            **self.stats,
            'hit_rate_percent': round(hit_rate, 2),
            'cache_size': len(self.cache),
            'memory_usage_mb': round(len(str(self.cache)) / 1024 / 1024, 2)
        }
    
    def get_cache_info(self) -> Dict[str, Any]:
        """Get detailed cache information"""
        now = time.time()
        entries = []
        
        for key, entry in self.cache.items():
            entries.append({
                'key': key[:8] + '...',  # Truncated for privacy
                'age_seconds': round(now - entry['created_at'], 1),
                'expires_in_seconds': round(entry['expires_at'] - now, 1),
                'size_bytes': len(str(entry['data']))
            })
        
        return {
            'total_entries': len(entries),
            'entries': sorted(entries, key=lambda x: x['age_seconds'], reverse=True)[:10],  # Top 10
            'stats': self.get_stats()
        }


# Global cache instance
search_cache = CacheManager(default_ttl=600)  # 10 minutes for search results

