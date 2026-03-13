from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_current_user, get_db, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/offboarding",
    tags=["Offboarding"],
    dependencies=[Depends(require_permission("offboarding.view"))],
)


@router.get("/tasks", response_model=list[schemas.OffboardingTaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return crud.list_all(db, models.OffboardingTask)


@router.post("/tasks", response_model=schemas.OffboardingTaskOut, dependencies=[Depends(require_permission("offboarding.edit"))])
def create_task(
    payload: schemas.OffboardingTaskBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="offboarding_task",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.OffboardingTask, payload.model_dump())


@router.get("/assets", response_model=list[schemas.AssetReturnOut])
def list_assets(db: Session = Depends(get_db)):
    return crud.list_all(db, models.AssetReturn)


@router.post("/assets", response_model=schemas.AssetReturnOut, dependencies=[Depends(require_permission("offboarding.edit"))])
def create_asset(
    payload: schemas.AssetReturnBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="asset_return",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.AssetReturn, payload.model_dump())


@router.get("/exit-interviews", response_model=list[schemas.ExitInterviewOut])
def list_exit_interviews(db: Session = Depends(get_db)):
    return crud.list_all(db, models.ExitInterview)


@router.post("/exit-interviews", response_model=schemas.ExitInterviewOut, dependencies=[Depends(require_permission("offboarding.edit"))])
def create_exit_interview(
    payload: schemas.ExitInterviewBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="exit_interview",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.ExitInterview, payload.model_dump())


@router.get("/final-settlements", response_model=list[schemas.FinalSettlementOut])
def list_final_settlements(db: Session = Depends(get_db)):
    return crud.list_all(db, models.FinalSettlement)


@router.post("/final-settlements", response_model=schemas.FinalSettlementOut, dependencies=[Depends(require_permission("offboarding.edit"))])
def create_final_settlement(
    payload: schemas.FinalSettlementBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="final_settlement",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.FinalSettlement, payload.model_dump())
