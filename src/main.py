import logging
import os

from fastapi import FastAPI

from src.config.container import bootstrap_container
from src.core.lifespan import lifespan_manager
from src.presentation.api.exception_handlers import register_exception_handlers
from src.presentation.api.v1.routes.auth import router as auth_router
from src.presentation.api.v1.routes.buses import router as buses_router
from src.presentation.api.v1.routes.notifications import (
    router as notifications_router,
)
from src.presentation.api.v1.routes.routes import router as routes_router
from src.presentation.api.v1.routes.subscriptions import (
    router as subscriptions_router,
)
from src.presentation.api.v1.routes.trips import router as trips_router
from src.presentation.api.v1.routes.users import router as users_router
from src.presentation.api.websockets.location_stream import router as ws_router
from src.presentation.middleware.logging_middleware import LoggingMiddleware

# Configure logging (level configurable via LOG_LEVEL env var)
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

API_V1_PREFIX = "/api/v1"


class LittleRideApplication:
    def __init__(self) -> None:
        self.container = bootstrap_container()

    def initialize_app(self) -> FastAPI:
        """Initialize fastapi app."""
        app = FastAPI(
            title="Little Ride",
            version="0.1.0",
            lifespan=lifespan_manager,
        )
        app.state.container = self.container

        app.add_middleware(LoggingMiddleware)
        register_exception_handlers(app)
        self._register_routes(app)
        return app

    def _register_routes(self, app: FastAPI) -> None:
        """Mount all API routers."""

        @app.get("/health")
        async def health_check() -> dict[str, str]:
            return {"status": "ok"}

        app.include_router(auth_router, prefix=API_V1_PREFIX)
        app.include_router(users_router, prefix=API_V1_PREFIX)
        app.include_router(buses_router, prefix=API_V1_PREFIX)
        app.include_router(routes_router, prefix=API_V1_PREFIX)
        app.include_router(trips_router, prefix=API_V1_PREFIX)
        app.include_router(subscriptions_router, prefix=API_V1_PREFIX)
        app.include_router(notifications_router, prefix=API_V1_PREFIX)
        app.include_router(ws_router)


app = LittleRideApplication().initialize_app()
