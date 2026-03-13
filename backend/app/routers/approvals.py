from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from .deps import get_db, require_permission

router = APIRouter(
    prefix="/approvals",
    tags=["Approvals"],
    dependencies=[Depends(require_permission("security.manage"))],
)

_MODEL_MAP: dict[str, Any] = {
    "department": models.Department,
    "position": models.Position,
    "employee": models.Employee,
    "document": models.Document,
    "career_change": models.CareerChangeRequest,
    "job_posting": models.JobPosting,
    "candidate": models.Candidate,
    "interview": models.Interview,
    "offer": models.Offer,
    "resume_export": models.ResumeExport,
    "candidate_recommendation": models.CandidateRecommendation,
    "onboarding_task": models.OnboardingTask,
    "offboarding_task": models.OffboardingTask,
    "asset_return": models.AssetReturn,
    "exit_interview": models.ExitInterview,
    "final_settlement": models.FinalSettlement,
    "attendance": models.Attendance,
    "shift": models.Shift,
    "attendance_rule": models.AttendanceRule,
    "holiday": models.Holiday,
    "attendance_rule": models.AttendanceRule,
    "holiday": models.Holiday,
    "leave_type": models.LeaveType,
    "leave_request": models.LeaveRequest,
    "leave_balance": models.LeaveBalance,
    "payroll_run": models.PayrollRun,
    "payroll_item": models.PayrollItem,
    "salary_structure": models.SalaryStructure,
    "payslip": models.Payslip,
    "payroll_deduction": models.PayrollDeduction,
    "performance_review": models.PerformanceReview,
    "goal": models.Goal,
    "promotion_recommendation": models.PromotionRecommendation,
    "training_program": models.TrainingProgram,
    "training_feedback": models.TrainingFeedback,
    "training_enrollment": models.TrainingEnrollment,
    "learning_history": models.LearningHistory,
    "skill": models.Skill,
    "employee_skill": models.EmployeeSkill,
    "certification": models.Certification,
    "benefit": models.Benefit,
    "bonus_approval": models.BonusApproval,
    "salary_revision": models.SalaryRevision,
    "policy": models.Policy,
    "acknowledgment": models.Acknowledgment,
    "audit_log": models.AuditLog,
}


def _get_payload(approval: models.ApprovalRequest) -> dict[str, Any]:
    if not approval.payload:
        return {}
    try:
        return json.loads(approval.payload)
    except json.JSONDecodeError:
        return {}


@router.get("", response_model=list[schemas.ApprovalRequestOut])
def list_approvals(
    status: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(models.ApprovalRequest)
    if status:
        query = query.filter(models.ApprovalRequest.status == status)
    return query.order_by(models.ApprovalRequest.requested_at.desc()).all()


@router.get("/{approval_id}", response_model=schemas.ApprovalRequestOut)
def get_approval(approval_id: int, db: Session = Depends(get_db)):
    approval = db.query(models.ApprovalRequest).filter(models.ApprovalRequest.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")
    return approval


@router.post("/{approval_id}/approve", response_model=schemas.ApprovalRequestOut)
def approve_request(
    approval_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_permission("security.manage")),
):
    approval = db.query(models.ApprovalRequest).filter(models.ApprovalRequest.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail="Approval request is not pending")

    model = _MODEL_MAP.get(approval.resource_type)
    if not model:
        raise HTTPException(status_code=400, detail="Unsupported resource type")

    payload = _get_payload(approval)

    if approval.resource_type == "candidate_batch" and approval.action == "create":
        rows = payload.get("rows") if isinstance(payload, dict) else None
        if not isinstance(rows, list):
            raise HTTPException(status_code=400, detail="Missing candidate rows")
        for row in rows:
            if isinstance(row, dict):
                db.add(models.Candidate(**row))
        db.commit()
    elif approval.resource_type == "career_change" and approval.action in {"approve", "reject"}:
        request = db.query(models.CareerChangeRequest).filter(models.CareerChangeRequest.id == approval.resource_id).first()
        if not request:
            raise HTTPException(status_code=404, detail="Request not found")

        if approval.action == "approve":
            employee = db.query(models.Employee).filter(models.Employee.id == request.employee_id).first()
            if not employee:
                raise HTTPException(status_code=404, detail="Employee not found")
            if request.target_department_id is not None:
                employee.department_id = request.target_department_id
            if request.target_position_id is not None:
                employee.position_id = request.target_position_id
            request.status = "approved"
        else:
            request.status = "declined"

        request.reviewed_by = user.email
        request.reviewed_at = datetime.utcnow()
        db.commit()
    elif approval.action == "create":
        record = model(**payload)
        db.add(record)
        db.commit()
        db.refresh(record)
        approval.resource_id = getattr(record, "id", approval.resource_id)
    elif approval.action == "update":
        if approval.resource_id is None:
            raise HTTPException(status_code=400, detail="Missing resource_id for update")
        record = db.query(model).filter(model.id == approval.resource_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Target record not found")
        for key, value in payload.items():
            setattr(record, key, value)
        db.commit()
    elif approval.action == "delete":
        if approval.resource_id is None:
            raise HTTPException(status_code=400, detail="Missing resource_id for delete")
        record = db.query(model).filter(model.id == approval.resource_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Target record not found")
        db.delete(record)
        db.commit()
    else:
        raise HTTPException(status_code=400, detail="Unsupported action")

    approval.status = "approved"
    approval.reviewed_by = user.email
    approval.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(approval)
    return approval


@router.post("/{approval_id}/reject", response_model=schemas.ApprovalRequestOut)
def reject_request(
    approval_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(require_permission("security.manage")),
):
    approval = db.query(models.ApprovalRequest).filter(models.ApprovalRequest.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail="Approval request is not pending")

    approval.status = "rejected"
    approval.reviewed_by = user.email
    approval.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(approval)
    return approval
