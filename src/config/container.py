from dependency_injector import containers, providers
from motor.motor_asyncio import AsyncIOMotorClient
from odmantic import AIOEngine
from redis.asyncio import Redis

from src.application.services.eta_service import ETAService
from src.application.services.notification_service import NotificationDispatchService
from src.config.settings import get_application_settings
from src.infrastructure.notifications.fcm_service import FCMService
from src.infrastructure.notifications.log_notification_service import (
    LogNotificationService,
)
from src.infrastructure.storage.mongodb.bus_repository import MongoBusRepository
from src.infrastructure.storage.mongodb.notification_repository import (
    MongoNotificationRepository,
)
from src.infrastructure.storage.mongodb.route_repository import MongoRouteRepository
from src.infrastructure.storage.mongodb.stop_repository import MongoStopRepository
from src.infrastructure.storage.mongodb.subscription_repository import (
    MongoSubscriptionRepository,
)
from src.infrastructure.storage.mongodb.trip_repository import MongoTripRepository
from src.infrastructure.storage.mongodb.user_repository import (
    MongoDriverRepository,
    MongoUserRepository,
)
from src.infrastructure.storage.redis.location_cache import RedisLocationCache
from src.infrastructure.storage.redis.location_publisher import RedisLocationPublisher
from src.infrastructure.workers.mqtt_listener import MQTTListener


class ApplicationContainer(containers.DeclarativeContainer):
    """Dependency Injection Container"""

    config = providers.Configuration()

    # --- Database clients (Singleton — one connection per process) ---

    mongo_client = providers.Singleton(
        AsyncIOMotorClient,
        config.MONGODB_URL,
        uuidRepresentation="standard",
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

    # --- Redis services (Singleton — stateless wrappers over the client) ---

    location_cache = providers.Singleton(
        RedisLocationCache,
        redis=redis_client,
    )
    location_publisher = providers.Singleton(
        RedisLocationPublisher,
        redis=redis_client,
    )

    # --- MongoDB repositories (Singleton — stateless, share the engine) ---

    bus_repository = providers.Singleton(
        MongoBusRepository,
        engine=db_engine,
    )
    user_repository = providers.Singleton(
        MongoUserRepository,
        engine=db_engine,
    )
    driver_repository = providers.Singleton(
        MongoDriverRepository,
        engine=db_engine,
    )
    trip_repository = providers.Singleton(
        MongoTripRepository,
        engine=db_engine,
    )
    route_repository = providers.Singleton(
        MongoRouteRepository,
        engine=db_engine,
    )
    stop_repository = providers.Singleton(
        MongoStopRepository,
        engine=db_engine,
    )
    subscription_repository = providers.Singleton(
        MongoSubscriptionRepository,
        engine=db_engine,
    )
    notification_repository = providers.Singleton(
        MongoNotificationRepository,
        engine=db_engine,
    )

    # --- Notification delivery (Singleton — overridden to FCM in bootstrap) ---

    notification_service = providers.Singleton(
        LogNotificationService,
    )

    # --- Application services (Factory — new instance per call) ---

    eta_service = providers.Factory(
        ETAService,
        trip_repository=trip_repository,
        route_repository=route_repository,
        stop_repository=stop_repository,
    )
    notification_dispatch_service = providers.Factory(
        NotificationDispatchService,
        subscription_repository=subscription_repository,
        notification_repository=notification_repository,
        notification_service=notification_service,
    )

    # --- Workers (Singleton) ---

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

    # Swap to FCMService when credentials are available
    if settings.FCM_CREDENTIALS_PATH:
        container.notification_service.override(
            providers.Singleton(
                FCMService,
                user_repository=container.user_repository,
                credentials_path=settings.FCM_CREDENTIALS_PATH,
                dry_run=settings.FCM_DRY_RUN,
            )
        )

    container.wire(modules=[])

    return container
