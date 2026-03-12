from dependency_injector import containers, providers
from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine
from redis.asyncio import Redis

from src.config.settings import get_application_settings
from src.infrastructure.storage.redis.location_cache import RedisLocationCache
from src.infrastructure.storage.redis.location_publisher import RedisLocationPublisher
from src.infrastructure.workers.mqtt_listener import MQTTListener


class ApplicationContainer(containers.DeclarativeContainer):
    """Dependency Injection Container"""

    config = providers.Configuration()

    # --- Database clients ---

    mongo_client = providers.Singleton(
        AsyncIOMotorClient,
        config.MONGODB_URL,
    )
    db_engine = providers.Singleton(
        AIOEngine,
        client=mongo_client,
        database=config.MONGODB_DATABASE,
    )
    redis_client = providers.Singleton(
        Redis.from_url,
        url=config.REDIS_URL,
        decode_responses=True,
    )

    # --- Redis services ---

    location_cache = providers.Singleton(
        RedisLocationCache,
        redis=redis_client,
    )
    location_publisher = providers.Singleton(
        RedisLocationPublisher,
        redis=redis_client,
    )

    # --- Workers ---

    mqtt_listener = providers.Singleton(
        MQTTListener,
        host=config.MQTT_HOST,
        port=config.MQTT_PORT,
        location_cache=location_cache,
        location_publisher=location_publisher,
        topic_prefix=config.MQTT_TOPIC_PREFIX,
        keepalive=config.MQTT_KEEPALIVE,
    )


def bootstrap_container() -> ApplicationContainer:
    settings = get_application_settings()
    container = ApplicationContainer()
    container.settings = settings
    container.config.from_pydantic(settings=settings)

    container.wire(modules=[])

    return container
