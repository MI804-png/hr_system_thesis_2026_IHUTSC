"""
Advanced Case Management (HR Ticketing)
Case submission, categories, confidential routing, SLA tracking, analytics
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/case-management", tags=["Case Management"])


class HRCase(models.Base):
    __tablename__ = "hr_cases"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, nullable=False)
    category = Column(String, nullable=False)
    priority = Column(String, default="normal")
    status = Column(String, default="open")
    opened_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    confidential = Column(String, default="standard")
    description = Column(Text, nullable=True)


class CaseSLA(models.Base):
    __tablename__ = "case_sla_policies"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, nullable=False)
    response_hours = Column(Integer, default=24)
    resolution_hours = Column(Integer, default=120)
    created_at = Column(DateTime, default=datetime.utcnow)


@router.post("/cases")
def create_case(payload: dict, db: Session = Depends(get_db)):
    case = HRCase(**payload)
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


@router.get("/cases")
def list_cases(db: Session = Depends(get_db)):
    return db.query(HRCase).all()


@router.post("/sla-policies")
def create_sla(payload: dict, db: Session = Depends(get_db)):
    sla = CaseSLA(**payload)
    db.add(sla)
    db.commit()
    db.refresh(sla)
    return sla


@router.get("/sla-policies")
def list_sla(db: Session = Depends(get_db)):
    return db.query(CaseSLA).all()
