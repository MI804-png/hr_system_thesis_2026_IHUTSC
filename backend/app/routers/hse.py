"""
Health, Safety, and Environment (HSE)
Incidents, compliance tracking, safety training, risk assessments, hazard logs
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/hse", tags=["Health & Safety"])


class SafetyIncident(models.Base):
    __tablename__ = "safety_incidents"

    id = Column(Integer, primary_key=True, index=True)
    reported_by = Column(String, nullable=False)
    incident_type = Column(String, nullable=False)
    severity = Column(String, default="medium")
    occurred_at = Column(DateTime, default=datetime.utcnow)
    description = Column(Text, nullable=True)
    status = Column(String, default="open")


class SafetyTraining(models.Base):
    __tablename__ = "safety_training"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, nullable=False)
    training_name = Column(String, nullable=False)
    completion_status = Column(String, default="pending")
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)


class RiskAssessment(models.Base):
    __tablename__ = "risk_assessments"

    id = Column(Integer, primary_key=True, index=True)
    area = Column(String, nullable=False)
    risk_level = Column(String, default="medium")
    assessed_at = Column(DateTime, default=datetime.utcnow)
    mitigation_plan = Column(Text, nullable=True)


@router.post("/incidents")
def create_incident(payload: dict, db: Session = Depends(get_db)):
    incident = SafetyIncident(**payload)
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.get("/incidents")
def list_incidents(db: Session = Depends(get_db)):
    return db.query(SafetyIncident).all()


@router.post("/training")
def create_training(payload: dict, db: Session = Depends(get_db)):
    training = SafetyTraining(**payload)
    db.add(training)
    db.commit()
    db.refresh(training)
    return training


@router.get("/training")
def list_training(db: Session = Depends(get_db)):
    return db.query(SafetyTraining).all()


@router.post("/risk-assessments")
def create_risk_assessment(payload: dict, db: Session = Depends(get_db)):
    assessment = RiskAssessment(**payload)
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment


@router.get("/risk-assessments")
def list_risk_assessments(db: Session = Depends(get_db)):
    return db.query(RiskAssessment).all()
