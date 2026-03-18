"""Subscription endpoints — create, list, and delete alerts."""

from fastapi import APIRouter, Depends

from src.application.dto.subscription import CreateSubscriptionInput
from src.application.use_cases.subscription.create_subscription import (
    CreateSubscription,
)
from src.application.use_cases.subscription.delete_subscription import (
    DeleteSubscription,
)
from src.application.use_cases.subscription.list_user_subscriptions import (
    ListUserSubscriptions,
)
from src.config.container import ApplicationContainer
from src.domain.entities.user import User
from src.presentation.api.dependencies import get_container, get_current_user
from src.presentation.api.v1.schemas.common import ApiResponse
from src.presentation.api.v1.schemas.subscriptions import (
    CreateSubscriptionRequest,
    SubscriptionResponse,
)

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.post("", response_model=ApiResponse[SubscriptionResponse], status_code=201)
async def create_subscription(
    body: CreateSubscriptionRequest,
    current_user: User = Depends(get_current_user),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[SubscriptionResponse]:
    use_case = CreateSubscription(
        subscription_repository=container.subscription_repository(),
        bus_repository=container.bus_repository(),
        stop_repository=container.stop_repository(),
        route_repository=container.route_repository(),
    )
    sub = await use_case.execute(
        CreateSubscriptionInput(
            user_id=str(current_user.id),
            bus_id=body.bus_id,
            stop_id=body.stop_id,
            route_id=body.route_id,
            threshold_minutes=body.threshold_minutes,
        )
    )
    return ApiResponse(data=SubscriptionResponse.model_validate(sub))


@router.get(
    "/me",
    response_model=ApiResponse[list[SubscriptionResponse]],
)
async def list_my_subscriptions(
    current_user: User = Depends(get_current_user),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[list[SubscriptionResponse]]:
    use_case = ListUserSubscriptions(
        subscription_repository=container.subscription_repository(),
    )
    subs = await use_case.execute(str(current_user.id))
    return ApiResponse(data=[SubscriptionResponse.model_validate(s) for s in subs])


@router.delete("/{subscription_id}", status_code=204)
async def delete_subscription(
    subscription_id: str,
    current_user: User = Depends(get_current_user),
    container: ApplicationContainer = Depends(get_container),
) -> None:
    use_case = DeleteSubscription(
        subscription_repository=container.subscription_repository(),
    )
    await use_case.execute(subscription_id)
