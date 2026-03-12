import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.config.container import ApplicationContainer

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan_manager(app: FastAPI):
    """Manage lifespan of the application."""

    container: ApplicationContainer = app.state.container
    logger.info("Starting application...")
    try:
        # --- Redis ---
        redis_client = container.redis_client()
        await redis_client.ping()  # type: ignore
        logger.info("Redis connection successful")
        app.state.redis = redis_client

        # --- MongoDB ---
        db_conn = container.db_engine()
        await db_conn.client.admin.command("ping")
        app.state.db_conn = db_conn
        logger.info("MongoDB connection successful")

        # --- MQTT listener ---
        mqtt_listener = container.mqtt_listener()
        await mqtt_listener.start()
        app.state.mqtt_listener = mqtt_listener
        logger.info("MQTT listener started")

        logger.info("Application startup completed.")
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

    yield

    logger.info("Shutting down application...")
    try:
        # --- MQTT ---
        if hasattr(app.state, "mqtt_listener"):
            logger.info("Stopping MQTT listener")
            await app.state.mqtt_listener.stop()

        # --- Redis ---
        if hasattr(app.state, "redis"):
            logger.info("Closing Redis connection")
            await app.state.redis.aclose()

        # --- MongoDB ---
        if hasattr(app.state, "db_conn"):
            logger.info("Closing MongoDB connection")
            app.state.db_conn.client.close()

    except Exception as e:
        logger.error(f"Shutdown error: {e}")
        raise

    logger.info("Application shutdown completed.")
