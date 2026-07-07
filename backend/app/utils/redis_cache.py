import hashlib
from typing import Dict, Any, Optional

class RedisCacheSimulator:
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._hits = 0
        self._misses = 0

    def _hash_key(self, text: str) -> str:
        return hashlib.sha256(text.strip().lower().encode('utf-8')).hexdigest()

    def get(self, query_text: str) -> Optional[Dict[str, Any]]:
        key = self._hash_key(query_text)
        if key in self._cache:
            self._hits += 1
            print(f"[CACHE HIT] Returning cached suggestion for query hash {key[:10]}...")
            return self._cache[key]
        self._misses += 1
        return None

    def set(self, query_text: str, data: Dict[str, Any]):
        key = self._hash_key(query_text)
        self._cache[key] = data
        print(f"[CACHE SET] Caching suggestion output for query hash {key[:10]}...")

    def clear(self):
        self._cache.clear()

    @property
    def metrics(self) -> Dict[str, int]:
        return {
            "hits": self._hits,
            "misses": self._misses,
            "size": len(self._cache)
        }

cache_instance = RedisCacheSimulator()
