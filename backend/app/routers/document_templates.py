from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/document-templates",
    tags=["Document Templates"],
)


@router.get("/templates", response_model=list[schemas.DocumentTemplateOut])
def list_document_templates(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DocumentTemplate)


@router.post("/templates", response_model=schemas.DocumentTemplateOut)
def create_document_template(
    payload: schemas.DocumentTemplateBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DocumentTemplate, payload.model_dump())


@router.get("/variables", response_model=list[schemas.TemplateVariableOut])
def list_template_variables(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.TemplateVariable)


@router.post("/variables", response_model=schemas.TemplateVariableOut)
def create_template_variable(
    payload: schemas.TemplateVariableBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.TemplateVariable, payload.model_dump())


@router.get("/generation-requests", response_model=list[schemas.DocumentGenerationRequestOut])
def list_generation_requests(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DocumentGenerationRequest)


@router.post("/generation-requests", response_model=schemas.DocumentGenerationRequestOut)
def create_generation_request(
    payload: schemas.DocumentGenerationRequestBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    data = payload.model_dump()
    if not data.get("requested_by"):
        data["requested_by"] = user.email
    return crud.create_item(db, models.DocumentGenerationRequest, data)
