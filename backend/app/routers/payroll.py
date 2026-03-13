from __future__ import annotations

import ast
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from ..payroll_countries import calculate_payroll, get_minimum_wage
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/payroll",
    tags=["Payroll"],
    dependencies=[Depends(require_permission("payroll.view"))],
)


_ALLOWED_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, ast.FloorDiv)
_ALLOWED_UNARYOPS = (ast.UAdd, ast.USub)


def _safe_eval(formula: str, context: dict[str, float]) -> float:
    if not formula or not formula.strip():
        return 0.0

    try:
        tree = ast.parse(formula, mode="eval")
    except SyntaxError as exc:
        raise HTTPException(status_code=400, detail="Invalid formula") from exc

    for node in ast.walk(tree):
        if isinstance(node, ast.Call | ast.Attribute | ast.Subscript | ast.Lambda):
            raise HTTPException(status_code=400, detail="Invalid formula")
        if isinstance(node, ast.Name) and node.id not in context:
            raise HTTPException(status_code=400, detail=f"Unknown variable: {node.id}")
        if isinstance(node, ast.BinOp) and not isinstance(node.op, _ALLOWED_BINOPS):
            raise HTTPException(status_code=400, detail="Invalid operator")
        if isinstance(node, ast.UnaryOp) and not isinstance(node.op, _ALLOWED_UNARYOPS):
            raise HTTPException(status_code=400, detail="Invalid operator")
        if isinstance(node, ast.Constant) and not isinstance(node.value, (int, float)):
            raise HTTPException(status_code=400, detail="Invalid literal")

    try:
        value = eval(compile(tree, "<formula>", "eval"), {"__builtins__": {}}, context)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Formula evaluation failed") from exc

    if not isinstance(value, (int, float)):
        raise HTTPException(status_code=400, detail="Formula result must be numeric")

    return float(value)


def _get_salary_context(employee_id: int | None, db: Session) -> dict[str, float]:
    context = {
        "basic_salary": 0.0,
        "allowances": 0.0,
        "deductions": 0.0,
        "tax_rate": 0.0,
        "social_insurance": 0.0,
        "hourly_rate": 0.0,
    }

    if not employee_id:
        return context

    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if employee and employee.hourly_rate is not None:
        context["hourly_rate"] = float(employee.hourly_rate or 0.0)

    salary = (
        db.query(models.SalaryStructure)
        .filter(models.SalaryStructure.employee_id == employee_id)
        .order_by(models.SalaryStructure.effective_from.desc().nullslast(), models.SalaryStructure.id.desc())
        .first()
    )
    if salary:
        context.update(
            {
                "basic_salary": float(salary.basic_salary or 0.0),
                "allowances": float(salary.allowances or 0.0),
                "deductions": float(salary.deductions or 0.0),
                "tax_rate": float(salary.tax_rate or 0.0),
                "social_insurance": float(salary.social_insurance or 0.0),
            }
        )

    return context


@router.get("/runs", response_model=list[schemas.PayrollRunOut])
def list_runs(db: Session = Depends(get_db)):
    return crud.list_all(db, models.PayrollRun)


@router.post("/runs", response_model=schemas.PayrollRunOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_run(
    payload: schemas.PayrollRunBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="payroll_run",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.PayrollRun, payload.model_dump())


@router.get("/items", response_model=list[schemas.PayrollItemOut])
def list_items(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.PayrollItem)
    return db.query(models.PayrollItem).filter(models.PayrollItem.employee_id.in_(team_ids)).all()


@router.post("/items", response_model=schemas.PayrollItemOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_item(
    payload: schemas.PayrollItemBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="payroll_item",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.PayrollItem, payload.model_dump())


@router.get("/salary-structures", response_model=list[schemas.SalaryStructureOut])
def list_salary_structures(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.SalaryStructure)
    return db.query(models.SalaryStructure).filter(models.SalaryStructure.employee_id.in_(team_ids)).all()


@router.post("/salary-structures", response_model=schemas.SalaryStructureOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_salary_structure(
    payload: schemas.SalaryStructureBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="salary_structure",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.SalaryStructure, payload.model_dump())


@router.get("/payslips", response_model=list[schemas.PayslipOut])
def list_payslips(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.Payslip)
    return (
        db.query(models.Payslip)
        .join(models.PayrollItem, models.Payslip.payroll_item_id == models.PayrollItem.id)
        .filter(models.PayrollItem.employee_id.in_(team_ids))
        .all()
    )


@router.post("/payslips", response_model=schemas.PayslipOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_payslip(
    payload: schemas.PayslipBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="payslip",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Payslip, payload.model_dump())


@router.get("/deductions", response_model=list[schemas.PayrollDeductionOut])
def list_deductions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.PayrollDeduction)
    return (
        db.query(models.PayrollDeduction)
        .filter(
            (models.PayrollDeduction.employee_id.is_(None))
            | (models.PayrollDeduction.employee_id.in_(team_ids))
        )
        .all()
    )


@router.post("/deductions", response_model=schemas.PayrollDeductionOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_deduction(
    payload: schemas.PayrollDeductionBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    context = _get_salary_context(payload.employee_id, db)
    calculated = round(_safe_eval(payload.formula, context), 2)
    data = payload.model_dump()
    data["calculated_amount"] = calculated

    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="payroll_deduction",
        payload=data,
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )

    return crud.create_item(db, models.PayrollDeduction, data)


@router.put("/deductions/{deduction_id}", response_model=schemas.PayrollDeductionOut, dependencies=[Depends(require_permission("payroll.edit"))])
def update_deduction(
    deduction_id: int,
    payload: schemas.PayrollDeductionBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    deduction = crud.get_by_id(db, models.PayrollDeduction, deduction_id)
    if not deduction:
        raise HTTPException(status_code=404, detail="Deduction not found")

    context = _get_salary_context(payload.employee_id, db)
    calculated = round(_safe_eval(payload.formula, context), 2)
    data = payload.model_dump()
    data["calculated_amount"] = calculated

    approval = maybe_create_manager_approval(
        user,
        db,
        action="update",
        resource_type="payroll_deduction",
        resource_id=deduction_id,
        payload=data,
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )

    return crud.update_item(db, deduction, data)


@router.delete("/deductions/{deduction_id}", dependencies=[Depends(require_permission("payroll.edit"))])
def delete_deduction(
    deduction_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    deduction = crud.get_by_id(db, models.PayrollDeduction, deduction_id)
    if not deduction:
        raise HTTPException(status_code=404, detail="Deduction not found")

    approval = maybe_create_manager_approval(
        user,
        db,
        action="delete",
        resource_type="payroll_deduction",
        resource_id=deduction_id,
        employee_id=deduction.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )

    crud.delete_item(db, deduction)
    return {"status": "deleted"}


@router.post("/calculate")
def calculate_country_payroll(
    gross_salary: float = Query(..., description="Gross salary amount"),
    country: str = Query(..., description="Country name (e.g., Hungary, USA, UK, Germany)"),
    tax_rate: float = Query(0.20, description="Custom tax rate for generic calculation"),
    social_rate: float = Query(0.15, description="Custom social contribution rate for generic calculation"),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """
    Calculate payroll with country-specific tax and contribution rules.
    Supports: Hungary, USA, UK, Germany, and generic calculation for others.
    """
    try:
        result = calculate_payroll(country, gross_salary, tax_rate=tax_rate, social_rate=social_rate)
        return {
            "country": country,
            "calculation": result,
            "message": f"Payroll calculated for {country}",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Calculation error: {str(e)}")


@router.get("/minimum-wage/{country}")
def get_country_minimum_wage(
    country: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get minimum wage information for a specific country"""
    result = get_minimum_wage(country)
    if result["monthly"] == 0 and result["hourly"] == 0:
        return {
            "country": country,
            "message": "Minimum wage data not available for this country",
            "data": result,
        }
    return {
        "country": country,
        "minimum_wage": result,
    }


@router.get("/supported-countries")
def list_supported_countries():
    """List countries with specific payroll calculation support"""
    return {
        "supported_countries": [
            {
                "name": "Hungary",
                "code": "HU",
                "currency": "HUF",
                "features": ["Tax calculation", "Social contributions", "Minimum wage"],
            },
            {
                "name": "USA",
                "code": "US",
                "currency": "USD",
                "features": ["Federal tax", "Social Security", "Medicare", "Minimum wage"],
            },
            {
                "name": "United Kingdom",
                "code": "GB",
                "currency": "GBP",
                "features": ["Income tax", "National Insurance", "Minimum wage"],
            },
            {
                "name": "Germany",
                "code": "DE",
                "currency": "EUR",
                "features": ["Progressive tax", "Social insurance", "Minimum wage"],
            },
        ],
        "generic_calculation": "Available for all other countries with configurable tax and social contribution rates",
    }


# ============================================================================
# ADVANCED PAYROLL FEATURES
# ============================================================================

@router.post("/batches", response_model=schemas.PayrollBatchOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_payroll_batch(
    payload: schemas.PayrollBatchBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a new payroll batch for bulk processing"""
    batch = models.PayrollBatch(
        batch_name=payload.batch_name,
        period_start=payload.period_start,
        period_end=payload.period_end,
        status="draft"
    )
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


@router.get("/batches", response_model=list[schemas.PayrollBatchOut])
def list_payroll_batches(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List all payroll batches"""
    return db.query(models.PayrollBatch).order_by(models.PayrollBatch.created_at.desc()).limit(50).all()


@router.patch("/batches/{batch_id}/preview", dependencies=[Depends(require_permission("payroll.edit"))])
def preview_payroll_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Preview payroll batch before approval"""
    batch = db.query(models.PayrollBatch).filter(models.PayrollBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    batch.status = "preview"
    db.commit()
    return {"message": "Batch moved to preview status", "batch_id": batch_id}


@router.patch("/batches/{batch_id}/approve", dependencies=[Depends(require_permission("payroll.approve"))])
def approve_payroll_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Approve payroll batch"""
    batch = db.query(models.PayrollBatch).filter(models.PayrollBatch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    batch.status = "approved"
    batch.approved_by = user.email
    batch.approved_at = datetime.utcnow()
    db.commit()
    return {"message": "Payroll batch approved", "batch_id": batch_id}


@router.patch("/batches/{batch_id}/lock", dependencies=[Depends(require_permission("payroll.approve"))])
def lock_payroll_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Lock payroll batch (no further changes allowed)"""
    batch = db.query(models.PayrollBatch).filter(models.PayrollBatch.id == batch_id).first()
    if not batch or batch.status != "approved":
        raise HTTPException(status_code=400, detail="Batch must be approved before locking")
    
    batch.status = "locked"
    batch.locked_at = datetime.utcnow()
    db.commit()
    return {"message": "Payroll batch locked", "batch_id": batch_id}


@router.post("/adjustments", response_model=schemas.PayrollAdjustmentOut, dependencies=[Depends(require_permission("payroll.edit"))])
def create_payroll_adjustment(
    payload: schemas.PayrollAdjustmentCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a payroll adjustment (retroactive, correction, etc.)"""
    adjustment = models.PayrollAdjustment(
        employee_id=payload.employee_id,
        adjustment_type=payload.adjustment_type,
        amount=payload.amount,
        reason=payload.reason,
        effective_date=payload.effective_date
    )
    db.add(adjustment)
    db.commit()
    db.refresh(adjustment)
    return adjustment


@router.get("/adjustments/{employee_id}", response_model=list[schemas.PayrollAdjustmentOut])
def get_employee_adjustments(
    employee_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get all payroll adjustments for an employee"""
    return db.query(models.PayrollAdjustment).filter(
        models.PayrollAdjustment.employee_id == employee_id
    ).order_by(models.PayrollAdjustment.created_at.desc()).all()
