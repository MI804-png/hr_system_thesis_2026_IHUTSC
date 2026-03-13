"""
Global Mobility & Expat Management
Visa tracking, relocation packages, tax equalization, assignment lifecycle
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/global-mobility", tags=["Global Mobility"])


class VisaPermit(models.Base):
    __tablename__ = "visa_permits"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, nullable=False)
    country = Column(String, nullable=False)
    visa_type = Column(String, nullable=False)
    status = Column(String, default="active")
    issued_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)


class RelocationPackage(models.Base):
    __tablename__ = "relocation_packages"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, nullable=False)
    destination_country = Column(String, nullable=False)
    budget_amount = Column(Float, default=0.0)
    currency = Column(String, default="USD")
    status = Column(String, default="approved")
    created_at = Column(DateTime, default=datetime.utcnow)
    details = Column(Text, nullable=True)


class ExpatAssignment(models.Base):
    __tablename__ = "expat_assignments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, nullable=False)
    home_country = Column(String, nullable=False)
    host_country = Column(String, nullable=False)
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime, nullable=True)
    status = Column(String, default="active")
    tax_equalization = Column(String, default="standard")


@router.post("/visas")
def create_visa(payload: dict, db: Session = Depends(get_db)):
    visa = VisaPermit(**payload)
    db.add(visa)
    db.commit()
    db.refresh(visa)
    return visa


@router.get("/visas")
def list_visas(db: Session = Depends(get_db)):
    return db.query(VisaPermit).all()


@router.post("/relocation-packages")
def create_relocation(payload: dict, db: Session = Depends(get_db)):
    package = RelocationPackage(**payload)
    db.add(package)
    db.commit()
    db.refresh(package)
    return package


@router.get("/relocation-packages")
def list_relocations(db: Session = Depends(get_db)):
    return db.query(RelocationPackage).all()


@router.post("/assignments")
def create_assignment(payload: dict, db: Session = Depends(get_db)):
    assignment = ExpatAssignment(**payload)
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.get("/assignments")
def list_assignments(db: Session = Depends(get_db)):
    return db.query(ExpatAssignment).all()
