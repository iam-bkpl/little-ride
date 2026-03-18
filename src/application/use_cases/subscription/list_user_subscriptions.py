"""Use case: list a user's active subscriptions."""

from src.domain.entities.subscription import Subscription
from src.domain.ports.subscription_repository_port import SubscriptionRepository


class ListUserSubscriptions:
    """Fetch all subscriptions belonging to a user."""

    def __init__(self, subscription_repository: SubscriptionRepository) -> None:
        self._subscription_repo = subscription_repository

    async def execute(self, user_id: str) -> list[Subscription]:
        return await self._subscription_repo.get_by_user_id(user_id)
