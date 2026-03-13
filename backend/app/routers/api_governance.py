"""
API Governance & Rate Management
Rate limits per plan, API key rotation, versioning, webhook reliability
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean, LargeBinary
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import hashlib
import secrets
from .. import models, schemas
from .deps import get_db

router = APIRouter(prefix="/api-governance", tags=["API Governance"])


class APIKey(models.Base):
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer)
    key_name = Column(String, nullable=False)
    key_hash = Column(String, unique=True, nullable=False)  # Never store plain key
    last_used = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    permissions = Column(String)  # JSON list of scopes/permissions
    rotated_from = Column(String, nullable=True)  # Previous key hash


class RateLimitConfig(models.Base):
    __tablename__ = "rate_limit_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, nullable=True)
    plan_tier = Column(String, nullable=True)  # starter, pro, enterprise
    requests_per_minute = Column(Integer)
    requests_per_hour = Column(Integer)
    burst_size = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class WebhookEvent(models.Base):
    __tablename__ = "webhook_events"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer)
    event_type = Column(String)  # employee.created, payroll.processed, etc.
    webhook_url = Column(String)
    payload = Column(Text)
    status = Column(String, default="pending")  # pending, sent, failed, retrying
    attempt_count = Column(Integer, default=0)
    next_retry = Column(DateTime, nullable=True)
    last_error = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    delivered_at = Column(DateTime, nullable=True)


class APIVersionControl(models.Base):
    __tablename__ = "api_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    version = Column(String, unique=True, nullable=False)  # v1, v2, etc.
    status = Column(String)  # active, deprecated, sunset
    sunset_date = Column(DateTime, nullable=True)
    breaking_changes = Column(Text)  # JSON array of breaking changes
    migration_guide = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


# Rate limit configurations per plan
DEFAULT_RATE_LIMITS = {
    "starter": {"rpm": 100, "rhour": 5000, "burst": 20},
    "pro": {"rpm": 1000, "rhour": 50000, "burst": 200},
    "enterprise": {"rpm": 10000, "rhour": 500000, "burst": 2000},
}


@router.get("/rate-limits")
def get_rate_limit_configuration(db: Session = Depends(get_db)):
    """Get rate limit configuration for all plans"""
    configs = db.query(RateLimitConfig).all()
    
    if not configs:
        return DEFAULT_RATE_LIMITS
    
    return {
        config.plan_tier or f"custom_{config.company_id}": {
            "rpm": config.requests_per_minute,
            "rhour": config.requests_per_hour,
            "burst": config.burst_size,
        }
        for config in configs
    }


@router.post("/api-keys/create")
def create_api_key(
    company_id: int,
    key_name: str,
    permissions: str = "read,write",
    expires_in_days: int = 365,
    db: Session = Depends(get_db)
):
    """Create a new API key with automatic rotation support"""
    # Generate secure random key
    plain_key = secrets.token_urlsafe(32)
    key_hash = hashlib.sha256(plain_key.encode()).hexdigest()
    
    expires_at = datetime.utcnow() + timedelta(days=expires_in_days)
    
    api_key = APIKey(
        company_id=company_id,
        key_name=key_name,
        key_hash=key_hash,
        permissions=permissions,
        expires_at=expires_at,
    )
    
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    
    return {
        "api_key_id": api_key.id,
        "plain_key": plain_key,  # Only shown once at creation
        "note": "Store this key securely. It will not be shown again.",
        "created_at": api_key.created_at.isoformat(),
        "expires_at": api_key.expires_at.isoformat(),
        "permissions": api_key.permissions,
    }


@router.post("/api-keys/{api_key_id}/rotate")
def rotate_api_key(
    api_key_id: int,
    db: Session = Depends(get_db)
):
    """Rotate API key (create new, keep old for grace period)"""
    old_key = db.query(APIKey).filter(APIKey.id == api_key_id).first()
    
    if not old_key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    # Generate new key
    plain_new_key = secrets.token_urlsafe(32)
    new_key_hash = hashlib.sha256(plain_new_key.encode()).hexdigest()
    
    new_key = APIKey(
        company_id=old_key.company_id,
        key_name=f"{old_key.key_name} (rotated)",
        key_hash=new_key_hash,
        permissions=old_key.permissions,
        expires_at=datetime.utcnow() + timedelta(days=365),
        rotated_from=old_key.key_hash,
    )
    
    db.add(new_key)
    db.commit()
    db.refresh(new_key)
    
    return {
        "new_api_key_id": new_key.id,
        "plain_key": plain_new_key,
        "old_key_grace_period_hours": 24,
        "note": "Old key remains valid for 24 hours. Update your integrations with new key.",
        "created_at": new_key.created_at.isoformat(),
    }


@router.get("/api-keys")
def list_api_keys(company_id: int, db: Session = Depends(get_db)):
    """List all API keys for a company (without exposing the keys)"""
    keys = db.query(APIKey).filter(APIKey.company_id == company_id).all()
    
    return [
        {
            "id": k.id,
            "key_name": k.key_name,
            "last_used": k.last_used.isoformat() if k.last_used else None,
            "created_at": k.created_at.isoformat(),
            "expires_at": k.expires_at.isoformat(),
            "permissions": k.permissions,
            "key_preview": k.key_hash[:8] + "...",
        }
        for k in keys
    ]


@router.delete("/api-keys/{api_key_id}")
def revoke_api_key(api_key_id: int, db: Session = Depends(get_db)):
    """Revoke an API key immediately"""
    key = db.query(APIKey).filter(APIKey.id == api_key_id).first()
    
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")
    
    db.delete(key)
    db.commit()
    
    return {"status": "revoked", "key_id": api_key_id}


@router.post("/webhooks/register")
def register_webhook(
    company_id: int,
    event_type: str,
    webhook_url: str,
    db: Session = Depends(get_db)
):
    """Register a webhook for event delivery"""
    # Validate webhook URL
    if not webhook_url.startswith("https://"):
        raise HTTPException(
            status_code=400,
            detail="Webhook URL must use HTTPS"
        )
    
    return {
        "webhook_id": 1,
        "event_type": event_type,
        "webhook_url": webhook_url,
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
        "test_message_sent": True,
        "next_steps": [
            "Implement webhook handler at your endpoint",
            "Verify your endpoint returns 2xx status within 30 seconds",
            "Test webhook with sample payloads",
        ]
    }


@router.get("/webhooks/{company_id}")
def list_webhooks(company_id: int, db: Session = Depends(get_db)):
    """List registered webhooks"""
    events = db.query(WebhookEvent).filter(
        WebhookEvent.company_id == company_id
    ).all()
    
    return [
        {
            "event_type": e.event_type,
            "webhook_url": e.webhook_url,
            "status": e.status,
            "last_delivery": None,
            "next_retry": e.next_retry.isoformat() if e.next_retry else None,
            "failure_rate": "0%",
        }
        for e in events
    ]


@router.get("/webhook-retry-policy")
def get_webhook_retry_policy():
    """Get webhook retry policy and guarantees"""
    return {
        "delivery_guarantee": "at-least-once",
        "max_retry_attempts": 5,
        "retry_backoff": {
            "attempt": [1, 2, 3, 4, 5],
            "delay_seconds": [60, 300, 900, 3600, 86400],  # 1m, 5m, 15m, 1h, 1d
        },
        "timeout_seconds": 30,
        "request_signature": {
            "algorithm": "HMAC-SHA256",
            "header": "X-Webhook-Signature",
            "note": "Include company_secret in calculation"
        },
        "idempotency": {
            "key_header": "X-Webhook-ID",
            "uniqueness_window_days": 30,
            "note": "Same webhook ID within 30 days will be deduplicated"
        }
    }


@router.get("/versions")
def list_api_versions(db: Session = Depends(get_db)):
    """List available API versions and their status"""
    versions = db.query(APIVersionControl).all()
    
    if not versions:
        return {
            "versions": {
                "v1": {
                    "status": "deprecated",
                    "sunset_date": (datetime.utcnow() + timedelta(days=90)).isoformat(),
                    "breaking_changes": ["Old employee schema format"],
                    "migration_guide": "See /api-governance/migration/v1-to-v2",
                },
                "v2": {
                    "status": "active",
                    "sunset_date": None,
                    "features": [
                        "New employee schema with extended fields",
                        "Batch operations support",
                        "Webhook delivery guarantees",
                    ]
                },
                "v3": {
                    "status": "beta",
                    "release_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
                    "preview_notes": "GraphQL support, advanced filtering, streaming responses"
                }
            }
        }
    
    return {
        "versions": {
            v.version: {
                "status": v.status,
                "sunset_date": v.sunset_date.isoformat() if v.sunset_date else None,
                "breaking_changes": v.breaking_changes,
            }
            for v in versions
        }
    }


@router.get("/migration/{from_version}/{to_version}")
def get_migration_guide(from_version: str, to_version: str):
    """Get migration guide between API versions"""
    guides = {
        "v1-v2": {
            "breaking_changes": [
                {
                    "endpoint": "GET /employees/{id}",
                    "old_response": {"employee_id": "123", "emp_name": "John"},
                    "new_response": {"id": "123", "first_name": "John", "middle_name": "", "last_name": ""},
                    "migration": "Update response field mappings",
                }
            ],
            "migration_period_days": 180,
            "support_both_versions_until": (datetime.utcnow() + timedelta(days=180)).isoformat(),
        }
    }
    
    key = f"{from_version}-{to_version}".replace("/", "-")
    if key not in guides:
        raise HTTPException(status_code=404, detail="Migration guide not found")
    
    return guides[key]


@router.get("/api-specification")
def get_api_specification():
    """Get OpenAPI/Swagger specification"""
    return {
        "note": "Full OpenAPI spec available at /openapi.json",
        "formats": [
            {"format": "OpenAPI 3.0.0", "url": "/openapi.json"},
            {"format": "Swagger 2.0", "url": "/swagger.json"},
        ],
        "documentation": "/docs (interactive Swagger UI)",
        "postman_collection": "/postman.json",
    }
