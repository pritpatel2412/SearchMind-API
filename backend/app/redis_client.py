import time
try:
    import redis.asyncio as redis
except ImportError:
    redis = None

from typing import Optional
from app.config import settings

_redis_client = None
_redis_circuit_open_until: float = 0.0

def is_redis_circuit_open() -> bool:
    global _redis_circuit_open_until
    return time.time() < _redis_circuit_open_until

def trip_redis_circuit(cooldown_seconds: float = 30.0):
    global _redis_circuit_open_until, _redis_client
    _redis_circuit_open_until = time.time() + cooldown_seconds
    _redis_client = None

async def get_redis():
    """Get or create a global async Redis client instance with decoding enabled."""
    global _redis_client
    if redis is None or is_redis_circuit_open():
        return None
    if _redis_client is None:
        _redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            max_connections=20,
            socket_timeout=0.5,
            socket_connect_timeout=0.5,
            retry_on_timeout=False
        )
    return _redis_client

async def close_redis() -> None:
    """Close the global async Redis client."""
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
