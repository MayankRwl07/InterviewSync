from datetime import datetime, timedelta
from app.database import get_database


async def count_users_by_role(role: str) -> int:
    db = get_database()
    return await db.users.count_documents({"role": role})


async def count_slots_by_status(status: str) -> int:
    db = get_database()
    return await db.interview_slots.count_documents({"status": status})


async def count_total_slots() -> int:
    db = get_database()
    return await db.interview_slots.count_documents({})


async def find_upcoming_slots_within(days: int) -> list[dict]:
    db = get_database()
    now = datetime.utcnow()
    window_end = now + timedelta(days=days)

    cursor = db.interview_slots.find(
        {
            "status": "booked",
            "start_time": {"$gte": now, "$lte": window_end},
        }
    ).sort("start_time", 1)

    return await cursor.to_list(length=None)


async def find_student_interviews(student_id: str) -> list[dict]:
    db = get_database()
    cursor = db.interview_slots.find({"student_id": student_id}).sort("start_time", 1)
    return await cursor.to_list(length=None)


async def find_recruiter_slots(recruiter_id: str) -> list[dict]:
    db = get_database()
    cursor = db.interview_slots.find({"recruiter_id": recruiter_id}).sort("start_time", 1)
    return await cursor.to_list(length=None)
