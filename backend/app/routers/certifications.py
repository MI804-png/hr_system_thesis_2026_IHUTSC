"""
Enterprise Certifications & Compliance Readiness
SOC 2, ISO 27001, GDPR DPIA, pen-test, vendor risk packages
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/certifications", tags=["Certifications"])


class ComplianceCertification(models.Base):
    __tablename__ = "compliance_certifications"

    id = Column(Integer, primary_key=True, index=True)
    certification = Column(String, nullable=False)
    status = Column(String, default="in_progress")
    target_date = Column(DateTime, nullable=True)
    owner = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class VendorRiskPackage(models.Base):
    __tablename__ = "vendor_risk_packages"

    id = Column(Integer, primary_key=True, index=True)
    package_name = Column(String, nullable=False)
    status = Column(String, default="draft")
    last_updated = Column(DateTime, default=datetime.utcnow)
    contents = Column(Text, nullable=True)


@router.post("/certifications")
def create_certification(payload: dict, db: Session = Depends(get_db)):
    cert = ComplianceCertification(**payload)
    db.add(cert)
    db.commit()
    db.refresh(cert)
    return cert


@router.get("/certifications")
def list_certifications(db: Session = Depends(get_db)):
    return db.query(ComplianceCertification).all()


@router.post("/vendor-risk")
def create_vendor_risk(payload: dict, db: Session = Depends(get_db)):
    package = VendorRiskPackage(**payload)
    db.add(package)
    db.commit()
    db.refresh(package)
    return package


@router.get("/vendor-risk")
def list_vendor_risk(db: Session = Depends(get_db)):
    return db.query(VendorRiskPackage).all()
