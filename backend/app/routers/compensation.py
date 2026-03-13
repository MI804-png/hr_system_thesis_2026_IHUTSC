from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/compensation",
    tags=["Compensation & Equity"],
)


@router.get("/equity-plans", response_model=list[schemas.EquityPlanOut])
def list_equity_plans(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.EquityPlan)


@router.post("/equity-plans", response_model=schemas.EquityPlanOut)
def create_equity_plan(
    payload: schemas.EquityPlanBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.EquityPlan, payload.model_dump())


@router.get("/vesting-schedules", response_model=list[schemas.VestingScheduleOut])
def list_vesting_schedules(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.VestingSchedule)


@router.post("/vesting-schedules", response_model=schemas.VestingScheduleOut)
def create_vesting_schedule(
    payload: schemas.VestingScheduleBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.VestingSchedule, payload.model_dump())


@router.get("/equity-grants", response_model=list[schemas.EquityGrantOut])
def list_equity_grants(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.EquityGrant)


@router.post("/equity-grants", response_model=schemas.EquityGrantOut)
def create_equity_grant(
    payload: schemas.EquityGrantBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.EquityGrant, payload.model_dump())


@router.get("/stock-options", response_model=list[schemas.StockOptionGrantOut])
def list_stock_options(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.StockOptionGrant)


@router.post("/stock-options", response_model=schemas.StockOptionGrantOut)
def create_stock_option(
    payload: schemas.StockOptionGrantBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.StockOptionGrant, payload.model_dump())


@router.get("/cap-table", response_model=list[schemas.CapTableEntryOut])
def list_cap_table(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.CapTableEntry)


@router.post("/cap-table", response_model=schemas.CapTableEntryOut)
def create_cap_table_entry(
    payload: schemas.CapTableEntryBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.CapTableEntry, payload.model_dump())


@router.get("/ltip-plans", response_model=list[schemas.LtipPlanOut])
def list_ltip_plans(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.LtipPlan)


@router.post("/ltip-plans", response_model=schemas.LtipPlanOut)
def create_ltip_plan(
    payload: schemas.LtipPlanBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.LtipPlan, payload.model_dump())
