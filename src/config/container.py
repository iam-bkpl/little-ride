from dependency_injector import containers, providers
from redis.asyncio import Redis

from src.config.settings import get_application_settings


class ApplicationContainer(containers.DeclarativeContainer):
    """Dependency Injection Container"""

    config = providers.Configuration()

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
