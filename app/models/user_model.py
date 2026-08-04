from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class UserRole(str, Enum):
    """The three roles supported by the platform."""
    STUDENT = "student"
    RECRUITER = "recruiter"
    COORDINATOR = "coordinator"


class UserInDB(BaseModel):
    """
    Represents how a user document actually looks inside MongoDB.
    We keep this separate from the request/response schemas so that
    fields like hashed_password never accidentally leak out through the API.
    """
    id: Optional[str] = Field(default=None, alias="_id")
    name: str
    email: str
    hashed_password: str
    role: UserRole
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
