"""Use case: create a proximity alert subscription."""

from src.application.dto.subscription import CreateSubscriptionInput
from src.domain.entities.subscription import Subscription
from src.domain.exceptions.core import (
    BusNotFoundError,
    RouteNotFoundError,
    StopNotFoundError,
)
from src.domain.ports.bus_repository_port import BusRepository
from src.domain.ports.route_repository_port import RouteRepository
from src.domain.ports.stop_repository_port import StopRepository
from src.domain.ports.subscription_repository_port import SubscriptionRepository


class CreateSubscription:
    """Subscribe a user for proximity alerts on a bus at a specific stop."""

    def __init__(
        self,
        subscription_repository: SubscriptionRepository,
        bus_repository: BusRepository,
        stop_repository: StopRepository,
        route_repository: RouteRepository,
    ) -> None:
        self._subscription_repo = subscription_repository
        self._bus_repo = bus_repository
        self._stop_repo = stop_repository
        self._route_repo = route_repository

    async def execute(self, input_dto: CreateSubscriptionInput) -> Subscription:
        bus = await self._bus_repo.get_by_id(input_dto.bus_id)
        if bus is None:
            raise BusNotFoundError(f"Bus {input_dto.bus_id} not found")

        route = await self._route_repo.get_by_id(input_dto.route_id)
        if route is None:
            raise RouteNotFoundError(f"Route {input_dto.route_id} not found")

        stop = await self._stop_repo.get_by_id(input_dto.stop_id)
        if stop is None:
            raise StopNotFoundError(f"Stop {input_dto.stop_id} not found")

        subscription = Subscription(
            user_id=input_dto.user_id,
            bus_id=input_dto.bus_id,
            stop_id=input_dto.stop_id,
            route_id=input_dto.route_id,
            threshold_minutes=input_dto.threshold_minutes,
        )

        return await self._subscription_repo.save(subscription)
