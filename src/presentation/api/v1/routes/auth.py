"""Auth endpoints — login and register."""

from fastapi import APIRouter, Depends

from src.application.dto.user import RegisterUserInput
from src.application.use_cases.user.register_user import RegisterUser
from src.config.container import ApplicationContainer
from src.domain.exceptions.core import UnauthorizedAccessError
from src.infrastructure.security.jwt_handler import JWTHandler
from src.infrastructure.security.password import verify_password
from src.presentation.api.dependencies import get_container
from src.presentation.api.v1.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)
from fastapi.security import OAuth2PasswordRequestForm
from src.presentation.api.v1.schemas.common import ApiResponse
from src.presentation.api.v1.schemas.users import UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register", response_model=ApiResponse[UserResponse], status_code=201
)
async def register(
    body: RegisterRequest,
    container: ApplicationContainer = Depends(get_container),
) -> ApiResponse[UserResponse]:
    use_case = RegisterUser(user_repository=container.user_repository())
    user = await use_case.execute(
        RegisterUserInput(
            email=body.email,
            name=body.name,
            password=body.password,
            phone=body.phone,
            role=body.role,
            fcm_token=body.fcm_token,
        )
    )
    return ApiResponse(data=UserResponse.model_validate(user))


# @router.post("/login", response_model=ApiResponse[TokenResponse])
@router.post("/login")
async def login(
    # body: LoginRequest,
    body: OAuth2PasswordRequestForm = Depends(),
    container: ApplicationContainer = Depends(get_container),
):
    user_repo = container.user_repository()
    user = await user_repo.get_by_email(str(body.username))

    if user is None or not verify_password(
        body.password, user.hashed_password
    ):
        raise UnauthorizedAccessError("Invalid email or password")

    if not user.is_active:
        raise UnauthorizedAccessError("User account is deactivated")

    settings = container.config
    jwt_handler = JWTHandler(
        secret=settings.JWT_SECRET(),
        algorithm=settings.JWT_ALGORITHM(),
        expiration_minutes=settings.JWT_EXPIRATION_MINUTES(),
    )

    token = jwt_handler.create_access_token(
        subject=str(user.id),
        extra_claims={"role": user.role.value},
    )
    return {"access_token": token, "token_type": "bearer"}
    # return ApiResponse(data=TokenResponse(access_token=token))
    # return TokenResponse(access_token=token, token_type="bearer")
