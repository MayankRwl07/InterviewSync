from pydantic import BaseModel, EmailStr, Field
from app.models.user_model import UserRole


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, description="Minimum 6 characters")
    role: UserRole

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Aditi Sharma",
                "email": "aditi@college.edu",
                "password": "secret123",
                "role": "student",
            }
        }


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserPublic(BaseModel):
    """Safe user representation returned to the client — no password, ever."""
    id: str
    name: str
    email: str
    role: UserRole
