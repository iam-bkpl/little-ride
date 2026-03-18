"""Use case: delete a subscription."""

from src.domain.exceptions.core import SubscriptionNotFoundError
from src.domain.ports.subscription_repository_port import SubscriptionRepository


class DeleteSubscription:
    """Remove a proximity alert subscription."""

    def __init__(self, subscription_repository: SubscriptionRepository) -> None:
        self._subscription_repo = subscription_repository

    async def execute(self, subscription_id: str) -> None:
        deleted = await self._subscription_repo.delete(subscription_id)
        if not deleted:
            raise SubscriptionNotFoundError(f"Subscription {subscription_id} not found")
