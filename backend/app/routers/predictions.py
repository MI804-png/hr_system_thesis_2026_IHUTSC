from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import json
from .. import models, schemas
from .deps import get_db, get_current_user, require_permission

router = APIRouter(
    prefix="/predictions",
    tags=["AI & ML Predictions"],
)


@router.get("/attrition", response_model=List[schemas.PredictionOut], dependencies=[Depends(require_permission("analytics.view"))])
def get_attrition_predictions(
    threshold: float = 0.5,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get employee attrition risk predictions"""
    # Get recent predictions
    predictions = db.query(models.PredictionModel).filter(
        models.PredictionModel.model_type == "attrition",
        models.PredictionModel.prediction_score >= threshold
    ).order_by(models.PredictionModel.prediction_score.desc()).limit(20).all()
    
    return predictions


@router.get("/salary-anomalies", dependencies=[Depends(require_permission("payroll.view"))])
def detect_salary_anomalies(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Detect salary anomalies and outliers"""
    # Simple anomaly detection based on statistical outliers
    from sqlalchemy import func
    
    avg_salary = db.query(func.avg(models.PayrollItem.basic_salary)).filter(
        models.PayrollItem.basic_salary > 0
    ).scalar() or 0
    
    std_dev = db.query(func.stddev(models.PayrollItem.basic_salary)).filter(
        models.PayrollItem.basic_salary > 0
    ).scalar() or 0
    
    if std_dev == 0:
        return {"message": "Not enough data for anomaly detection", "anomalies": []}
    
    # Find salaries > 2 standard deviations from mean
    threshold_high = avg_salary + (2 * std_dev)
    threshold_low = avg_salary - (2 * std_dev)
    
    anomalies = db.query(models.PayrollItem).filter(
        (models.PayrollItem.basic_salary > threshold_high) |
        (models.PayrollItem.basic_salary < threshold_low)
    ).all()
    
    results = []
    for item in anomalies:
        employee = db.query(models.Employee).filter(models.Employee.id == item.employee_id).first()
        if employee:
            results.append({
                "employee_id": employee.id,
                "name": f"{employee.first_name} {employee.last_name}",
                "salary": item.basic_salary,
                "deviation": abs(item.basic_salary - avg_salary) / std_dev if std_dev else 0,
                "type": "high" if item.basic_salary > avg_salary else "low"
            })
    
    return {
        "avg_salary": round(avg_salary, 2),
        "std_dev": round(std_dev, 2),
        "anomaly_count": len(results),
        "anomalies": results
    }


@router.get("/overtime-abuse", dependencies=[Depends(require_permission("analytics.view"))])
def detect_overtime_abuse(
    days: int = 30,
    threshold_hours: float = 40.0,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Detect potential overtime abuse patterns"""
    from sqlalchemy import func
    from datetime import date, timedelta
    
    cutoff_date = date.today() - timedelta(days=days)
    
    # Find employees with excessive overtime
    results = db.query(
        models.Attendance.employee_id,
        func.sum(models.Attendance.overtime_hours).label("total_overtime")
    ).filter(
        models.Attendance.date >= cutoff_date,
        models.Attendance.overtime_hours > 0
    ).group_by(models.Attendance.employee_id).having(
        func.sum(models.Attendance.overtime_hours) > threshold_hours
    ).all()
    
    flagged = []
    for result in results:
        employee = db.query(models.Employee).filter(models.Employee.id == result.employee_id).first()
        if employee:
            flagged.append({
                "employee_id": employee.id,
                "name": f"{employee.first_name} {employee.last_name}",
                "total_overtime_hours": round(result.total_overtime, 2),
                "period_days": days,
                "avg_daily_overtime": round(result.total_overtime / days, 2)
            })
    
    return {
        "period_days": days,
        "threshold_hours": threshold_hours,
        "flagged_employees": len(flagged),
        "employees": flagged
    }


@router.post("/generate-attrition", dependencies=[Depends(require_permission("analytics.edit"))])
def generate_attrition_predictions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Generate fresh attrition predictions for all employees"""
    employees = db.query(models.Employee).filter(models.Employee.status == "active").all()
    
    predictions_created = 0
    
    for employee in employees:
        # Simple scoring based on available factors
        score = 0.0
        factors = []
        
        # Factor 1: Performance reviews (if low → higher risk)
        # Factor 2: Tenure (new or very long → higher risk)
        # Factor 3: Salary vs market
        # Factor 4: Recent recognitions (fewer → higher risk)
        
        # Simple placeholder logic
        import random
        score = random.uniform(0.1, 0.9)  # TODO: Replace with actual ML model
        
        if score > 0.5:
            factors.append("Low engagement")
        if score > 0.6:
            factors.append("Long tenure without promotion")
        if score > 0.7:
            factors.append("Below market salary")
        
        prediction = models.PredictionModel(
            model_type="attrition",
            employee_id=employee.id,
            prediction_score=score,
            confidence=0.75,
            factors=json.dumps(factors),
            recommendation="Schedule retention interview" if score > 0.7 else "Monitor"
        )
        
        db.add(prediction)
        predictions_created += 1
    
    db.commit()
    
    return {
        "message": "Attrition predictions generated",
        "employees_analyzed": len(employees),
        "predictions_created": predictions_created
    }


@router.get("/compliance-alerts", dependencies=[Depends(require_permission("compliance.view"))])
def get_compliance_alerts(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Smart compliance alerts based on patterns"""
    alerts = []
    
    # Check for missing documents
    employees_without_contracts = db.query(models.Employee).filter(
        models.Employee.contract_start_date.is_(None)
    ).count()
    
    if employees_without_contracts > 0:
        alerts.append({
            "type": "warning",
            "category": "contracts",
            "message": f"{employees_without_contracts} employees missing contract information",
            "action": "Review employee contracts"
        })
    
    # Check for pending approvals
    # TODO: Add more sophisticated compliance checks
    
    return {
        "alert_count": len(alerts),
        "alerts": alerts
    }
