"""
Advanced Labor Relations & Union Management
Collective bargaining, union dues, grievances, labor disputes, works council
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/labor-relations", tags=["Labor Relations"])


class CollectiveBargainingAgreement(models.Base):
    __tablename__ = "collective_bargaining_agreements"

    id = Column(Integer, primary_key=True, index=True)
    union_name = Column(String, nullable=False)
    agreement_title = Column(String, nullable=False)
    effective_from = Column(DateTime, default=datetime.utcnow)
    effective_to = Column(DateTime, nullable=True)
    status = Column(String, default="active")
    summary = Column(Text, nullable=True)


class UnionDuesRule(models.Base):
    __tablename__ = "union_dues_rules"

    id = Column(Integer, primary_key=True, index=True)
    union_name = Column(String, nullable=False)
    calculation_method = Column(String, default="percent")
    rate = Column(Float, default=0.0)
    currency = Column(String, default="USD")
    effective_from = Column(DateTime, default=datetime.utcnow)


class GrievanceCase(models.Base):
    __tablename__ = "grievance_cases"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, nullable=False)
    category = Column(String, nullable=False)
    status = Column(String, default="open")
    opened_at = Column(DateTime, default=datetime.utcnow)
    details = Column(Text, nullable=True)


@router.post("/agreements")
def create_agreement(payload: dict, db: Session = Depends(get_db)):
    agreement = CollectiveBargainingAgreement(**payload)
    db.add(agreement)
    db.commit()
    db.refresh(agreement)
    return agreement


@router.get("/agreements")
def list_agreements(db: Session = Depends(get_db)):
    return db.query(CollectiveBargainingAgreement).all()


@router.post("/dues-rules")
def create_dues_rule(payload: dict, db: Session = Depends(get_db)):
    rule = UnionDuesRule(**payload)
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.get("/dues-rules")
def list_dues_rules(db: Session = Depends(get_db)):
    return db.query(UnionDuesRule).all()


@router.post("/grievances")
def create_grievance(payload: dict, db: Session = Depends(get_db)):
    grievance = GrievanceCase(**payload)
    db.add(grievance)
    db.commit()
    db.refresh(grievance)
    return grievance


@router.get("/grievances")
def list_grievances(db: Session = Depends(get_db)):
    return db.query(GrievanceCase).all()
