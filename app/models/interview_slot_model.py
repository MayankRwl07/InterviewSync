from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class SlotStatus(str, Enum):
    AVAILABLE = "available"
    BOOKED = "booked"
    CANCELLED = "cancelled"


class InterviewSlot(BaseModel):
    """
    Represents one interview slot document in MongoDB.
    A slot is created by a recruiter and (optionally) booked by a student.
    """
    id: Optional[str] = Field(default=None, alias="_id")
    recruiter_id: str
    company_name: str
    position: str
    start_time: datetime
    end_time: datetime
    status: SlotStatus = SlotStatus.AVAILABLE

    # These stay None until a student books the slot
    student_id: Optional[str] = None
    student_name: Optional[str] = None

    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
