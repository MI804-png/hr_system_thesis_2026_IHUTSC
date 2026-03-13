from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/org-modeling",
    tags=["Organizational Modeling"],
)


@router.get("/cost-centers", response_model=list[schemas.CostCenterOut])
def list_cost_centers(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.CostCenter)


@router.post("/cost-centers", response_model=schemas.CostCenterOut)
def create_cost_center(
    payload: schemas.CostCenterBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.CostCenter, payload.model_dump())


@router.get("/business-units", response_model=list[schemas.BusinessUnitOut])
def list_business_units(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.BusinessUnit)


@router.post("/business-units", response_model=schemas.BusinessUnitOut)
def create_business_unit(
    payload: schemas.BusinessUnitBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.BusinessUnit, payload.model_dump())


@router.get("/legal-entities", response_model=list[schemas.LegalEntityOut])
def list_legal_entities(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.LegalEntity)


@router.post("/legal-entities", response_model=schemas.LegalEntityOut)
def create_legal_entity(
    payload: schemas.LegalEntityBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.LegalEntity, payload.model_dump())


@router.get("/matrix-links", response_model=list[schemas.OrgMatrixLinkOut])
def list_matrix_links(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.OrgMatrixLink)


@router.post("/matrix-links", response_model=schemas.OrgMatrixLinkOut)
def create_matrix_link(
    payload: schemas.OrgMatrixLinkBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.OrgMatrixLink, payload.model_dump())


@router.get("/shared-services", response_model=list[schemas.SharedServiceOut])
def list_shared_services(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.SharedService)


@router.post("/shared-services", response_model=schemas.SharedServiceOut)
def create_shared_service(
    payload: schemas.SharedServiceBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.SharedService, payload.model_dump())
