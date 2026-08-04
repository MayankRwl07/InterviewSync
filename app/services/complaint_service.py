import uuid
from typing import Optional
from fastapi import HTTPException, status

from app.repositories import complaint_repository as complaint_repo
from app.repositories import interview_slot_repository as slot_repo
from app.models.complaint_model import Complaint, ComplaintStatus
from app.schemas.complaint_schema import CreateComplaintRequest, UpdateComplaintStatusRequest, ComplaintResponse
from app.schemas.auth_schema import UserPublic
from app.services import notification_service
from app.models.notification_model import NotificationType


def _to_response(complaint: dict) -> ComplaintResponse:
    return ComplaintResponse(
        id=complaint["_id"],
        student_id=complaint["student_id"],
        related_slot_id=complaint["related_slot_id"],
        subject=complaint["subject"],
        description=complaint["description"],
        status=complaint["status"],
        coordinator_remarks=complaint.get("coordinator_remarks"),
        resolved_by=complaint.get("resolved_by"),
        created_at=complaint["created_at"],
    )


async def file_complaint(payload: CreateComplaintRequest, student: UserPublic) -> ComplaintResponse:
    # make sure the slot actually exists and belongs to this student,
    # so people can't file complaints against interviews that aren't theirs
    slot = await slot_repo.find_slot_by_id(payload.related_slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Related interview slot not found")

    if slot.get("student_id") != student.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only file a complaint against your own interview",
        )

    complaint = Complaint(
        id=str(uuid.uuid4()),
        student_id=student.id,
        related_slot_id=payload.related_slot_id,
        subject=payload.subject,
        description=payload.description,
    )
    complaint_dict = complaint.model_dump(by_alias=True, exclude={"id"})
    complaint_dict["_id"] = complaint.id

    await complaint_repo.insert_complaint(complaint_dict)
    return _to_response(complaint_dict)


async def get_my_complaints(student_id: str) -> list[ComplaintResponse]:
    complaints = await complaint_repo.find_complaints_by_student(student_id)
    return [_to_response(c) for c in complaints]


async def get_all_complaints(status_filter: Optional[str] = None) -> list[ComplaintResponse]:
    complaints = await complaint_repo.find_all_complaints(status_filter)
    return [_to_response(c) for c in complaints]


async def update_complaint_status(
    complaint_id: str, payload: UpdateComplaintStatusRequest, coordinator: UserPublic
) -> ComplaintResponse:
    complaint = await complaint_repo.find_complaint_by_id(complaint_id)
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if complaint["status"] in (ComplaintStatus.RESOLVED, ComplaintStatus.REJECTED):
        raise HTTPException(status_code=400, detail="This complaint has already been closed")

    await complaint_repo.update_complaint_status(
        complaint_id,
        {
            "status": payload.status.value,
            "coordinator_remarks": payload.coordinator_remarks,
            "resolved_by": coordinator.id,
        },
    )

    # let the student know their complaint was updated
    await notification_service.create_notification(
        recipient_id=complaint["student_id"],
        notif_type=NotificationType.COMPLAINT_STATUS_UPDATED,
        title="Your complaint status was updated",
        message=f"Your complaint '{complaint['subject']}' is now marked as {payload.status.value}",
        related_slot_id=complaint["related_slot_id"],
    )

    updated_complaint = await complaint_repo.find_complaint_by_id(complaint_id)
    return _to_response(updated_complaint)
