import uuid
from typing import Optional
from app.repositories import notification_repository as notif_repo
from app.models.notification_model import Notification, NotificationType
from app.schemas.notification_schema import NotificationResponse


def _to_response(notification: dict) -> NotificationResponse:
    return NotificationResponse(
        id=notification["_id"],
        type=notification["type"],
        title=notification["title"],
        message=notification["message"],
        related_slot_id=notification.get("related_slot_id"),
        is_read=notification["is_read"],
        created_at=notification["created_at"],
    )


async def create_notification(
    recipient_id: str,
    notif_type: NotificationType,
    title: str,
    message: str,
    related_slot_id: Optional[str] = None,
) -> None:
    """
    Creates a notification record in the DB. This is meant to be called from
    other services (e.g. interview_slot_service) whenever something
    notification-worthy happens — booking, cancellation, reschedule, etc.

    NOTE: this only stores the notification. Actually sending an email/SMS
    is a separate step — see send_notification() below, which is a stub.
    """
    notification = Notification(
        id=str(uuid.uuid4()),
        recipient_id=recipient_id,
        type=notif_type,
        title=title,
        message=message,
        related_slot_id=related_slot_id,
    )
    notif_dict = notification.model_dump(by_alias=True, exclude={"id"})
    notif_dict["_id"] = notification.id

    await notif_repo.insert_notification(notif_dict)
    await send_notification(notification)


async def send_notification(notification: Notification) -> None:
    """
    STUB — this is where actual delivery would happen (email via SendGrid/SES,
    SMS via Twilio, push notification, etc). Left unimplemented on purpose
    per project scope — only the structure is required right now.

    To wire this up later:
      1. Pick a provider (e.g. SendGrid for email)
      2. Fetch the recipient's email/phone from user_repository
      3. Call the provider's API here
      4. Update is_sent=True in the DB once delivery succeeds
    """
    pass


async def get_my_notifications(user_id: str) -> list[NotificationResponse]:
    notifications = await notif_repo.find_notifications_for_user(user_id)
    return [_to_response(n) for n in notifications]


async def mark_notification_read(notification_id: str, user_id: str) -> None:
    await notif_repo.mark_as_read(notification_id, user_id)
