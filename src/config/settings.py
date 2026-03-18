from __future__ import annotations

import os
import typing
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings
from yaml import safe_load

from src.config.constants import APP_PATH

AppEnv = typing.Literal["development", "testing", "production"]


class ApplicationSettings(BaseSettings):
    # App
    APP_NAME: str = "Little Ride"
    DEBUG: bool = False
    APP_ENV: AppEnv

    # MongoDB
    MONGODB_URL: str
    MONGODB_DATABASE: str = "Little Ride DB"

    # Redis
    REDIS_URL: str

    # MQTT
    MQTT_HOST: str = "localhost"
    MQTT_PORT: int = 1883
    MQTT_KEEPALIVE: int = 60
    MQTT_TOPIC_PREFIX: str = "bus"

    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60

    # FCM (Firebase Cloud Messaging)
    FCM_CREDENTIALS_PATH: str | None = None
    FCM_DRY_RUN: bool = False

    # Taskiq
    TASKIQ_WORKER_COUNT: int = 2

    # Logging
    LOG_LEVEL: str = "INFO"


def load_config(app_env: str, config_dir: Path) -> dict[str, typing.Any]:
    """Load YAML config based on environment."""
    config_file = config_dir.joinpath(f"{app_env}.yaml")
    if not config_file.exists():
        raise ValueError(f"Config file not found: {config_file}")
    return safe_load(config_file.read_text()) or {}


def parse_app_env(value: str) -> AppEnv:
    """Parse app env."""
    if value not in ("development", "testing", "production"):
        raise ValueError(f"Invalid APP_ENV: {value}")
    return typing.cast(AppEnv, value)


@lru_cache
def get_application_settings(
    *,
    app_env: str | None = None,
    config_dir: Path | None = None,
) -> ApplicationSettings:
    """
    Central settings factory.
    """
    app_env = app_env or os.getenv("APP_ENV", "development")
    config_dir = Path(config_dir or os.getenv("CONFIG_DIR", APP_PATH))

    return ApplicationSettings(
        APP_ENV=parse_app_env(app_env),
        **load_config(app_env, config_dir),
    )
