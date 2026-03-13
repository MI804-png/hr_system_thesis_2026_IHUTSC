"""
Native Mobile App Support
App releases, push notifications, offline policies
"""
from fastapi import APIRouter, Depends
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models
from .deps import get_db

router = APIRouter(prefix="/mobile-app", tags=["Mobile App"])


class MobileAppRelease(models.Base):
    __tablename__ = "mobile_app_releases"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, nullable=False)
    version = Column(String, nullable=False)
    status = Column(String, default="active")
    released_at = Column(DateTime, default=datetime.utcnow)
    notes = Column(Text, nullable=True)


class OfflinePolicy(models.Base):
    __tablename__ = "mobile_offline_policies"

    id = Column(Integer, primary_key=True, index=True)
    enabled = Column(Boolean, default=True)
    max_offline_hours = Column(Integer, default=8)
    created_at = Column(DateTime, default=datetime.utcnow)


@router.post("/releases")
def create_release(payload: dict, db: Session = Depends(get_db)):
    release = MobileAppRelease(**payload)
    db.add(release)
    db.commit()
    db.refresh(release)
    return release


@router.get("/releases")
def list_releases(db: Session = Depends(get_db)):
    return db.query(MobileAppRelease).all()


@router.post("/offline-policies")
def create_offline_policy(payload: dict, db: Session = Depends(get_db)):
    policy = OfflinePolicy(**payload)
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return policy


@router.get("/offline-policies")
def list_offline_policies(db: Session = Depends(get_db)):
    return db.query(OfflinePolicy).all()
