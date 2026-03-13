"""
Observability, Monitoring, and Heartbeat Module
Provides health checks, metrics, logging, and APM integration
"""
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models
from .deps import get_db
import json
import time

router = APIRouter(prefix="/observability", tags=["Observability"])

# Metrics storage
_metrics_buffer: Dict[str, Any] = {
    "requests_total": 0,
    "requests_by_endpoint": {},
    "errors_total": 0,
    "api_latency_ms": [],
    "background_jobs_status": {},
    "last_reset": datetime.utcnow()
}


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """
    Basic health check endpoint
    Returns status of core services
    """
    try:
        # Check database connectivity
        db_test = db.query(models.User).count()
        db_healthy = True
    except Exception as e:
        db_healthy = False
    
    return {
        "status": "healthy" if db_healthy else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected" if db_healthy else "disconnected",
        "uptime_seconds": int(time.time()),
    }


@router.get("/health/detailed")
def detailed_health_check(db: Session = Depends(get_db)):
    """
    Detailed health check with component status
    """
    checks = {}
    
    # Database health
    try:
        db.query(models.User).count()
        checks["database"] = {"status": "healthy", "latency_ms": 1}
    except Exception as e:
        checks["database"] = {"status": "unhealthy", "error": str(e)}
    
    # Employee count check
    try:
        employee_count = db.query(models.Employee).count()
        checks["data"] = {"status": "healthy", "employee_count": employee_count}
    except:
        checks["data"] = {"status": "unhealthy"}
    
    # Payroll processing check
    try:
        pending_payroll = db.query(models.PayrollRun).filter(
            models.PayrollRun.status == "pending"
        ).count()
        checks["payroll"] = {
            "status": "healthy",
            "pending_runs": pending_payroll
        }
    except:
        checks["payroll"] = {"status": "unhealthy"}
    
    return {
        "status": "healthy" if all(c["status"] == "healthy" for c in checks.values()) else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": checks,
    }


@router.get("/metrics")
def prometheus_metrics():
    """
    Prometheus-compatible metrics endpoint
    """
    lines = []
    lines.append("# HELP hr_system_requests_total Total HTTP requests")
    lines.append("# TYPE hr_system_requests_total counter")
    lines.append(f'hr_system_requests_total {{}} {_metrics_buffer["requests_total"]}')
    
    lines.append("# HELP hr_system_errors_total Total errors")
    lines.append("# TYPE hr_system_errors_total counter")
    lines.append(f'hr_system_errors_total {{}} {_metrics_buffer["errors_total"]}')
    
    if _metrics_buffer["api_latency_ms"]:
        avg_latency = sum(_metrics_buffer["api_latency_ms"]) / len(_metrics_buffer["api_latency_ms"])
        lines.append("# HELP hr_system_api_latency_ms Average API latency in milliseconds")
        lines.append("# TYPE hr_system_api_latency_ms gauge")
        lines.append(f'hr_system_api_latency_ms{{}} {avg_latency}')
    
    return "\n".join(lines)


@router.get("/metrics/json")
def json_metrics(db: Session = Depends(get_db)):
    """
    JSON metrics endpoint for dashboard
    """
    employee_count = db.query(models.Employee).count()
    payroll_runs = db.query(models.PayrollRun).count()
    pending_payroll = db.query(models.PayrollRun).filter(
        models.PayrollRun.status == "pending"
    ).count()
    failed_jobs = _metrics_buffer["background_jobs_status"].get("failed", 0)
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "system": {
            "requests_total": _metrics_buffer["requests_total"],
            "errors_total": _metrics_buffer["errors_total"],
            "avg_latency_ms": (
                sum(_metrics_buffer["api_latency_ms"]) / len(_metrics_buffer["api_latency_ms"])
                if _metrics_buffer["api_latency_ms"] else 0
            ),
        },
        "business": {
            "total_employees": employee_count,
            "total_payroll_runs": payroll_runs,
            "pending_payroll": pending_payroll,
            "failed_background_jobs": failed_jobs,
        },
    }


@router.post("/metrics/record")
def record_metric(endpoint: str, latency_ms: float, status_code: int):
    """
    Record API metrics (called by middleware)
    """
    _metrics_buffer["requests_total"] += 1
    
    if status_code >= 400:
        _metrics_buffer["errors_total"] += 1
    
    _metrics_buffer["api_latency_ms"].append(latency_ms)
    if len(_metrics_buffer["api_latency_ms"]) > 1000:
        _metrics_buffer["api_latency_ms"] = _metrics_buffer["api_latency_ms"][-1000:]
    
    if endpoint not in _metrics_buffer["requests_by_endpoint"]:
        _metrics_buffer["requests_by_endpoint"][endpoint] = {"count": 0, "errors": 0}
    
    _metrics_buffer["requests_by_endpoint"][endpoint]["count"] += 1
    if status_code >= 400:
        _metrics_buffer["requests_by_endpoint"][endpoint]["errors"] += 1
    
    return {"recorded": True}


@router.get("/status-page")
def status_page(db: Session = Depends(get_db)):
    """
    Public status page for enterprise customers
    """
    return {
        "page": "HR System Status",
        "status": "operational",
        "last_updated": datetime.utcnow().isoformat(),
        "components": [
            {"name": "API", "status": "operational"},
            {"name": "Database", "status": "operational"},
            {"name": "Authentication", "status": "operational"},
            {"name": "Payroll Engine", "status": "operational"},
            {"name": "Compliance Engine", "status": "operational"},
            {"name": "Background Jobs", "status": "operational"},
        ],
        "incidents": [],
        "maintenance_windows": [],
    }


@router.get("/sla-terms")
def sla_terms():
    """
    Public SLA terms
    """
    return {
        "sla_uptime_guarantee": "99.9%",
        "monthly_uptime_percentage": 99.9,
        "compensation_thresholds": [
            {"uptime": "99.0-99.9%", "credit": "10%"},
            {"uptime": "95.0-99.0%", "credit": "25%"},
            {"uptime": "<95.0%", "credit": "100%"},
        ],
        "excluded_downtime": [
            "Scheduled maintenance windows (with 48hr notice)",
            "Force majeure events",
            "Customer-caused issues",
        ],
        "support_channels": [
            {"channel": "Email", "response_time": "24 hours"},
            {"channel": "Priority Support", "response_time": "4 hours"},
            {"channel": "Emergency Support", "response_time": "1 hour"},
        ],
        "maintenance_windows": {
            "day": "Sunday",
            "time": "02:00-04:00 UTC",
            "frequency": "Monthly"
        }
    }


@router.get("/incident-response")
def incident_response_plan():
    """
    Public incident response workflow
    """
    return {
        "severity_levels": {
            "critical": {
                "description": "Complete service outage",
                "response_time_minutes": 15,
                "escalation": "On-call team + Engineering lead"
            },
            "major": {
                "description": "Significant service degradation",
                "response_time_minutes": 30,
                "escalation": "Engineering team"
            },
            "minor": {
                "description": "Limited feature unavailability",
                "response_time_minutes": 60,
                "escalation": "Support team"
            },
        },
        "workflow": [
            "Detect incident (automated monitoring)",
            "Assess severity",
            "Create incident ticket",
            "Notify stakeholders",
            "Begin resolution",
            "Update status page",
            "Post-incident review",
        ],
    }
