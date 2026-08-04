from typing import Optional
from fastapi import APIRouter, Depends, Query

from app.schemas.complaint_schema import CreateComplaintRequest, UpdateComplaintStatusRequest, ComplaintResponse
from app.schemas.auth_schema import UserPublic
from app.models.user_model import UserRole
from app.models.complaint_model import ComplaintStatus
from app.services import auth_service, complaint_service

router = APIRouter(prefix="/complaints", tags=["Complaints"])


@router.post("/", response_model=ComplaintResponse, status_code=201)
async def file_complaint(
    payload: CreateComplaintRequest,
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.STUDENT)),
):
    return await complaint_service.file_complaint(payload, current_user)


@router.get("/my", response_model=list[ComplaintResponse])
async def get_my_complaints(
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.STUDENT)),
):
    return await complaint_service.get_my_complaints(current_user.id)


@router.get("/", response_model=list[ComplaintResponse])
async def get_all_complaints(
    status: Optional[ComplaintStatus] = Query(default=None, description="Filter by complaint status"),
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.COORDINATOR)),
):
    status_value = status.value if status else None
    return await complaint_service.get_all_complaints(status_value)


@router.put("/{complaint_id}/status", response_model=ComplaintResponse)
async def update_complaint_status(
    complaint_id: str,
    payload: UpdateComplaintStatusRequest,
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.COORDINATOR)),
):
    return await complaint_service.update_complaint_status(complaint_id, payload, current_user)
