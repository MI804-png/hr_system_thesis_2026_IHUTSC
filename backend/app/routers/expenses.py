from fastapi import APIRouter, Depends, status, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
import os
import shutil
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission, get_employee_for_user

router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"],
)


@router.get("", response_model=list[schemas.ExpenseOut])
def list_expenses(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List expenses - employees see their own, managers see their team's, admins see all"""
    if user.role == "admin":
        return crud.list_all(db, models.Expense)
    
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:  # Manager
        return crud.list_all(db, models.Expense)
    
    # Employee - see only their own
    employee = db.query(models.Employee).filter(models.Employee.user_id == user.id).first()
    if employee:
        return db.query(models.Expense).filter(models.Expense.employee_id == employee.id).all()
    return []


@router.post("", response_model=schemas.ExpenseOut)
def create_expense(
    payload: schemas.ExpenseBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a new expense claim"""
    # Get employee_id from current user if not provided
    if not hasattr(payload, 'employee_id') or not payload.employee_id:
        employee = get_employee_for_user(user, db)
        if employee:
            data = payload.model_dump()
            data['employee_id'] = employee.id
            return crud.create_item(db, models.Expense, data)
    return crud.create_item(db, models.Expense, payload.model_dump())


@router.post("/upload-receipt")
async def upload_receipt(
    expense_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Upload a receipt file for an expense"""
    # Create receipts directory if it doesn't exist
    receipts_dir = "storage/receipts"
    os.makedirs(receipts_dir, exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = os.path.splitext(file.filename)[1]
    filename = f"expense_{expense_id}_{timestamp}{file_extension}"
    file_path = os.path.join(receipts_dir, filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Update expense with file URL
    expense = db.query(models.Expense).filter(models.Expense.id == expense_id).first()
    if expense:
        expense.receipt_url = file_path
        db.commit()
        db.refresh(expense)
        return {"message": "Receipt uploaded successfully", "file_url": file_path}
    
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Expense not found"}
    )


@router.patch("/{expense_id}/approve", dependencies=[Depends(require_permission("expenses.approve"))])
def approve_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Approve an expense claim"""
    expense = db.query(models.Expense).filter(models.Expense.id == expense_id).first()
    if not expense:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": "Expense not found"}
        )
    
    expense.status = "approved"
    expense.approved_by = user.email
    expense.approved_at = datetime.utcnow()
    db.commit()
    db.refresh(expense)
    return {"message": "Expense approved", "expense": schemas.ExpenseOut.model_validate(expense).model_dump()}


@router.patch("/{expense_id}/reject", dependencies=[Depends(require_permission("expenses.approve"))])
def reject_expense(
    expense_id: int,
    notes: str = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Reject an expense claim"""
    expense = db.query(models.Expense).filter(models.Expense.id == expense_id).first()
    if not expense:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": "Expense not found"}
        )
    
    expense.status = "rejected"
    expense.approved_by = user.email
    expense.approved_at = datetime.utcnow()
    if notes:
        expense.notes = notes
    db.commit()
    db.refresh(expense)
    return {"message": "Expense rejected", "expense": schemas.ExpenseOut.model_validate(expense).model_dump()}


@router.patch("/{expense_id}/reimburse", dependencies=[Depends(require_permission("expenses.reimburse"))])
def reimburse_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Mark an expense as reimbursed"""
    expense = db.query(models.Expense).filter(models.Expense.id == expense_id).first()
    if not expense:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": "Expense not found"}
        )
    
    if expense.status != "approved":
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": "Only approved expenses can be reimbursed"}
        )
    
    expense.status = "reimbursed"
    expense.reimbursed_at = datetime.utcnow()
    db.commit()
    db.refresh(expense)
    return {"message": "Expense marked as reimbursed", "expense": schemas.ExpenseOut.model_validate(expense).model_dump()}


@router.get("/categories")
def get_expense_categories():
    """Get list of available expense categories"""
    return {
        "categories": [
            "Travel",
            "Meals",
            "Accommodation",
            "Transportation",
            "Office Supplies",
            "Equipment",
            "Training",
            "Entertainment",
            "Communication",
            "Other"
        ]
    }
