from pydantic import BaseModel
from app.schemas.interview_slot_schema import SlotResponse


class StudentDashboard(BaseModel):
    upcoming_interviews: list[SlotResponse]
    past_interviews: list[SlotResponse]
    cancelled_interviews: list[SlotResponse]
    total_booked: int


class RecruiterDashboard(BaseModel):
    total_slots_created: int
    available_slots: int
    booked_slots: int
    cancelled_slots: int
    upcoming_slots: list[SlotResponse]


class CoordinatorOverview(BaseModel):
    total_students_registered: int
    total_recruiters_registered: int
    total_slots: int
    total_booked_interviews: int
    total_available_slots: int
    total_cancelled_slots: int
    upcoming_interviews_next_7_days: list[SlotResponse]
