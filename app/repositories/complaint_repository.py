from datetime import datetime
from typing import Optional
from app.database import get_database


async def insert_complaint(complaint_dict: dict) -> str:
    db = get_database()
    result = await db.complaints.insert_one(complaint_dict)
    return str(result.inserted_id)


async def find_complaint_by_id(complaint_id: str) -> Optional[dict]:
    db = get_database()
    return await db.complaints.find_one({"_id": complaint_id})


async def find_complaints_by_student(student_id: str) -> list[dict]:
    db = get_database()
    cursor = db.complaints.find({"student_id": student_id}).sort("created_at", -1)
    return await cursor.to_list(length=None)


async def find_all_complaints(status_filter: Optional[str] = None) -> list[dict]:
    db = get_database()
    query = {"status": status_filter} if status_filter else {}
    cursor = db.complaints.find(query).sort("created_at", -1)
    return await cursor.to_list(length=None)


async def update_complaint_status(complaint_id: str, update_fields: dict) -> None:
    db = get_database()
    update_fields["updated_at"] = datetime.utcnow()
    await db.complaints.update_one({"_id": complaint_id}, {"$set": update_fields})
