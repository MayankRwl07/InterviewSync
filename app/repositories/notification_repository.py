from app.database import get_database


async def insert_notification(notification_dict: dict) -> str:
    db = get_database()
    result = await db.notifications.insert_one(notification_dict)
    return str(result.inserted_id)


async def find_notifications_for_user(user_id: str) -> list[dict]:
    db = get_database()
    cursor = db.notifications.find({"recipient_id": user_id}).sort("created_at", -1)
    return await cursor.to_list(length=None)


async def mark_as_read(notification_id: str, user_id: str) -> None:
    db = get_database()
    # scoped to recipient_id so a user can't mark someone else's notification as read
    await db.notifications.update_one(
        {"_id": notification_id, "recipient_id": user_id},
        {"$set": {"is_read": True}},
    )
