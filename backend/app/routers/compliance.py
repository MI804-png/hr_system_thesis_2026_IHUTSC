from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/compliance",
    tags=["Compliance"],
    dependencies=[Depends(require_permission("compliance.view"))],
)


@router.get("/policies", response_model=list[schemas.PolicyOut])
def list_policies(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Policy)


@router.post("/policies", response_model=schemas.PolicyOut, dependencies=[Depends(require_permission("compliance.edit"))])
def create_policy(
    payload: schemas.PolicyBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="policy",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Policy, payload.model_dump())


@router.get("/acknowledgments", response_model=list[schemas.AcknowledgmentOut])
def list_acknowledgments(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.Acknowledgment)
    return db.query(models.Acknowledgment).filter(models.Acknowledgment.employee_id.in_(team_ids)).all()


@router.post("/acknowledgments", response_model=schemas.AcknowledgmentOut, dependencies=[Depends(require_permission("compliance.edit"))])
def create_acknowledgment(
    payload: schemas.AcknowledgmentBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="acknowledgment",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Acknowledgment, payload.model_dump())


@router.get("/audit-logs", response_model=list[schemas.AuditLogOut])
def list_audit_logs(db: Session = Depends(get_db)):
    return crud.list_all(db, models.AuditLog)


@router.post("/audit-logs", response_model=schemas.AuditLogOut, dependencies=[Depends(require_permission("compliance.edit"))])
def create_audit_log(
    payload: schemas.AuditLogBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="audit_log",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.AuditLog, payload.model_dump())
