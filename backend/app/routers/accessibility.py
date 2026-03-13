"""
Accessibility & Compliance Layer
WCAG/ADA readiness, audits, screen reader optimization
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/accessibility", tags=["Accessibility"])


class AccessibilityAudit(models.Base):
    __tablename__ = "accessibility_audits"

    id = Column(Integer, primary_key=True, index=True)
    standard = Column(String, default="WCAG 2.1")
    status = Column(String, default="in_progress")
    score = Column(String, default="AA")
    audited_at = Column(DateTime, default=datetime.utcnow)
    findings = Column(Text, nullable=True)


class AccessibilityIssue(models.Base):
    __tablename__ = "accessibility_issues"

    id = Column(Integer, primary_key=True, index=True)
    area = Column(String, nullable=False)
    severity = Column(String, default="medium")
    description = Column(Text, nullable=True)
    status = Column(String, default="open")
    created_at = Column(DateTime, default=datetime.utcnow)


@router.post("/audits")
def create_audit(payload: dict, db: Session = Depends(get_db)):
    audit = AccessibilityAudit(**payload)
    db.add(audit)
    db.commit()
    db.refresh(audit)
    return audit


@router.get("/audits")
def list_audits(db: Session = Depends(get_db)):
    return db.query(AccessibilityAudit).all()


@router.post("/issues")
def create_issue(payload: dict, db: Session = Depends(get_db)):
    issue = AccessibilityIssue(**payload)
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return issue


@router.get("/issues")
def list_issues(db: Session = Depends(get_db)):
    return db.query(AccessibilityIssue).all()
