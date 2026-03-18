"""Application lifespan manager — startup and shutdown orchestration."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from src.config.container import ApplicationContainer
from src.infrastructure.workers.broker import broker

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan_manager(app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and graceful shutdown of all services.

    Startup order:
        1. MongoDB connection (verify with ping)
        2. Redis connection (verify with ping)
        3. Taskiq broker (must start before MQTT so tasks can be enqueued)
        4. MQTT listener (launched as asyncio background task)

    Shutdown order (reverse):
        1. MQTT listener (cancel background task)
        2. Taskiq broker
        3. Redis connection
        4. MongoDB connection
    """
    container: ApplicationContainer = app.state.container

    logger.info("=" * 60)
    logger.info("  Little Ride — Starting services...")
    logger.info("=" * 60)

    try:
        # 1. MongoDB
        db_engine = container.db_engine()
        await db_engine.client.admin.command("ping")
        app.state.db_engine = db_engine
        logger.info("[OK] MongoDB connection established")

        # 2. Redis
        redis_client = container.redis_client()
        await redis_client.ping()  # type: ignore[union-attr]
        app.state.redis = redis_client
        logger.info("[OK] Redis connection established")

        # 3. Taskiq broker (must start before MQTT)
        await broker.startup()
        logger.info("[OK] Taskiq broker started")

        # 4. MQTT listener (runs as asyncio.create_task inside .start())
        mqtt_listener = container.mqtt_listener()
        await mqtt_listener.start()
        app.state.mqtt_listener = mqtt_listener
        logger.info("[OK] MQTT listener started")

    except Exception:
        logger.exception("[FAIL] Startup failed — aborting")
        raise

    logger.info("=" * 60)
    logger.info("  All services started successfully")
    logger.info("=" * 60)

    yield

    logger.info("=" * 60)
    logger.info("  Little Ride — Shutting down services...")
    logger.info("=" * 60)

    # 1. MQTT listener
    if hasattr(app.state, "mqtt_listener"):
        try:
            await app.state.mqtt_listener.stop()
            logger.info("[OK] MQTT listener stopped")
        except Exception:
            logger.exception("[WARN] Error stopping MQTT listener")

    # 2. Taskiq broker
    try:
        await broker.shutdown()
        logger.info("[OK] Taskiq broker stopped")
    except Exception:
        logger.exception("[WARN] Error shutting down Taskiq broker")

    # 3. Redis
    if hasattr(app.state, "redis"):
        try:
            await app.state.redis.aclose()
            logger.info("[OK] Redis connection closed")
        except Exception:
            logger.exception("[WARN] Error closing Redis connection")

    # 4. MongoDB
    if hasattr(app.state, "db_engine"):
        try:
            app.state.db_engine.client.close()
            logger.info("[OK] MongoDB connection closed")
        except Exception:
            logger.exception("[WARN] Error closing MongoDB connection")

    logger.info("=" * 60)
    logger.info("  Shutdown complete")
    logger.info("=" * 60)
