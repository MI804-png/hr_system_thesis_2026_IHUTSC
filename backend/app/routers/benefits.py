from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/benefits",
    tags=["Benefits"],
    dependencies=[Depends(require_permission("benefits.view"))],
)


@router.get("", response_model=list[schemas.BenefitOut])
def list_benefits(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Benefit)


@router.post("", response_model=schemas.BenefitOut, dependencies=[Depends(require_permission("benefits.edit"))])
def create_benefit(
    payload: schemas.BenefitBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="benefit",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Benefit, payload.model_dump())


@router.get("/bonus-approvals", response_model=list[schemas.BonusApprovalOut])
def list_bonus_approvals(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.BonusApproval)
    return db.query(models.BonusApproval).filter(models.BonusApproval.employee_id.in_(team_ids)).all()


@router.post("/bonus-approvals", response_model=schemas.BonusApprovalOut, dependencies=[Depends(require_permission("benefits.edit"))])
def create_bonus_approval(
    payload: schemas.BonusApprovalBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="bonus_approval",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.BonusApproval, payload.model_dump())


@router.get("/salary-revisions", response_model=list[schemas.SalaryRevisionOut])
def list_salary_revisions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.SalaryRevision)
    return db.query(models.SalaryRevision).filter(models.SalaryRevision.employee_id.in_(team_ids)).all()


@router.post("/salary-revisions", response_model=schemas.SalaryRevisionOut, dependencies=[Depends(require_permission("benefits.edit"))])
def create_salary_revision(
    payload: schemas.SalaryRevisionBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="salary_revision",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.SalaryRevision, payload.model_dump())
