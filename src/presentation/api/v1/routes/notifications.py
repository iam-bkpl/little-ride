"""Notification endpoints — history for the authenticated user."""

from fastapi import APIRouter, Depends, Query

from src.config.container import ApplicationContainer
from src.domain.entities.user import User
from src.presentation.api.dependencies import get_container, get_current_user
from src.presentation.api.v1.schemas.common import ApiResponse
from src.presentation.api.v1.schemas.notifications import NotificationResponse

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get(
    "/me",
    response_model=ApiResponse[list[NotificationResponse]],
)
async def list_my_notifications(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[list[NotificationResponse]]:
    repo = container.notification_repository()
    notifications = await repo.get_by_user_id(str(current_user.id), limit=limit)
    return ApiResponse(
        data=[NotificationResponse.model_validate(n) for n in notifications]
    )
