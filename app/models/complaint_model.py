from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ComplaintStatus(str, Enum):
    OPEN = "open"
    IN_REVIEW = "in_review"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class Complaint(BaseModel):
    """
    A complaint filed by a student against a specific interview slot.
    Tied to related_slot_id so a coordinator can pull up the interview
    details while reviewing the complaint.
    """
    id: Optional[str] = Field(default=None, alias="_id")
    student_id: str
    related_slot_id: str
    subject: str
    description: str
    status: ComplaintStatus = ComplaintStatus.OPEN
    coordinator_remarks: Optional[str] = None
    resolved_by: Optional[str] = None  # coordinator's user_id
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
