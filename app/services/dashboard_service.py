from datetime import datetime
from app.repositories import dashboard_repository as dash_repo
from app.schemas.dashboard_schema import StudentDashboard, RecruiterDashboard, CoordinatorOverview
from app.schemas.auth_schema import UserPublic
from app.services.interview_slot_service import _to_response


async def get_student_dashboard(student: UserPublic) -> StudentDashboard:
    all_interviews = await dash_repo.find_student_interviews(student.id)
    now = datetime.utcnow()

    upcoming = []
    past = []
    cancelled = []

    for slot in all_interviews:
        response = _to_response(slot)
        if response.status == "cancelled":
            cancelled.append(response)
        elif response.start_time >= now:
            upcoming.append(response)
        else:
            past.append(response)

    booked_count = sum(1 for slot in all_interviews if slot["status"] == "booked")

    return StudentDashboard(
        upcoming_interviews=upcoming,
        past_interviews=past,
        cancelled_interviews=cancelled,
        total_booked=booked_count,
    )


async def get_recruiter_dashboard(recruiter: UserPublic) -> RecruiterDashboard:
    all_slots = await dash_repo.find_recruiter_slots(recruiter.id)
    now = datetime.utcnow()

    available = [s for s in all_slots if s["status"] == "available"]
    booked = [s for s in all_slots if s["status"] == "booked"]
    cancelled = [s for s in all_slots if s["status"] == "cancelled"]

    upcoming = [
        _to_response(s) for s in all_slots
        if s["status"] != "cancelled" and s["start_time"] >= now
    ]

    return RecruiterDashboard(
        total_slots_created=len(all_slots),
        available_slots=len(available),
        booked_slots=len(booked),
        cancelled_slots=len(cancelled),
        upcoming_slots=upcoming,
    )


async def get_coordinator_overview() -> CoordinatorOverview:
    total_students = await dash_repo.count_users_by_role("student")
    total_recruiters = await dash_repo.count_users_by_role("recruiter")
    total_slots = await dash_repo.count_total_slots()
    total_booked = await dash_repo.count_slots_by_status("booked")
    total_available = await dash_repo.count_slots_by_status("available")
    total_cancelled = await dash_repo.count_slots_by_status("cancelled")

    upcoming_slots = await dash_repo.find_upcoming_slots_within(days=7)

    return CoordinatorOverview(
        total_students_registered=total_students,
        total_recruiters_registered=total_recruiters,
        total_slots=total_slots,
        total_booked_interviews=total_booked,
        total_available_slots=total_available,
        total_cancelled_slots=total_cancelled,
        upcoming_interviews_next_7_days=[_to_response(s) for s in upcoming_slots],
    )
