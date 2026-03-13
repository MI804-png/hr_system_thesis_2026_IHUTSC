from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from .. import models
from .deps import get_current_user, get_db, get_employee_for_user, require_permission

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
    dependencies=[Depends(require_permission("analytics.view"))],
)


def _get_team_employees(user: models.User, db: Session) -> list[models.Employee]:
    if user.role == "admin":
        return db.query(models.Employee).all()

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if user.role == "manager":
        return (
            db.query(models.Employee)
            .filter(or_(models.Employee.manager_id == current_employee.id, models.Employee.id == current_employee.id))
            .all()
        )

    return [current_employee]


def _avg(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def _count_by_pairs(pairs: list[tuple[Any, int]]) -> dict[str, int]:
    result: dict[str, int] = {}
    for key, value in pairs:
        label = "Unknown" if key is None else str(key)
        result[label] = int(value)
    return result


def _build_overview(user: models.User, db: Session) -> dict[str, Any]:
    employees = _get_team_employees(user, db)
    employee_ids = [e.id for e in employees]

    departments = {e.department_id for e in employees if e.department_id is not None}

    performance_reviews = (
        db.query(models.PerformanceReview)
        .filter(models.PerformanceReview.employee_id.in_(employee_ids) if employee_ids else False)
        .all()
    )
    ratings = [r.rating for r in performance_reviews if r.rating is not None]
    overall_scores = [r.overall_score for r in performance_reviews if r.overall_score not in (None, 0)]
    if not overall_scores and ratings:
        overall_scores = [float(r) for r in ratings]
    goal_progress = [r.goal_progress for r in performance_reviews if r.goal_progress is not None]

    goals = (
        db.query(models.Goal)
        .filter(models.Goal.employee_id.in_(employee_ids) if employee_ids else False)
        .all()
    )
    goal_scores = [g.progress for g in goals if g.progress is not None]

    attendance_rows = (
        db.query(models.Attendance.status, func.count(models.Attendance.id))
        .filter(models.Attendance.employee_id.in_(employee_ids) if employee_ids else False)
        .group_by(models.Attendance.status)
        .all()
    )
    attendance_by_status = _count_by_pairs(attendance_rows)
    attendance_total = sum(attendance_by_status.values())
    absent_count = attendance_by_status.get("absent", 0)
    absence_rate = round(absent_count / attendance_total, 3) if attendance_total else 0.0

    leave_rows = (
        db.query(models.LeaveRequest)
        .filter(models.LeaveRequest.employee_id.in_(employee_ids) if employee_ids else False)
        .all()
    )
    leave_by_status = _count_by_pairs(
        db.query(models.LeaveRequest.status, func.count(models.LeaveRequest.id))
        .filter(models.LeaveRequest.employee_id.in_(employee_ids) if employee_ids else False)
        .group_by(models.LeaveRequest.status)
        .all()
    )
    leave_days = []
    for leave in leave_rows:
        if leave.start_date and leave.end_date:
            days = (leave.end_date - leave.start_date).days + 1
            if days > 0:
                leave_days.append(days)

    payroll_totals = (
        db.query(
            func.coalesce(func.sum(models.PayrollItem.basic_salary), 0.0),
            func.coalesce(func.sum(models.PayrollItem.allowances), 0.0),
            func.coalesce(func.sum(models.PayrollItem.deductions), 0.0),
            func.coalesce(func.sum(models.PayrollItem.net_pay), 0.0),
        )
        .filter(models.PayrollItem.employee_id.in_(employee_ids) if employee_ids else False)
        .one()
    )

    hiring_open = db.query(models.JobPosting).filter(models.JobPosting.status == "open").count()
    candidates_total = db.query(models.Candidate).count()
    candidates_by_stage = _count_by_pairs(
        db.query(models.Candidate.stage, func.count(models.Candidate.id)).group_by(models.Candidate.stage).all()
    )
    offers_by_status = _count_by_pairs(
        db.query(models.Offer.status, func.count(models.Offer.id)).group_by(models.Offer.status).all()
    )

    return {
        "scope": "admin" if user.role == "admin" else "manager" if user.role == "manager" else "employee",
        "team": {
            "employees": len(employees),
            "departments": len(departments),
        },
        "hiring": {
            "open_jobs": hiring_open,
            "candidates_total": candidates_total,
            "candidates_by_stage": candidates_by_stage,
            "offers_by_status": offers_by_status,
        },
        "performance": {
            "avg_rating": round(_avg([float(v) for v in ratings]), 2),
            "avg_overall_score": round(_avg([float(v) for v in overall_scores]), 2),
            "avg_goal_progress": round(_avg([float(v) for v in goal_progress]), 1),
            "avg_goal_score": round(_avg([float(v) for v in goal_scores]), 1),
        },
        "attendance": {
            "records_total": attendance_total,
            "by_status": attendance_by_status,
            "absence_rate": absence_rate,
        },
        "leave": {
            "requests_total": len(leave_rows),
            "by_status": leave_by_status,
            "avg_days": round(_avg([float(v) for v in leave_days]), 1) if leave_days else 0.0,
        },
        "payroll": {
            "basic_total": round(float(payroll_totals[0]), 2),
            "allowances_total": round(float(payroll_totals[1]), 2),
            "deductions_total": round(float(payroll_totals[2]), 2),
            "net_pay_total": round(float(payroll_totals[3]), 2),
        },
    }


def _build_predictions(user: models.User, db: Session) -> dict[str, Any]:
    employees = _get_team_employees(user, db)
    employee_ids = [e.id for e in employees]

    reviews = (
        db.query(models.PerformanceReview)
        .filter(models.PerformanceReview.employee_id.in_(employee_ids) if employee_ids else False)
        .order_by(models.PerformanceReview.id.desc())
        .limit(50)
        .all()
    )
    recent_scores = [r.overall_score for r in reviews if r.overall_score is not None][:10]
    baseline = round(_avg([float(v) for v in recent_scores]), 2)
    forecast = round(baseline * 0.98 + 0.1, 2) if recent_scores else 0.0

    candidates_ready = db.query(models.Candidate).filter(models.Candidate.stage.in_(["offer", "hired"]) ).count()
    open_jobs = db.query(models.JobPosting).filter(models.JobPosting.status == "open").count()
    recommended_hires = max(open_jobs - candidates_ready, 0)

    attendance_rows = (
        db.query(models.Attendance.status, func.count(models.Attendance.id))
        .filter(models.Attendance.employee_id.in_(employee_ids) if employee_ids else False)
        .group_by(models.Attendance.status)
        .all()
    )
    attendance_by_status = _count_by_pairs(attendance_rows)
    total_att = sum(attendance_by_status.values())
    absent_rate = (attendance_by_status.get("absent", 0) / total_att) if total_att else 0.0
    absence_level = "high" if absent_rate >= 0.15 else "moderate" if absent_rate >= 0.08 else "low"

    attrition = []
    for employee in employees:
        signals = []
        risk_score = 0

        employee_reviews = (
            db.query(models.PerformanceReview)
            .filter(models.PerformanceReview.employee_id == employee.id)
            .order_by(models.PerformanceReview.id.desc())
            .limit(3)
            .all()
        )
        recent_overall = [r.overall_score for r in employee_reviews if r.overall_score is not None]
        recent_goal = [r.goal_progress for r in employee_reviews if r.goal_progress is not None]

        if recent_overall and _avg([float(v) for v in recent_overall]) < 4:
            risk_score += 35
            signals.append("low performance")
        if recent_goal and _avg([float(v) for v in recent_goal]) < 50:
            risk_score += 20
            signals.append("low goal progress")

        employee_attendance = (
            db.query(models.Attendance.status, func.count(models.Attendance.id))
            .filter(models.Attendance.employee_id == employee.id)
            .group_by(models.Attendance.status)
            .all()
        )
        status_map = _count_by_pairs(employee_attendance)
        total = sum(status_map.values())
        emp_absent_rate = (status_map.get("absent", 0) / total) if total else 0.0
        if emp_absent_rate >= 0.2:
            risk_score += 25
            signals.append("high absence")

        pending_leave = (
            db.query(models.LeaveRequest)
            .filter(models.LeaveRequest.employee_id == employee.id, models.LeaveRequest.status == "pending")
            .count()
        )
        if pending_leave >= 3:
            risk_score += 10
            signals.append("many pending leaves")

        if risk_score >= 60:
            level = "high"
        elif risk_score >= 35:
            level = "medium"
        else:
            level = "low"

        attrition.append(
            {
                "employee_id": employee.id,
                "name": f"{employee.first_name} {employee.last_name}",
                "risk_score": risk_score,
                "risk_level": level,
                "signals": signals,
            }
        )

    attrition.sort(key=lambda item: item["risk_score"], reverse=True)
    top_attrition = [item for item in attrition if item["risk_score"] > 0][:10]

    return {
        "scope": "admin" if user.role == "admin" else "manager" if user.role == "manager" else "employee",
        "performance_forecast": {
            "baseline": baseline,
            "next_overall_score": forecast,
        },
        "hiring_demand": {
            "open_jobs": open_jobs,
            "pipeline_ready": candidates_ready,
            "recommended_hires": recommended_hires,
        },
        "absence_risk": {
            "absence_rate": round(absent_rate, 3),
            "risk_level": absence_level,
        },
        "attrition_risks": top_attrition,
    }


@router.get("/overview")
def analytics_overview(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return _build_overview(user, db)


@router.get("/predictions")
def analytics_predictions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return _build_predictions(user, db)


@router.get("/turnover")
def employee_turnover_rate(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Calculate employee turnover rate"""
    employees = _get_team_employees(user, db)
    total_employees = len(employees)
    
    # Count inactive/terminated employees
    inactive_employees = len([e for e in employees if e.status == "inactive" or e.status == "terminated"])
    
    turnover_rate = round((inactive_employees / total_employees * 100), 2) if total_employees > 0 else 0.0
    
    return {
        "total_employees": total_employees,
        "inactive_employees": inactive_employees,
        "turnover_rate_percent": turnover_rate,
        "status_breakdown": {
            "active": len([e for e in employees if e.status == "active"]),
            "inactive": len([e for e in employees if e.status == "inactive"]),
            "terminated": len([e for e in employees if e.status == "terminated"]),
            "on_leave": len([e for e in employees if e.status == "on_leave"]),
        }
    }


@router.get("/headcount-growth")
def headcount_growth_analysis(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Analyze headcount growth over time"""
    employees = _get_team_employees(user, db)
    
    # Group by department
    dept_counts: dict[str, int] = {}
    for emp in employees:
        if emp.department_id:
            dept_name = db.query(models.Department).filter(models.Department.id == emp.department_id).first()
            dept_label = dept_name.name if dept_name else "Unknown"
        else:
            dept_label = "No Department"
        
        dept_counts[dept_label] = dept_counts.get(dept_label, 0) + 1
    
    # Calculate growth indicators
    total_headcount = len(employees)
    active_headcount = len([e for e in employees if e.status == "active"])
    
    # Open positions
    open_positions = db.query(models.JobPosting).filter(models.JobPosting.status == "open").count()
    
    projected_growth = open_positions
    projected_headcount = total_headcount + projected_growth
    growth_rate = round((projected_growth / total_headcount * 100), 2) if total_headcount > 0 else 0.0
    
    return {
        "current_headcount": total_headcount,
        "active_headcount": active_headcount,
        "open_positions": open_positions,
        "projected_headcount": projected_headcount,
        "projected_growth_rate_percent": growth_rate,
        "by_department": dept_counts,
    }


@router.get("/salary-costs")
def salary_cost_breakdown(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Detailed salary cost analysis"""
    employees = _get_team_employees(user, db)
    employee_ids = [e.id for e in employees]
    
    # Get salary structures
    salary_structures = (
        db.query(models.SalaryStructure)
        .filter(models.SalaryStructure.employee_id.in_(employee_ids) if employee_ids else False)
        .all()
    )
    
    total_basic = sum(s.basic_salary for s in salary_structures if s.basic_salary)
    total_allowances = sum(s.allowances for s in salary_structures if s.allowances)
    total_deductions = sum(s.deductions for s in salary_structures if s.deductions)
    total_salary_cost = total_basic + total_allowances - total_deductions
    
    # Calculate per department
    dept_costs: dict[str, dict] = {}
    for emp in employees:
        salary_struct = next((s for s in salary_structures if s.employee_id == emp.id), None)
        if not salary_struct:
            continue
        
        if emp.department_id:
            dept_name = db.query(models.Department).filter(models.Department.id == emp.department_id).first()
            dept_label = dept_name.name if dept_name else "Unknown"
        else:
            dept_label = "No Department"
        
        if dept_label not in dept_costs:
            dept_costs[dept_label] = {"employees": 0, "total_cost": 0.0}
        
        dept_costs[dept_label]["employees"] += 1
        dept_costs[dept_label]["total_cost"] += (salary_struct.basic_salary or 0) + (salary_struct.allowances or 0) - (salary_struct.deductions or 0)
    
    # Calculate average
    avg_salary = round(total_salary_cost / len(salary_structures), 2) if salary_structures else 0.0
    
    return {
        "total_employees": len(employees),
        "employees_with_salary": len(salary_structures),
        "total_basic_salary": round(total_basic, 2),
        "total_allowances": round(total_allowances, 2),
        "total_deductions": round(total_deductions, 2),
        "total_salary_cost": round(total_salary_cost, 2),
        "average_salary": avg_salary,
        "by_department": {k: {"employees": v["employees"], "total_cost": round(v["total_cost"], 2)} for k, v in dept_costs.items()},
    }


@router.get("/expense-analytics")
def expense_analytics(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Analyze expense claims and reimbursements"""
    employees = _get_team_employees(user, db)
    employee_ids = [e.id for e in employees]
    
    expenses = (
        db.query(models.Expense)
        .filter(models.Expense.employee_id.in_(employee_ids) if employee_ids else False)
        .all()
    )
    
    total_expenses = sum(e.amount for e in expenses)
    approved_expenses = [e for e in expenses if e.status == "approved" or e.status == "reimbursed"]
    total_approved = sum(e.amount for e in approved_expenses)
    
    # By category
    category_totals: dict[str, float] = {}
    for exp in expenses:
        category_totals[exp.category] = category_totals.get(exp.category, 0.0) + exp.amount
    
    # By status
    status_counts = {
        "pending": len([e for e in expenses if e.status == "pending"]),
        "approved": len([e for e in expenses if e.status == "approved"]),
        "rejected": len([e for e in expenses if e.status == "rejected"]),
        "reimbursed": len([e for e in expenses if e.status == "reimbursed"]),
    }
    
    return {
        "total_expenses": len(expenses),
        "total_amount": round(total_expenses, 2),
        "total_approved_amount": round(total_approved, 2),
        "by_status": status_counts,
        "by_category": {k: round(v, 2) for k, v in category_totals.items()},
        "average_expense": round(total_expenses / len(expenses), 2) if expenses else 0.0,
    }


@router.get("/overtime-analysis")
def overtime_analysis(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Analyze overtime hours and costs"""
    employees = _get_team_employees(user, db)
    employee_ids = [e.id for e in employees]
    
    attendance_records = (
        db.query(models.Attendance)
        .filter(models.Attendance.employee_id.in_(employee_ids) if employee_ids else False)
        .filter(models.Attendance.overtime_hours > 0)
        .all()
    )
    
    total_overtime_hours = sum(a.overtime_hours for a in attendance_records)
    
    # Calculate overtime by employee
    employee_overtime: dict[int, dict] = {}
    for record in attendance_records:
        if record.employee_id not in employee_overtime:
            emp = next((e for e in employees if e.id == record.employee_id), None)
            employee_overtime[record.employee_id] = {
                "name": f"{emp.first_name} {emp.last_name}" if emp else "Unknown",
                "hours": 0.0,
                "days": 0,
            }
        employee_overtime[record.employee_id]["hours"] += record.overtime_hours
        employee_overtime[record.employee_id]["days"] += 1
    
    # Sort by hours
    top_overtime = sorted(employee_overtime.items(), key=lambda x: x[1]["hours"], reverse=True)[:10]
    
    return {
        "total_overtime_hours": round(total_overtime_hours, 2),
        "records_with_overtime": len(attendance_records),
        "average_overtime_per_record": round(total_overtime_hours / len(attendance_records), 2) if attendance_records else 0.0,
        "top_overtime_employees": [{"employee_id": k, **v} for k, v in top_overtime],
    }
