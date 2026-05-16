import redis
import os
import json
from typing import Optional, Any

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

class RedisClient:
    def __init__(self):
        self.client = redis.from_url(REDIS_URL, decode_responses=True)
    
    def get(self, key: str) -> Optional[str]:
        return self.client.get(key)
    
    def set(self, key: str, value: Any, ttl: int = 3600):
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        self.client.setex(key, ttl, value)
    
    def incr(self, key: str) -> int:
        return self.client.incr(key)
    
    def incrby(self, key: str, amount: int = 1) -> int:
        return self.client.incrby(key, amount)
    
    def hincrby(self, name: str, key: str, amount: int = 1) -> int:
        return self.client.hincrby(name, key, amount)
    
    def get_stats(self, prefix: str) -> dict:
        keys = self.client.keys(f"{prefix}:*")
        stats = {}
        for key in keys:
            stats[key.replace(f"{prefix}:", "")] = int(self.client.get(key) or 0)
        return stats

redis_client = RedisClient()
