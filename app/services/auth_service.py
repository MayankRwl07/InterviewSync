import uuid
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

from app.repositories import user_repository
from app.models.user_model import UserInDB, UserRole
from app.schemas.auth_schema import RegisterRequest, LoginRequest, UserPublic
from app.utils.security import hash_password, verify_password
from app.utils.jwt_handler import create_access_token, decode_access_token

security_scheme = HTTPBearer()


async def register_user(payload: RegisterRequest) -> UserPublic:
    existing_user = await user_repository.find_user_by_email(payload.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists",
        )

    new_user = UserInDB(
        id=str(uuid.uuid4()),
        name=payload.name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
    )
    user_id = await user_repository.insert_user(new_user)

    return UserPublic(id=user_id, name=new_user.name, email=new_user.email, role=new_user.role)


async def login_user(payload: LoginRequest) -> str:
    user = await user_repository.find_user_by_email(payload.email)
    if not user or not verify_password(payload.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    token_data = {"sub": user["email"], "user_id": user["_id"], "role": user["role"]}
    return create_access_token(token_data)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
) -> UserPublic:
    """
    Dependency used to protect routes. Decodes the JWT and fetches a fresh
    copy of the user from the DB (in case their role or details changed).
    """
    token = credentials.credentials
    try:
        payload = decode_access_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired, please login again")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid authentication token")

    user = await user_repository.find_user_by_id(payload.get("user_id"))
    if not user:
        raise HTTPException(status_code=401, detail="User no longer exists")

    return UserPublic(id=user["_id"], name=user["name"], email=user["email"], role=user["role"])


def require_role(*allowed_roles: UserRole):
    """
    Dependency factory for role-based authorization.
    Usage in a router: Depends(require_role(UserRole.COORDINATOR))
    """
    async def role_checker(current_user: UserPublic = Depends(get_current_user)) -> UserPublic:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This action requires one of these roles: {[r.value for r in allowed_roles]}",
            )
        return current_user

    return role_checker
