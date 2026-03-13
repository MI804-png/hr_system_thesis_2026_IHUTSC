from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_current_user, get_db, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/onboarding",
    tags=["Onboarding"],
    dependencies=[Depends(require_permission("onboarding.view"))],
)


@router.get("/tasks", response_model=list[schemas.OnboardingTaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return crud.list_all(db, models.OnboardingTask)


@router.post("/tasks", response_model=schemas.OnboardingTaskOut, dependencies=[Depends(require_permission("onboarding.edit"))])
def create_task(
    payload: schemas.OnboardingTaskBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="onboarding_task",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.OnboardingTask, payload.model_dump())
