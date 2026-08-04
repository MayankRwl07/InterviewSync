from fastapi import APIRouter, Depends

from app.schemas.interview_slot_schema import CreateSlotRequest, SlotResponse, RescheduleSlotRequest
from app.schemas.auth_schema import UserPublic
from app.models.user_model import UserRole
from app.services import auth_service, interview_slot_service

router = APIRouter(prefix="/slots", tags=["Interview Slots"])


@router.post("/", response_model=SlotResponse, status_code=201)
async def create_slot(
    payload: CreateSlotRequest,
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.RECRUITER)),
):
    return await interview_slot_service.create_slot(payload, current_user)


@router.get("/available", response_model=list[SlotResponse])
async def get_available_slots(
    current_user: UserPublic = Depends(auth_service.get_current_user),
):
    # any logged-in user can browse available slots, but booking is student-only
    return await interview_slot_service.list_available_slots()


@router.get("/my", response_model=list[SlotResponse])
async def get_my_slots(current_user: UserPublic = Depends(auth_service.get_current_user)):
    return await interview_slot_service.get_my_slots(current_user)


@router.post("/{slot_id}/book", response_model=SlotResponse)
async def book_slot(
    slot_id: str,
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.STUDENT)),
):
    return await interview_slot_service.book_slot(slot_id, current_user)


@router.put("/{slot_id}/reschedule", response_model=SlotResponse)
async def reschedule_slot(
    slot_id: str,
    payload: RescheduleSlotRequest,
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.RECRUITER)),
):
    return await interview_slot_service.reschedule_slot(slot_id, payload, current_user)


@router.delete("/{slot_id}", response_model=SlotResponse)
async def cancel_slot(
    slot_id: str,
    current_user: UserPublic = Depends(auth_service.get_current_user),
):
    return await interview_slot_service.cancel_slot(slot_id, current_user)
