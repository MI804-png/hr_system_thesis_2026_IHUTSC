from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/localization",
    tags=["Localization"],
)


@router.get("/settings", response_model=list[schemas.LocalizationSettingOut])
def list_localization_settings(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.LocalizationSetting)


@router.post("/settings", response_model=schemas.LocalizationSettingOut)
def create_localization_setting(
    payload: schemas.LocalizationSettingBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.LocalizationSetting, payload.model_dump())
