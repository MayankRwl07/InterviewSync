from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routers import (
    auth_router,
    interview_slot_router,
    dashboard_router,
    notification_router,
    complaint_router,
)

app = FastAPI(
    title="Interview Scheduling System",
    description="Backend API for scheduling and managing placement interviews",
    version="1.0.0",
)

app.include_router(auth_router.router)
app.include_router(interview_slot_router.router)
app.include_router(dashboard_router.router)
app.include_router(notification_router.router)
app.include_router(complaint_router.router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Turns Pydantic's default validation error format into something simpler
    to read on the frontend — just the field name and what went wrong,
    instead of FastAPI's default nested error structure.
    """
    errors = []
    for error in exc.errors():
        field = error["loc"][-1] if error["loc"] else "unknown"
        errors.append({"field": field, "message": error["msg"]})

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Validation failed", "errors": errors},
    )


@app.get("/")
async def health_check():
    return {"status": "running"}
