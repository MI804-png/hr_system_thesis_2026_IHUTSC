"""
Environmental / ESG Workforce Reporting
Diversity metrics, pay gap analysis, inclusion tracking
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/esg-reporting", tags=["ESG Reporting"])


class DiversityMetric(models.Base):
    __tablename__ = "diversity_metrics"

    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String, nullable=False)
    value = Column(Float, default=0.0)
    period = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class GenderPayGapReport(models.Base):
    __tablename__ = "gender_pay_gap_reports"

    id = Column(Integer, primary_key=True, index=True)
    period = Column(String, nullable=False)
    gap_percentage = Column(Float, default=0.0)
    methodology = Column(String, default="median")
    created_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)


@router.post("/diversity-metrics")
def create_diversity_metric(payload: dict, db: Session = Depends(get_db)):
    metric = DiversityMetric(**payload)
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric


@router.get("/diversity-metrics")
def list_diversity_metrics(db: Session = Depends(get_db)):
    return db.query(DiversityMetric).all()


@router.post("/gender-pay-gap")
def create_pay_gap(payload: dict, db: Session = Depends(get_db)):
    report = GenderPayGapReport(**payload)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("/gender-pay-gap")
def list_pay_gap(db: Session = Depends(get_db)):
    return db.query(GenderPayGapReport).all()
