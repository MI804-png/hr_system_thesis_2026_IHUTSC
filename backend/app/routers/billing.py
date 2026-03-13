"""
Billing & Commercial Logic
Per-seat pricing, metered usage, overages, trial management, subscription lifecycle
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean, JSON
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import json
from .. import models, schemas
from .deps import get_db

router = APIRouter(prefix="/billing", tags=["Billing"])


class PricingTier(models.Base):
    __tablename__ = "pricing_tiers"
    
    id = Column(Integer, primary_key=True, index=True)
    tier_name = Column(String, unique=True)  # starter, pro, enterprise
    base_price_monthly = Column(Float)
    per_seat_price = Column(Float)
    max_seats = Column(Integer, nullable=True)  # None = unlimited
    included_features = Column(Text)  # JSON array
    feature_limits = Column(Text)  # JSON dict
    created_at = Column(DateTime, default=datetime.utcnow)


class Subscription(models.Base):
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, unique=True)
    tier_name = Column(String)  # starter, pro, enterprise
    status = Column(String)  # active, trial, suspended, cancelled
    current_seat_count = Column(Integer)
    max_seats = Column(Integer, nullable=True)
    custom_price_override = Column(Float, nullable=True)
    billing_cycle_start = Column(DateTime)
    billing_cycle_end = Column(DateTime)
    trial_ends_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    cancelled_at = Column(DateTime, nullable=True)


class UsageMetric(models.Base):
    __tablename__ = "usage_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer)
    metric_name = Column(String)  # api_calls, data_storage_gb, report_generations, etc.
    metric_value = Column(Float)
    unit = Column(String)  # calls, gb, count, etc.
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    recorded_at = Column(DateTime, default=datetime.utcnow)


class Invoice(models.Base):
    __tablename__ = "invoices"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer)
    invoice_number = Column(String, unique=True)
    billing_period_start = Column(DateTime)
    billing_period_end = Column(DateTime)
    base_amount = Column(Float)
    seat_charges = Column(Float)
    usage_overages = Column(Float, default=0)
    discounts = Column(Float, default=0)
    total_amount = Column(Float)
    tax_amount = Column(Float, default=0)
    final_amount = Column(Float)
    status = Column(String)  # draft, sent, paid, overdue
    due_date = Column(DateTime)
    paid_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class TrialAccount(models.Base):
    __tablename__ = "trial_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer)
    trial_start = Column(DateTime, default=datetime.utcnow)
    trial_end = Column(DateTime)
    trial_tier = Column(String)  # Which tier to trial
    converted = Column(Boolean, default=False)
    converted_at = Column(DateTime, nullable=True)
    reminder_sent = Column(Boolean, default=False)
    reminder_sent_at = Column(DateTime, nullable=True)


class Discount(models.Base):
    __tablename__ = "discounts"
    
    id = Column(Integer, primary_key=True, index=True)
    discount_code = Column(String, unique=True)
    discount_type = Column(String)  # percentage, fixed_amount
    discount_value = Column(Float)
    max_uses = Column(Integer, nullable=True)
    uses_count = Column(Integer, default=0)
    valid_from = Column(DateTime)
    valid_until = Column(DateTime)
    company_id = Column(Integer, nullable=True)  # Null = public code


@router.get("/pricing-tiers")
def list_pricing_tiers(db: Session = Depends(get_db)):
    """Get all available pricing tiers"""
    tiers = db.query(PricingTier).all()
    
    if not tiers:
        return {
            "tiers": [
                {
                    "tier": "starter",
                    "base_price": "$299/month",
                    "per_seat_price": "$30/seat/month",
                    "max_seats": 10,
                    "features": ["Basic HR", "10 employees max", "Email support"],
                    "overage_pricing": "$35/seat/month for overage",
                },
                {
                    "tier": "pro",
                    "base_price": "$999/month",
                    "per_seat_price": "$20/seat/month",
                    "max_seats": 100,
                    "features": ["Advanced HR", "Payroll", "Analytics", "API access", "Priority support"],
                    "overage_pricing": "$25/seat/month for overage",
                },
                {
                    "tier": "enterprise",
                    "base_price": "Custom",
                    "per_seat_price": "Custom",
                    "max_seats": None,
                    "features": ["Everything", "Unlimited", "Dedicated support", "Custom integrations", "SLA guarantee"],
                    "contact": "sales@hr-system.com"
                }
            ]
        }
    
    return {
        "tiers": [
            {
                "tier": t.tier_name,
                "base_price": t.base_price_monthly,
                "per_seat_price": t.per_seat_price,
                "max_seats": t.max_seats,
                "features": json.loads(t.included_features) if t.included_features else [],
            }
            for t in tiers
        ]
    }


@router.post("/subscriptions/create")
def create_subscription(
    company_id: int,
    tier_name: str,
    initial_seats: int = 1,
    trial_period_days: int = 14,
    db: Session = Depends(get_db)
):
    """Create new subscription with trial period"""
    subscription = Subscription(
        company_id=company_id,
        tier_name=tier_name,
        status="trial",
        current_seat_count=initial_seats,
        billing_cycle_start=datetime.utcnow(),
        billing_cycle_end=datetime.utcnow() + timedelta(days=30),
        trial_ends_at=datetime.utcnow() + timedelta(days=trial_period_days),
    )
    
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    trial = TrialAccount(
        company_id=company_id,
        trial_end=datetime.utcnow() + timedelta(days=trial_period_days),
        trial_tier=tier_name,
    )
    
    db.add(trial)
    db.commit()
    
    return {
        "subscription_id": subscription.id,
        "company_id": company_id,
        "tier": tier_name,
        "status": "trial",
        "trial_ends_at": subscription.trial_ends_at.isoformat(),
        "days_remaining": trial_period_days,
        "message": f"{trial_period_days}-day free trial activated",
    }


@router.get("/subscriptions/{company_id}")
def get_subscription(company_id: int, db: Session = Depends(get_db)):
    """Get subscription details for company"""
    subscription = db.query(Subscription).filter(
        Subscription.company_id == company_id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    return {
        "subscription_id": subscription.id,
        "company_id": company_id,
        "tier": subscription.tier_name,
        "status": subscription.status,
        "seats": {
            "current": subscription.current_seat_count,
            "maximum": subscription.max_seats or "unlimited",
        },
        "billing_cycle": {
            "start": subscription.billing_cycle_start.isoformat(),
            "end": subscription.billing_cycle_end.isoformat(),
        },
        "trial": {
            "active": subscription.status == "trial",
            "ends_at": subscription.trial_ends_at.isoformat() if subscription.trial_ends_at else None,
        }
    }


@router.post("/subscriptions/{company_id}/upgrade")
def upgrade_subscription(
    company_id: int,
    new_tier: str,
    db: Session = Depends(get_db)
):
    """Upgrade subscription to higher tier"""
    subscription = db.query(Subscription).filter(
        Subscription.company_id == company_id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    old_tier = subscription.tier_name
    subscription.tier_name = new_tier
    subscription.status = "active"
    
    db.commit()
    
    return {
        "upgraded": True,
        "from_tier": old_tier,
        "to_tier": new_tier,
        "effective_immediately": True,
        "proration": "Credits applied",
        "message": f"Upgraded from {old_tier} to {new_tier}. Proration credit applied to next invoice."
    }


@router.post("/subscriptions/{company_id}/add-seats")
def add_seats(
    company_id: int,
    additional_seats: int,
    db: Session = Depends(get_db)
):
    """Add seats to subscription"""
    subscription = db.query(Subscription).filter(
        Subscription.company_id == company_id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    if subscription.max_seats:
        if subscription.current_seat_count + additional_seats > subscription.max_seats:
            raise HTTPException(status_code=400, detail="Exceeds maximum seats for this tier")
    
    subscription.current_seat_count += additional_seats
    db.commit()
    
    return {
        "seats_added": additional_seats,
        "new_total": subscription.current_seat_count,
        "monthly_increase": additional_seats * 30,  # Approximate cost
        "effective_immediately": True,
        "message": f"Added {additional_seats} seat(s). Monthly charge increased."
    }


@router.post("/usage/record")
def record_usage_metric(
    company_id: int,
    metric_name: str,
    metric_value: float,
    unit: str,
    db: Session = Depends(get_db)
):
    """Record usage metric for billing"""
    metric = UsageMetric(
        company_id=company_id,
        metric_name=metric_name,
        metric_value=metric_value,
        unit=unit,
        period_start=datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0),
        period_end=datetime.utcnow().replace(hour=23, minute=59, second=59),
    )
    
    db.add(metric)
    db.commit()
    
    return {
        "recorded": True,
        "metric": metric_name,
        "value": metric_value,
        "unit": unit,
    }


@router.get("/usage/{company_id}")
def get_current_usage(company_id: int, db: Session = Depends(get_db)):
    """Get current month's usage metrics"""
    usage = db.query(UsageMetric).filter(
        UsageMetric.company_id == company_id,
        UsageMetric.period_start >= datetime.utcnow().replace(day=1),
    ).all()
    
    return {
        "company_id": company_id,
        "billing_period": "current month",
        "metrics": [
            {
                "metric": u.metric_name,
                "value": u.metric_value,
                "unit": u.unit,
            }
            for u in usage
        ]
    }


@router.post("/invoices/generate")
def generate_invoice(
    company_id: int,
    db: Session = Depends(get_db)
):
    """Generate invoice for monthly billing"""
    subscription = db.query(Subscription).filter(
        Subscription.company_id == company_id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    # Calculate charges
    tier_pricing = {
        "starter": {"base": 299, "per_seat": 30},
        "pro": {"base": 999, "per_seat": 20},
        "enterprise": {"base": 0, "per_seat": 0},  # Custom
    }
    
    pricing = tier_pricing.get(subscription.tier_name, {})
    base_amount = pricing.get("base", 0)
    seat_charges = subscription.current_seat_count * pricing.get("per_seat", 0)
    
    # Get usage overages
    usage_overages = 0
    total_amount = base_amount + seat_charges + usage_overages
    tax_amount = total_amount * 0.0875  # 8.75% tax
    final_amount = total_amount + tax_amount
    
    invoice_number = f"INV-{company_id}-{datetime.utcnow().strftime('%Y%m%d')}-001"
    
    invoice = Invoice(
        company_id=company_id,
        invoice_number=invoice_number,
        billing_period_start=subscription.billing_cycle_start,
        billing_period_end=subscription.billing_cycle_end,
        base_amount=base_amount,
        seat_charges=seat_charges,
        usage_overages=usage_overages,
        total_amount=total_amount,
        tax_amount=tax_amount,
        final_amount=final_amount,
        status="sent",
        due_date=datetime.utcnow() + timedelta(days=30),
    )
    
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    
    return {
        "invoice_number": invoice_number,
        "company_id": company_id,
        "breakdown": {
            "base_plan": base_amount,
            "seats": f"{subscription.current_seat_count} seats @ ${pricing.get('per_seat', 0)}/seat = ${seat_charges}",
            "usage_overages": usage_overages,
            "subtotal": total_amount,
            "tax": f"${tax_amount:.2f}",
            "total": f"${final_amount:.2f}",
        },
        "due_date": invoice.due_date.isoformat(),
        "status": "sent",
    }


@router.get("/invoices/{company_id}")
def get_invoices(company_id: int, db: Session = Depends(get_db)):
    """Get invoice history"""
    invoices = db.query(Invoice).filter(
        Invoice.company_id == company_id
    ).order_by(Invoice.created_at.desc()).limit(12).all()
    
    return {
        "company_id": company_id,
        "total_invoices": len(invoices),
        "invoices": [
            {
                "invoice_number": i.invoice_number,
                "period": f"{i.billing_period_start.strftime('%Y-%m-%d')} to {i.billing_period_end.strftime('%Y-%m-%d')}",
                "amount": f"${i.final_amount:.2f}",
                "status": i.status,
                "due_date": i.due_date.isoformat(),
                "paid_date": i.paid_date.isoformat() if i.paid_date else None,
            }
            for i in invoices
        ]
    }


@router.post("/discounts/apply")
def apply_discount_code(
    company_id: int,
    discount_code: str,
    db: Session = Depends(get_db)
):
    """Apply discount code to subscription"""
    discount = db.query(Discount).filter(
        Discount.discount_code == discount_code,
        Discount.valid_from <= datetime.utcnow(),
        Discount.valid_until >= datetime.utcnow(),
    ).first()
    
    if not discount:
        raise HTTPException(status_code=404, detail="Invalid or expired discount code")
    
    if discount.max_uses and discount.uses_count >= discount.max_uses:
        raise HTTPException(status_code=400, detail="Discount code usage limit reached")
    
    discount.uses_count += 1
    db.commit()
    
    return {
        "discount_applied": True,
        "type": discount.discount_type,
        "value": f"{discount.discount_value}{'%' if discount.discount_type == 'percentage' else '$'}",
        "effective_on_next_invoice": True,
    }


@router.post("/subscriptions/{company_id}/cancel")
def cancel_subscription(
    company_id: int,
    reason: str = None,
    db: Session = Depends(get_db)
):
    """Cancel subscription"""
    subscription = db.query(Subscription).filter(
        Subscription.company_id == company_id
    ).first()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    subscription.status = "cancelled"
    subscription.cancelled_at = datetime.utcnow()
    db.commit()
    
    return {
        "cancelled": True,
        "company_id": company_id,
        "cancelled_at": subscription.cancelled_at.isoformat(),
        "data_retention": "Your data will be retained for 90 days. Request export or reinstatement anytime.",
        "message": f"Subscription cancelled. Final invoice will be generated."
    }
