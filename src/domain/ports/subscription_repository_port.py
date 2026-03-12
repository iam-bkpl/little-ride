from abc import ABC, abstractmethod

from src.domain.entities.subscription import Subscription


class SubscriptionRepository(ABC):
    """Port for subscription persistence."""

    @abstractmethod
    async def get_by_id(self, subscription_id: str) -> Subscription | None:
        """Get subscription by ID."""
        ...

    @abstractmethod
    async def get_by_user_id(self, user_id: str) -> list[Subscription]:
        """Get all subscriptions for a user."""
        ...

    @abstractmethod
    async def get_active_by_stop_id(self, stop_id: str) -> list[Subscription]:
        """Get active subscriptions for a stop (used during ETA check)."""
        ...

    @abstractmethod
    async def save(self, subscription: Subscription) -> Subscription:
        """Save or update a subscription."""
        ...

    @abstractmethod
    async def delete(self, subscription_id: str) -> bool:
        """Delete a subscription by ID."""
        ...
