"""Integration tests for RedisLocationCache.

These tests require a running Redis instance. They are skipped automatically
if Redis is not available at localhost:6379.
"""

import asyncio
import json

import pytest

from src.domain.entities.location import Coordinate
from src.infrastructure.storage.redis.location_cache import RedisLocationCache

_REDIS_URL = "redis://localhost:6379/1"  # Use DB 1 for tests


@pytest.fixture
async def redis_client():
    """Create a real Redis connection for integration tests."""
    from redis.asyncio import Redis

    client = Redis.from_url(_REDIS_URL, decode_responses=True)
    try:
        await client.ping()  # type: ignore[misc]
    except Exception:
        pytest.skip("Redis not available at localhost:6379")

    # Flush test DB before each test
    await client.flushdb()
    yield client
    await client.flushdb()
    await client.aclose()


@pytest.fixture
def cache(redis_client):
    return RedisLocationCache(redis=redis_client)


class TestRedisLocationCache:
    async def test_set_and_get_bus_location(self, cache):
        coord = Coordinate(latitude=27.7172, longitude=85.3240, accuracy=5.0)
        await cache.set_bus_location(
            bus_id="bus-1",
            coordinate=coord,
            speed=12.5,
            heading=180.0,
        )

        result = await cache.get_bus_location("bus-1")

        assert result is not None
        assert result["latitude"] == 27.7172
        assert result["longitude"] == 85.3240
        assert result["speed"] == 12.5
        assert result["heading"] == 180.0
        assert "timestamp" in result

    async def test_get_nonexistent_returns_none(self, cache):
        result = await cache.get_bus_location("nonexistent-bus")
        assert result is None

    async def test_ttl_expiry(self, cache, redis_client):
        coord = Coordinate(latitude=27.7172, longitude=85.3240)
        await cache.set_bus_location(
            bus_id="bus-expire",
            coordinate=coord,
            ttl_seconds=1,
        )

        # Should exist immediately
        result = await cache.get_bus_location("bus-expire")
        assert result is not None

        # Wait for TTL to expire
        await asyncio.sleep(1.5)

        result = await cache.get_bus_location("bus-expire")
        assert result is None

    async def test_delete_bus_location(self, cache):
        coord = Coordinate(latitude=27.7172, longitude=85.3240)
        await cache.set_bus_location(bus_id="bus-del", coordinate=coord)

        await cache.delete_bus_location("bus-del")

        result = await cache.get_bus_location("bus-del")
        assert result is None

    async def test_overwrite_location(self, cache):
        coord1 = Coordinate(latitude=27.7172, longitude=85.3240)
        coord2 = Coordinate(latitude=28.0000, longitude=86.0000)

        await cache.set_bus_location(bus_id="bus-1", coordinate=coord1)
        await cache.set_bus_location(bus_id="bus-1", coordinate=coord2)

        result = await cache.get_bus_location("bus-1")
        assert result is not None
        assert result["latitude"] == 28.0000
        assert result["longitude"] == 86.0000

    async def test_get_all_active_buses(self, cache):
        coord = Coordinate(latitude=27.7172, longitude=85.3240)
        await cache.set_bus_location(bus_id="bus-a", coordinate=coord)
        await cache.set_bus_location(bus_id="bus-b", coordinate=coord)
        await cache.set_bus_location(bus_id="bus-c", coordinate=coord)

        active = await cache.get_all_active_buses()
        assert sorted(active) == ["bus-a", "bus-b", "bus-c"]

    async def test_stored_value_is_valid_json(self, cache, redis_client):
        coord = Coordinate(latitude=27.7172, longitude=85.3240)
        await cache.set_bus_location(
            bus_id="bus-json",
            coordinate=coord,
            speed=10.0,
        )

        raw = await redis_client.get("bus:location:bus-json")
        assert raw is not None
        data = json.loads(raw)
        assert data["latitude"] == 27.7172
        assert data["speed"] == 10.0
