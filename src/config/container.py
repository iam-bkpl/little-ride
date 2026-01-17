from dependency_injector import containers, providers
from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine
from redis.asyncio import Redis

from src.config.settings import get_application_settings


class ApplicationContainer(containers.DeclarativeContainer):
    """Dependency Injection Container"""

    config = providers.Configuration()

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


def bootstrap_container() -> ApplicationContainer:
    settings = get_application_settings()
    container = ApplicationContainer()
    container.settings = settings
    container.config.from_pydantic(settings=settings)

    container.wire(modules=[])

    return container
