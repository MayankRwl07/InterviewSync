from typing import Optional
from datetime import datetime
from app.database import get_database


async def insert_slot(slot_dict: dict) -> str:
    db = get_database()
    result = await db.interview_slots.insert_one(slot_dict)
    return str(result.inserted_id)


async def find_slot_by_id(slot_id: str) -> Optional[dict]:
    db = get_database()
    return await db.interview_slots.find_one({"_id": slot_id})


async def find_overlapping_slots_for_recruiter(
    recruiter_id: str, start_time: datetime, end_time: datetime, exclude_slot_id: Optional[str] = None
) -> list[dict]:
    """
    Two time ranges overlap if: start1 < end2 AND start2 < end1
    We only care about slots that aren't already cancelled.
    """
    query = {
        "recruiter_id": recruiter_id,
        "status": {"$ne": "cancelled"},
        "start_time": {"$lt": end_time},
        "end_time": {"$gt": start_time},
    }
    if exclude_slot_id:
        query["_id"] = {"$ne": exclude_slot_id}

    db = get_database()
    cursor = db.interview_slots.find(query)
    return await cursor.to_list(length=None)


async def find_overlapping_booked_slots_for_student(
    student_id: str, start_time: datetime, end_time: datetime, exclude_slot_id: Optional[str] = None
) -> list[dict]:
    """Checks if a student already has a booked interview that clashes in time."""
    query = {
        "student_id": student_id,
        "status": "booked",
        "start_time": {"$lt": end_time},
        "end_time": {"$gt": start_time},
    }
    if exclude_slot_id:
        query["_id"] = {"$ne": exclude_slot_id}

    db = get_database()
    cursor = db.interview_slots.find(query)
    return await cursor.to_list(length=None)


async def find_available_slots() -> list[dict]:
    db = get_database()
    cursor = db.interview_slots.find({"status": "available"}).sort("start_time", 1)
    return await cursor.to_list(length=None)


async def find_slots_by_recruiter(recruiter_id: str) -> list[dict]:
    db = get_database()
    cursor = db.interview_slots.find({"recruiter_id": recruiter_id}).sort("start_time", 1)
    return await cursor.to_list(length=None)


async def find_slots_by_student(student_id: str) -> list[dict]:
    db = get_database()
    cursor = db.interview_slots.find({"student_id": student_id}).sort("start_time", 1)
    return await cursor.to_list(length=None)


async def update_slot(slot_id: str, update_fields: dict) -> None:
    db = get_database()
    update_fields["updated_at"] = datetime.utcnow()
    await db.interview_slots.update_one({"_id": slot_id}, {"$set": update_fields})
