from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.notification_model import NotificationType


class NotificationResponse(BaseModel):
    id: str
    type: NotificationType
    title: str
    message: str
    related_slot_id: Optional[str] = None
    is_read: bool
    created_at: datetime
