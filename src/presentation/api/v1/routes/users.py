"""User endpoints — profile management."""

from fastapi import APIRouter, Depends

from src.application.dto.user import UpdateProfileInput
from src.application.use_cases.user.update_profile import UpdateProfile
from src.config.container import ApplicationContainer
from src.domain.entities.user import User
from src.domain.exceptions.core import UnauthorizedAccessError
from src.presentation.api.dependencies import get_container, get_current_user
from src.presentation.api.v1.schemas.common import ApiResponse
from src.presentation.api.v1.schemas.users import (
    UpdateProfileRequest,
    UserResponse,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=ApiResponse[UserResponse])
async def get_me(
    current_user: User = Depends(get_current_user),
) -> ApiResponse[UserResponse]:
    return ApiResponse(data=UserResponse.model_validate(current_user))


@router.patch("/{user_id}", response_model=ApiResponse[UserResponse])
async def update_profile(
    user_id: str,
    body: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[UserResponse]:
    if str(current_user.id) != user_id:
        raise UnauthorizedAccessError("Cannot update another user's profile")

    use_case = UpdateProfile(user_repository=container.user_repository())
    user = await use_case.execute(
        user_id,
        UpdateProfileInput(
            name=body.name,
            phone=body.phone,
            fcm_token=body.fcm_token,
        ),
    )
    return ApiResponse(data=UserResponse.model_validate(user))
