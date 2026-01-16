"""Setup Redis client."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from redis.asyncio import ConnectionPool, Redis, RedisError

logger = logging.getLogger(__name__)


class RedisClient:
    """Wrapper for redis client."""

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    @property
    def client(self) -> Redis:
        """Return Redis client."""
        return self._redis

    async def get(self, key: str):
        """Get value from Redis."""
        return await self._redis.get(key)

    async def set(self, key: str, value: str, ex: int = 0):
        """Set value in Redis."""
        await self._redis.set(key, value, ex=ex)

    async def setex(self, name: str, time: int, value):
        """Set value in Redis with expiration."""
        await self._redis.setex(name, time, value)

    async def decr(self, name: str):
        """Decrement value in Redis."""
        await self._redis.decr(name)

    async def ttl(self, key: str):
        """Get time to live for key."""
        return await self._redis.ttl(key)

    async def pipeline(self):
        """Get pipeline."""
        return await self._redis.pipeline()

    async def close(self):
        """Close Redis connection."""
        await self._redis.aclose()


@asynccontextmanager
async def setup_redis(dns: str) -> AsyncGenerator:
    """Create redis client."""
    pool = ConnectionPool.from_url(
        dns,
        max_connections=10,
        socket_connect_timeout=10,
        decode_responses=True,  # Auto decode responses to string
        socket_keepalive=True,
    )
    redis = Redis(connection_pool=pool)
    try:
        print("----------------")
        logger.info("Redis client setup successfully")
        yield RedisClient(redis)
    except RedisError as e:
        logger.error(f"Error setting up Redis client: {e}")
        raise
    finally:
        logger.info("Closing redis connection.")
        await redis.aclose()
        await pool.aclose()
