from typing import Optional
from app.database import get_database
from app.models.user_model import UserInDB


async def find_user_by_email(email: str) -> Optional[dict]:
    db = get_database()
    return await db.users.find_one({"email": email})


async def find_user_by_id(user_id: str) -> Optional[dict]:
    db = get_database()
    return await db.users.find_one({"_id": user_id})


async def insert_user(user: UserInDB) -> str:
    db = get_database()
    # exclude "id" from the dump (it maps to _id via alias) then set _id
    # explicitly, so we keep using our own UUID instead of letting Mongo
    # generate an ObjectId — same pattern used in every other repository
    user_dict = user.model_dump(by_alias=True, exclude={"id"})
    user_dict["_id"] = user.id
    result = await db.users.insert_one(user_dict)
    return str(result.inserted_id)
