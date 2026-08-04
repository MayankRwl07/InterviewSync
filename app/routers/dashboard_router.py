from fastapi import APIRouter, Depends

from app.schemas.dashboard_schema import StudentDashboard, RecruiterDashboard, CoordinatorOverview
from app.schemas.auth_schema import UserPublic
from app.models.user_model import UserRole
from app.services import auth_service, dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/student", response_model=StudentDashboard)
async def student_dashboard(
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.STUDENT)),
):
    return await dashboard_service.get_student_dashboard(current_user)


@router.get("/recruiter", response_model=RecruiterDashboard)
async def recruiter_dashboard(
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.RECRUITER)),
):
    return await dashboard_service.get_recruiter_dashboard(current_user)


@router.get("/coordinator", response_model=CoordinatorOverview)
async def coordinator_dashboard(
    current_user: UserPublic = Depends(auth_service.require_role(UserRole.COORDINATOR)),
):
    return await dashboard_service.get_coordinator_overview()
