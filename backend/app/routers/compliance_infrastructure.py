from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/compliance-infrastructure",
    tags=["Compliance Infrastructure"],
)


@router.get("/rules", response_model=list[schemas.ComplianceRuleVersionOut])
def list_rule_versions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.ComplianceRuleVersion)


@router.post("/rules", response_model=schemas.ComplianceRuleVersionOut)
def create_rule_version(
    payload: schemas.ComplianceRuleVersionBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.ComplianceRuleVersion, payload.model_dump())


@router.get("/updates", response_model=list[schemas.ComplianceUpdateOut])
def list_compliance_updates(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.ComplianceUpdate)


@router.post("/updates", response_model=schemas.ComplianceUpdateOut)
def create_compliance_update(
    payload: schemas.ComplianceUpdateBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.ComplianceUpdate, payload.model_dump())


@router.get("/disclaimers", response_model=list[schemas.ComplianceDisclaimerOut])
def list_disclaimers(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.ComplianceDisclaimer)


@router.post("/disclaimers", response_model=schemas.ComplianceDisclaimerOut)
def create_disclaimer(
    payload: schemas.ComplianceDisclaimerBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.ComplianceDisclaimer, payload.model_dump())
