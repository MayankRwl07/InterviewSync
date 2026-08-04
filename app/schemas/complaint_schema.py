from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.models.complaint_model import ComplaintStatus


class CreateComplaintRequest(BaseModel):
    related_slot_id: str
    subject: str = Field(..., min_length=5, max_length=150)
    description: str = Field(..., min_length=10, max_length=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "related_slot_id": "8f14e45f-ceea-4f8f-9a1e-1b234abcd567",
                "subject": "Recruiter didn't join the call",
                "description": "I was on the call at the scheduled time but no one from Google joined for 20 minutes.",
            }
        }


class UpdateComplaintStatusRequest(BaseModel):
    status: ComplaintStatus
    coordinator_remarks: Optional[str] = Field(None, max_length=500)


class ComplaintResponse(BaseModel):
    id: str
    student_id: str
    related_slot_id: str
    subject: str
    description: str
    status: ComplaintStatus
    coordinator_remarks: Optional[str] = None
    resolved_by: Optional[str] = None
    created_at: datetime
