from fastapi import APIRouter, Depends

from app.schemas.auth_schema import RegisterRequest, LoginRequest, TokenResponse, UserPublic
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(payload: RegisterRequest):
    return await auth_service.register_user(payload)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    token = await auth_service.login_user(payload)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserPublic)
async def get_my_profile(current_user: UserPublic = Depends(auth_service.get_current_user)):
    return current_user
