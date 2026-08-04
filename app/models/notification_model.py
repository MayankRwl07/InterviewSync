from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class NotificationType(str, Enum):
    SLOT_BOOKED = "slot_booked"
    SLOT_CANCELLED = "slot_cancelled"
    SLOT_RESCHEDULED = "slot_rescheduled"
    NEW_SLOT_AVAILABLE = "new_slot_available"
    COMPLAINT_STATUS_UPDATED = "complaint_status_updated"


class Notification(BaseModel):
    """
    Represents one notification document. `recipient_id` is who should see it.
    `is_sent` tracks whether the actual email/SMS was dispatched — right now
    this always stays False since we haven't wired up a real provider yet.
    """
    id: Optional[str] = Field(default=None, alias="_id")
    recipient_id: str
    type: NotificationType
    title: str
    message: str
    related_slot_id: Optional[str] = None
    is_read: bool = False
    is_sent: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
