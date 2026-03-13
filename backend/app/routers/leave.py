from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/leave",
    tags=["Leave"],
    dependencies=[Depends(require_permission("leave.view"))],
)


@router.get("/types", response_model=list[schemas.LeaveTypeOut])
def list_leave_types(db: Session = Depends(get_db)):
    return crud.list_all(db, models.LeaveType)


@router.post("/types", response_model=schemas.LeaveTypeOut, dependencies=[Depends(require_permission("leave.edit"))])
def create_leave_type(
    payload: schemas.LeaveTypeBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="leave_type",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.LeaveType, payload.model_dump())


@router.get("/requests", response_model=list[schemas.LeaveRequestOut])
def list_leave_requests(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.LeaveRequest)
    return db.query(models.LeaveRequest).filter(models.LeaveRequest.employee_id.in_(team_ids)).all()


@router.post("/requests", response_model=schemas.LeaveRequestOut, dependencies=[Depends(require_permission("leave.edit"))])
def create_leave_request(
    payload: schemas.LeaveRequestBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="leave_request",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.LeaveRequest, payload.model_dump())


@router.get("/balances", response_model=list[schemas.LeaveBalanceOut])
def list_leave_balances(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.LeaveBalance)
    return db.query(models.LeaveBalance).filter(models.LeaveBalance.employee_id.in_(team_ids)).all()


@router.post("/balances", response_model=schemas.LeaveBalanceOut, dependencies=[Depends(require_permission("leave.edit"))])
def create_leave_balance(
    payload: schemas.LeaveBalanceBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="leave_balance",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.LeaveBalance, payload.model_dump())
