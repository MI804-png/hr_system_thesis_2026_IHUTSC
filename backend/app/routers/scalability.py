from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/scalability",
    tags=["Scalability & Performance"],
)


@router.get("/configs", response_model=list[schemas.ScalabilityConfigOut])
def list_scalability_configs(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.ScalabilityConfig)


@router.post("/configs", response_model=schemas.ScalabilityConfigOut)
def create_scalability_config(
    payload: schemas.ScalabilityConfigBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.ScalabilityConfig, payload.model_dump())


@router.get("/rate-limits", response_model=list[schemas.RateLimitPolicyOut])
def list_rate_limits(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.RateLimitPolicy)


@router.post("/rate-limits", response_model=schemas.RateLimitPolicyOut)
def create_rate_limit(
    payload: schemas.RateLimitPolicyBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.RateLimitPolicy, payload.model_dump())
