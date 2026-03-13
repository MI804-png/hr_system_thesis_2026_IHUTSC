from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/data-governance",
    tags=["Data Governance"],
)


@router.get("/retention-policies", response_model=list[schemas.DataRetentionPolicyOut])
def list_retention_policies(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DataRetentionPolicy)


@router.post("/retention-policies", response_model=schemas.DataRetentionPolicyOut)
def create_retention_policy(
    payload: schemas.DataRetentionPolicyBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DataRetentionPolicy, payload.model_dump())


@router.get("/purge-rules", response_model=list[schemas.DataPurgeRuleOut])
def list_purge_rules(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DataPurgeRule)


@router.post("/purge-rules", response_model=schemas.DataPurgeRuleOut)
def create_purge_rule(
    payload: schemas.DataPurgeRuleBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DataPurgeRule, payload.model_dump())


@router.get("/anonymization-jobs", response_model=list[schemas.DataAnonymizationJobOut])
def list_anonymization_jobs(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DataAnonymizationJob)


@router.post("/anonymization-jobs", response_model=schemas.DataAnonymizationJobOut)
def create_anonymization_job(
    payload: schemas.DataAnonymizationJobBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DataAnonymizationJob, payload.model_dump())


@router.get("/classification-tags", response_model=list[schemas.DataClassificationTagOut])
def list_classification_tags(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DataClassificationTag)


@router.post("/classification-tags", response_model=schemas.DataClassificationTagOut)
def create_classification_tag(
    payload: schemas.DataClassificationTagBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DataClassificationTag, payload.model_dump())


@router.get("/access-logs", response_model=list[schemas.DataAccessLogOut])
def list_access_logs(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DataAccessLog)


@router.post("/access-logs", response_model=schemas.DataAccessLogOut)
def create_access_log(
    payload: schemas.DataAccessLogBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DataAccessLog, payload.model_dump())
