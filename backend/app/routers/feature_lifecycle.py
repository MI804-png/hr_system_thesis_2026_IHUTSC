"""
Feature Lifecycle Management
Handles staged rollouts, kill switches, A/B testing, and feature usage analytics
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, ForeignKey
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, Dict, List
from .. import models, schemas, crud
from .deps import get_db

router = APIRouter(prefix="/feature-lifecycle", tags=["Feature Lifecycle"])


class FeatureFlag(models.Base):
    __tablename__ = "feature_flags"
    
    id = Column(Integer, primary_key=True, index=True)
    feature_name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="experimental")  # experimental, beta, ga, deprecated
    rollout_percentage = Column(Integer, default=0)  # 0-100
    kill_switch = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    min_plan = Column(String, default="starter")  # starter, pro, enterprise
    required_beta_flag = Column(Boolean, default=False)


class FeatureUsageAnalytics(models.Base):
    __tablename__ = "feature_usage_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, nullable=False)
    feature_name = Column(String, nullable=False)
    usage_count = Column(Integer, default=0)
    last_used = Column(DateTime, nullable=True)
    time_spent_seconds = Column(Integer, default=0)
    success_rate = Column(Float, default=1.0)  # 0-1
    created_at = Column(DateTime, default=datetime.utcnow)


class ABTestVariant(models.Base):
    __tablename__ = "ab_test_variants"
    
    id = Column(Integer, primary_key=True, index=True)
    test_name = Column(String, nullable=False)
    feature_name = Column(String, nullable=False)
    variant_a_name = Column(String)
    variant_a_percentage = Column(Integer, default=50)
    variant_b_name = Column(String)
    variant_b_percentage = Column(Integer, default=50)
    metric_tracked = Column(String)  # conversion, latency, adoption_rate
    status = Column(String, default="active")  # active, paused, completed
    created_at = Column(DateTime, default=datetime.utcnow)


class FeatureFlagBase(schemas.BaseModel):
    feature_name: str
    description: Optional[str] = None
    status: str = "experimental"
    rollout_percentage: int = 0
    kill_switch: bool = False
    min_plan: str = "starter"
    required_beta_flag: bool = False


class FeatureFlagOut(FeatureFlagBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/flags", response_model=FeatureFlagOut)
def create_feature_flag(
    payload: FeatureFlagBase,
    db: Session = Depends(get_db)
):
    """Create a new feature flag"""
    flag = FeatureFlag(**payload.model_dump())
    db.add(flag)
    db.commit()
    db.refresh(flag)
    return flag


@router.get("/flags")
def list_feature_flags(db: Session = Depends(get_db)):
    """List all feature flags with status"""
    flags = db.query(FeatureFlag).all()
    return [
        {
            "feature_name": f.feature_name,
            "status": f.status,
            "rollout_percentage": f.rollout_percentage,
            "kill_switch": f.kill_switch,
            "min_plan": f.min_plan,
        }
        for f in flags
    ]


@router.put("/flags/{feature_name}/rollout")
def update_rollout_percentage(
    feature_name: str,
    rollout_percentage: int,
    db: Session = Depends(get_db)
):
    """Update rollout percentage for staged deployment (0-100)"""
    flag = db.query(FeatureFlag).filter(
        FeatureFlag.feature_name == feature_name
    ).first()
    
    if not flag:
        raise HTTPException(status_code=404, detail="Feature flag not found")
    
    if not (0 <= rollout_percentage <= 100):
        raise HTTPException(status_code=400, detail="Rollout must be 0-100")
    
    flag.rollout_percentage = rollout_percentage
    if rollout_percentage == 100:
        flag.status = "ga"
    elif rollout_percentage > 0:
        flag.status = "beta"
    else:
        flag.status = "experimental"
    
    db.commit()
    db.refresh(flag)
    
    return {
        "feature_name": flag.feature_name,
        "rollout_percentage": flag.rollout_percentage,
        "status": flag.status
    }


@router.put("/flags/{feature_name}/kill-switch")
def toggle_kill_switch(
    feature_name: str,
    kill_switch: bool,
    db: Session = Depends(get_db)
):
    """Emergency kill switch for feature"""
    flag = db.query(FeatureFlag).filter(
        FeatureFlag.feature_name == feature_name
    ).first()
    
    if not flag:
        raise HTTPException(status_code=404, detail="Feature flag not found")
    
    flag.kill_switch = kill_switch
    db.commit()
    
    return {
        "feature_name": flag.feature_name,
        "kill_switch": kill_switch,
        "status": "feature disabled" if kill_switch else "feature enabled"
    }


@router.get("/flags/{feature_name}/enabled")
def check_feature_enabled(
    feature_name: str,
    company_id: Optional[int] = None,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """
    Check if feature is enabled for user/company
    Returns: enabled (bool), reason (str)
    """
    flag = db.query(FeatureFlag).filter(
        FeatureFlag.feature_name == feature_name
    ).first()
    
    if not flag:
        return {"enabled": False, "reason": "Feature not found"}
    
    # Check kill switch first
    if flag.kill_switch:
        return {"enabled": False, "reason": "Feature disabled via kill switch"}
    
    # Check if fully rolled out
    if flag.rollout_percentage == 100:
        return {"enabled": True, "reason": "Feature fully rolled out"}
    
    # Check if currently disabled
    if flag.rollout_percentage == 0:
        return {"enabled": False, "reason": "Feature not yet rolled out"}
    
    # Determine rollout based on user/company ID hash
    if user_id:
        hash_val = hash(f"{feature_name}:{user_id}") % 100
        enabled = hash_val < flag.rollout_percentage
        return {
            "enabled": enabled,
            "reason": f"Rollout {flag.rollout_percentage}%, hash={hash_val}"
        }
    
    return {
        "enabled": flag.rollout_percentage > 0,
        "reason": f"Feature in {flag.status} with {flag.rollout_percentage}% rollout"
    }


@router.post("/usage-analytics")
def record_feature_usage(
    company_id: int,
    feature_name: str,
    time_spent_seconds: int = 0,
    success: bool = True,
    db: Session = Depends(get_db)
):
    """Record feature usage for analytics"""
    analytics = db.query(FeatureUsageAnalytics).filter(
        FeatureUsageAnalytics.company_id == company_id,
        FeatureUsageAnalytics.feature_name == feature_name
    ).first()
    
    if not analytics:
        analytics = FeatureUsageAnalytics(
            company_id=company_id,
            feature_name=feature_name
        )
        db.add(analytics)
    
    analytics.usage_count += 1
    analytics.last_used = datetime.utcnow()
    analytics.time_spent_seconds += time_spent_seconds
    
    # Update success rate
    total = analytics.usage_count
    current_successes = int(analytics.success_rate * (total - 1))
    new_successes = current_successes + (1 if success else 0)
    analytics.success_rate = new_successes / total if total > 0 else 1.0
    
    db.commit()
    
    return {"recorded": True, "feature": feature_name}


@router.get("/usage-analytics/{company_id}")
def get_feature_usage_analytics(company_id: int, db: Session = Depends(get_db)):
    """Get feature usage analytics for company"""
    analytics = db.query(FeatureUsageAnalytics).filter(
        FeatureUsageAnalytics.company_id == company_id
    ).all()
    
    return [
        {
            "feature_name": a.feature_name,
            "usage_count": a.usage_count,
            "time_spent_hours": a.time_spent_seconds / 3600,
            "success_rate": a.success_rate,
            "last_used": a.last_used.isoformat() if a.last_used else None,
        }
        for a in analytics
    ]


@router.post("/ab-tests")
def create_ab_test(
    test_name: str,
    feature_name: str,
    variant_a_name: str,
    variant_b_name: str,
    metric_tracked: str,
    db: Session = Depends(get_db)
):
    """Create A/B test variant"""
    test = ABTestVariant(
        test_name=test_name,
        feature_name=feature_name,
        variant_a_name=variant_a_name,
        variant_b_name=variant_b_name,
        metric_tracked=metric_tracked,
    )
    db.add(test)
    db.commit()
    db.refresh(test)
    
    return {
        "test_name": test.test_name,
        "feature_name": test.feature_name,
        "variant_a": f"{test.variant_a_name} (50%)",
        "variant_b": f"{test.variant_b_name} (50%)",
        "metric": test.metric_tracked,
    }


@router.get("/ab-tests/{test_name}/variant")
def get_ab_test_variant(test_name: str, user_id: int, db: Session = Depends(get_db)):
    """Get which variant user sees in A/B test"""
    test = db.query(ABTestVariant).filter(
        ABTestVariant.test_name == test_name
    ).first()
    
    if not test:
        raise HTTPException(status_code=404, detail="A/B test not found")
    
    # Hash-based variant assignment (consistent per user)
    hash_val = hash(f"{test_name}:{user_id}") % 100
    variant = "A" if hash_val < 50 else "B"
    
    return {
        "test_name": test_name,
        "user_id": user_id,
        "variant": variant,
        "variant_name": test.variant_a_name if variant == "A" else test.variant_b_name,
    }
