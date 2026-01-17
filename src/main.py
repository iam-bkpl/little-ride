import logging

from fastapi import FastAPI

from src.config.container import bootstrap_container
from src.core.lifespan import lifespan_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class LittleRideApplication:
    def __init__(self) -> None:
        self.container = bootstrap_container()

    def initialize_app(self) -> FastAPI:
        """Initialize fastapi app."""
        app = FastAPI(lifespan=lifespan_manager)
        app.state.container = self.container

        self.routes(app)
        return app

    def routes(self, app: FastAPI) -> None:
        """Return routes."""
        @app.get("/health")
        async def health_check():
            return {"status": "ok"}


app = LittleRideApplication().initialize_app()
