from fastapi import FastAPI

from src.config.container import bootstrap_container
from src.core.lifespan import lifespan_manager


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
        pass


app = LittleRideApplication().initialize_app()
