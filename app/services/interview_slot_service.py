import uuid
from fastapi import HTTPException, status

from app.repositories import interview_slot_repository as slot_repo
from app.models.interview_slot_model import InterviewSlot, SlotStatus
from app.models.notification_model import NotificationType
from app.schemas.interview_slot_schema import CreateSlotRequest, SlotResponse, RescheduleSlotRequest
from app.schemas.auth_schema import UserPublic
from app.services import notification_service


def _to_response(slot: dict) -> SlotResponse:
    return SlotResponse(
        id=slot["_id"],
        recruiter_id=slot["recruiter_id"],
        company_name=slot["company_name"],
        position=slot["position"],
        start_time=slot["start_time"],
        end_time=slot["end_time"],
        status=slot["status"],
        student_id=slot.get("student_id"),
        student_name=slot.get("student_name"),
        notes=slot.get("notes"),
    )


async def create_slot(payload: CreateSlotRequest, recruiter: UserPublic) -> SlotResponse:
    # a recruiter cannot create two interview slots that overlap in time
    clashing_slots = await slot_repo.find_overlapping_slots_for_recruiter(
        recruiter.id, payload.start_time, payload.end_time
    )
    if clashing_slots:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This slot overlaps with another slot you've already created",
        )

    new_slot = InterviewSlot(
        id=str(uuid.uuid4()),
        recruiter_id=recruiter.id,
        company_name=payload.company_name,
        position=payload.position,
        start_time=payload.start_time,
        end_time=payload.end_time,
        notes=payload.notes,
    )
    slot_dict = new_slot.model_dump(by_alias=True, exclude={"id"})
    slot_dict["_id"] = new_slot.id

    await slot_repo.insert_slot(slot_dict)
    return _to_response(slot_dict)


async def list_available_slots() -> list[SlotResponse]:
    slots = await slot_repo.find_available_slots()
    return [_to_response(s) for s in slots]


async def book_slot(slot_id: str, student: UserPublic) -> SlotResponse:
    slot = await slot_repo.find_slot_by_id(slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Interview slot not found")

    if slot["status"] != SlotStatus.AVAILABLE:
        # this is what actually prevents double booking
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This slot is no longer available. It may have just been booked by someone else.",
        )

    # prevent the student from booking two interviews that overlap in time
    student_clashes = await slot_repo.find_overlapping_booked_slots_for_student(
        student.id, slot["start_time"], slot["end_time"]
    )
    if student_clashes:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have another interview booked during this time",
        )

    await slot_repo.update_slot(
        slot_id,
        {
            "status": SlotStatus.BOOKED.value,
            "student_id": student.id,
            "student_name": student.name,
        },
    )

    updated_slot = await slot_repo.find_slot_by_id(slot_id)

    # let the recruiter know their slot got booked
    await notification_service.create_notification(
        recipient_id=slot["recruiter_id"],
        notif_type=NotificationType.SLOT_BOOKED,
        title="New interview booked",
        message=f"{student.name} booked your {slot['position']} slot at {slot['company_name']}",
        related_slot_id=slot_id,
    )

    return _to_response(updated_slot)


async def cancel_slot(slot_id: str, current_user: UserPublic) -> SlotResponse:
    slot = await slot_repo.find_slot_by_id(slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Interview slot not found")

    # only the recruiter who owns the slot, the student who booked it,
    # or a coordinator can cancel it
    is_owner_recruiter = current_user.role == "recruiter" and slot["recruiter_id"] == current_user.id
    is_owner_student = current_user.role == "student" and slot.get("student_id") == current_user.id
    is_coordinator = current_user.role == "coordinator"

    if not (is_owner_recruiter or is_owner_student or is_coordinator):
        raise HTTPException(status_code=403, detail="You are not allowed to cancel this interview")

    if slot["status"] == SlotStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="This slot is already cancelled")

    had_student_booked = slot.get("student_id") is not None

    await slot_repo.update_slot(
        slot_id,
        {"status": SlotStatus.CANCELLED.value, "student_id": None, "student_name": None},
    )

    updated_slot = await slot_repo.find_slot_by_id(slot_id)

    # notify whichever party didn't do the cancelling
    if had_student_booked:
        notify_id = slot["recruiter_id"] if current_user.id == slot["student_id"] else slot["student_id"]
        await notification_service.create_notification(
            recipient_id=notify_id,
            notif_type=NotificationType.SLOT_CANCELLED,
            title="Interview cancelled",
            message=f"The {slot['position']} interview at {slot['company_name']} was cancelled",
            related_slot_id=slot_id,
        )

    return _to_response(updated_slot)


async def reschedule_slot(slot_id: str, payload: RescheduleSlotRequest, recruiter: UserPublic) -> SlotResponse:
    slot = await slot_repo.find_slot_by_id(slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Interview slot not found")

    if slot["recruiter_id"] != recruiter.id:
        raise HTTPException(status_code=403, detail="You can only reschedule your own interview slots")

    if slot["status"] == SlotStatus.CANCELLED:
        raise HTTPException(status_code=400, detail="Cannot reschedule a cancelled slot")

    # check the new time doesn't clash with the recruiter's other slots
    clashes = await slot_repo.find_overlapping_slots_for_recruiter(
        recruiter.id, payload.start_time, payload.end_time, exclude_slot_id=slot_id
    )
    if clashes:
        raise HTTPException(status_code=409, detail="New time overlaps with one of your other slots")

    # if a student had already booked this slot, also make sure the new
    # time doesn't clash with something else that student has booked
    if slot.get("student_id"):
        student_clashes = await slot_repo.find_overlapping_booked_slots_for_student(
            slot["student_id"], payload.start_time, payload.end_time, exclude_slot_id=slot_id
        )
        if student_clashes:
            raise HTTPException(
                status_code=409,
                detail="The student booked for this slot has a conflict at the new time",
            )

    await slot_repo.update_slot(
        slot_id, {"start_time": payload.start_time, "end_time": payload.end_time}
    )

    updated_slot = await slot_repo.find_slot_by_id(slot_id)

    if slot.get("student_id"):
        await notification_service.create_notification(
            recipient_id=slot["student_id"],
            notif_type=NotificationType.SLOT_RESCHEDULED,
            title="Interview rescheduled",
            message=f"Your {slot['position']} interview at {slot['company_name']} was moved to a new time",
            related_slot_id=slot_id,
        )

    return _to_response(updated_slot)


async def get_my_slots(current_user: UserPublic) -> list[SlotResponse]:
    if current_user.role == "recruiter":
        slots = await slot_repo.find_slots_by_recruiter(current_user.id)
    elif current_user.role == "student":
        slots = await slot_repo.find_slots_by_student(current_user.id)
    else:
        raise HTTPException(status_code=400, detail="Coordinators should use the dashboard endpoint instead")

    return [_to_response(s) for s in slots]
