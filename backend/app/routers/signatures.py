from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_employee_for_user

router = APIRouter(
    prefix="/signatures",
    tags=["Digital Signatures"],
)


@router.post("", response_model=schemas.SignatureOut)
def create_signature(
    payload: schemas.SignatureCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Sign a document digitally"""
    employee = get_employee_for_user(user, db)
    if not employee:
        raise HTTPException(status_code=403, detail="Employee record not found")
    
    # Get IP and device info
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent", "Unknown")
    
    signature = models.Signature(
        document_type=payload.document_type,
        document_id=payload.document_id,
        employee_id=employee.id,
        signature_data=payload.signature_data,
        ip_address=ip_address,
        device_info=user_agent,
        verified=True  # Auto-verify for now
    )
    
    db.add(signature)
    db.commit()
    db.refresh(signature)
    
    return signature


@router.get("/document/{document_type}/{document_id}", response_model=List[schemas.SignatureOut])
def get_document_signatures(
    document_type: str,
    document_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get all signatures for a document"""
    return db.query(models.Signature).filter(
        models.Signature.document_type == document_type,
        models.Signature.document_id == document_id
    ).all()


@router.get("/my-signatures", response_model=List[schemas.SignatureOut])
def get_my_signatures(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get all signatures by current user"""
    employee = get_employee_for_user(user, db)
    if not employee:
        return []
    
    return db.query(models.Signature).filter(
        models.Signature.employee_id == employee.id
    ).order_by(models.Signature.signed_at.desc()).all()
