from fastapi import APIRouter, Depends

from app.schemas.notification_schema import NotificationResponse
from app.schemas.auth_schema import UserPublic
from app.services import auth_service, notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/", response_model=list[NotificationResponse])
async def get_my_notifications(current_user: UserPublic = Depends(auth_service.get_current_user)):
    return await notification_service.get_my_notifications(current_user.id)


@router.put("/{notification_id}/read")
async def mark_as_read(
    notification_id: str,
    current_user: UserPublic = Depends(auth_service.get_current_user),
):
    await notification_service.mark_notification_read(notification_id, current_user.id)
    return {"message": "Notification marked as read"}
