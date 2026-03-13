from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, crud
from .deps import get_db, get_current_user, require_permission

router = APIRouter(
    prefix="/integrations",
    tags=["Integrations"],
)


@router.get("", response_model=List[schemas.IntegrationOut])
def list_integrations(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List all available integrations"""
    return crud.list_all(db, models.Integration)


@router.post("", response_model=schemas.IntegrationOut, dependencies=[Depends(require_permission("integrations.edit"))])
def create_integration(
    payload: schemas.IntegrationBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Add a new integration"""
    return crud.create_item(db, models.Integration, payload.model_dump())


@router.patch("/{integration_id}/toggle", dependencies=[Depends(require_permission("integrations.edit"))])
def toggle_integration(
    integration_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Activate or deactivate an integration"""
    integration = db.query(models.Integration).filter(models.Integration.id == integration_id).first()
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    
    integration.is_active = is_active
    db.commit()
    return {"message": f"Integration {'activated' if is_active else 'deactivated'}"}


@router.post("/{integration_id}/sync", dependencies=[Depends(require_permission("integrations.edit"))])
def sync_integration(
    integration_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Sync data with external integration"""
    from datetime import datetime
    
    integration = db.query(models.Integration).filter(models.Integration.id == integration_id).first()
    if not integration:
        raise HTTPException(status_code=404, detail="Integration not found")
    
    if not integration.is_active:
        raise HTTPException(status_code=400, detail="Integration is not active")
    
    # Here you would implement actual sync logic with external API
    integration.last_sync = datetime.utcnow()
    db.commit()
    
    return {"message": "Integration sync completed", "synced_at": datetime.now()}
