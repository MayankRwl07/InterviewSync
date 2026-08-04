from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, model_validator
from app.models.interview_slot_model import SlotStatus


class CreateSlotRequest(BaseModel):
    company_name: str = Field(..., min_length=2, max_length=100)
    position: str = Field(..., min_length=2, max_length=100)
    start_time: datetime
    end_time: datetime
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")

        min_duration_minutes = 15
        duration = (self.end_time - self.start_time).total_seconds() / 60
        if duration < min_duration_minutes:
            raise ValueError(f"Slot must be at least {min_duration_minutes} minutes long")

        return self

    class Config:
        json_schema_extra = {
            "example": {
                "company_name": "Google",
                "position": "SDE Intern",
                "start_time": "2026-08-10T10:00:00",
                "end_time": "2026-08-10T10:30:00",
                "notes": "Bring laptop, DSA round",
            }
        }


class SlotResponse(BaseModel):
    id: str
    recruiter_id: str
    company_name: str
    position: str
    start_time: datetime
    end_time: datetime
    status: SlotStatus
    student_id: Optional[str] = None
    student_name: Optional[str] = None
    notes: Optional[str] = None


class RescheduleSlotRequest(BaseModel):
    start_time: datetime
    end_time: datetime

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self
