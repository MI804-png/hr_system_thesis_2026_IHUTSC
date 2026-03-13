from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import (
    get_db,
    get_current_user,
    get_employee_for_user,
    maybe_create_manager_approval,
    require_permission,
)

router = APIRouter(
    prefix="/employees",
    tags=["Employees"],
    dependencies=[Depends(require_permission("employees.view"))],
)


@router.get("", response_model=list[schemas.EmployeeOut])
def list_employees(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if user.role == "admin":
        return crud.list_all(db, models.Employee, skip, limit)

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if user.role == "manager":
        return db.query(models.Employee).filter(models.Employee.manager_id == current_employee.id).all()

    return [current_employee]


@router.post("", response_model=schemas.EmployeeOut, dependencies=[Depends(require_permission("employees.edit"))])
def create_employee(
    payload: schemas.EmployeeBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if user.role == "admin":
        return crud.create_item(db, models.Employee, payload.model_dump())

    if user.role == "manager":
        manager_employee = get_employee_for_user(user, db)
        if not manager_employee:
            raise HTTPException(status_code=403, detail="Employee record not linked")
        data = payload.model_dump()
        data["manager_id"] = manager_employee.id
        approval = maybe_create_manager_approval(
            user,
            db,
            action="create",
            resource_type="employee",
            payload=data,
            employee_id=manager_employee.id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )
        return crud.create_item(db, models.Employee, data)

    raise HTTPException(status_code=403, detail="Not allowed")


@router.get("/org-chart")
def org_chart(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """
    Get organizational chart data with employee hierarchy
    """
    if user.role == "admin":
        employees = db.query(models.Employee).all()
    else:
        current_employee = get_employee_for_user(user, db)
        if not current_employee:
            raise HTTPException(status_code=403, detail="Employee record not linked")
        if user.role == "manager":
            employees = db.query(models.Employee).filter(models.Employee.manager_id == current_employee.id).all()
            employees.append(current_employee)  # Include manager in the chart
        else:
            employees = [current_employee]
    
    # Get departments and positions for better display
    departments = {d.id: d.name for d in db.query(models.Department).all()}
    positions = {p.id: p.title for p in db.query(models.Position).all()}
    
    # Build employee nodes
    nodes = []
    for e in employees:
        nodes.append({
            "id": e.id,
            "name": f"{e.first_name} {e.last_name}",
            "email": e.email,
            "manager_id": e.manager_id,
            "department": departments.get(e.department_id, "No Department"),
            "department_id": e.department_id,
            "position": positions.get(e.position_id, "No Position"),
            "position_id": e.position_id,
            "status": e.status,
        })
    
    # Build hierarchy tree
    def build_tree(parent_id=None):
        children = [n for n in nodes if n["manager_id"] == parent_id]
        tree = []
        for child in children:
            child_data = child.copy()
            child_data["children"] = build_tree(child["id"])
            tree.append(child_data)
        return tree
    
    # Find root nodes (employees with no manager or manager not in the list)
    employee_ids = {e.id for e in employees}
    root_nodes = [n for n in nodes if n["manager_id"] is None or n["manager_id"] not in employee_ids]
    
    hierarchy = []
    for root in root_nodes:
        root_data = root.copy()
        root_data["children"] = build_tree(root["id"])
        hierarchy.append(root_data)
    
    return {
        "nodes": nodes,
        "hierarchy": hierarchy,
        "total_employees": len(employees),
        "total_departments": len(set(n["department_id"] for n in nodes if n["department_id"])),
    }


@router.get("/{employee_id}", response_model=schemas.EmployeeOut)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    employee = crud.get_by_id(db, models.Employee, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    if user.role == "admin":
        return employee

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if user.role == "manager" and employee.manager_id == current_employee.id:
        return employee

    if user.role == "employee" and employee.id == current_employee.id:
        return employee

    raise HTTPException(status_code=403, detail="Not allowed")


@router.put("/{employee_id}", response_model=schemas.EmployeeOut, dependencies=[Depends(require_permission("employees.edit"))])
def update_employee(
    employee_id: int,
    payload: schemas.EmployeeBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    employee = crud.get_by_id(db, models.Employee, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    if user.role == "admin":
        return crud.update_item(db, employee, payload.model_dump())

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if user.role == "manager" and employee.manager_id == current_employee.id:
        data = payload.model_dump()
        data["manager_id"] = employee.manager_id
        approval = maybe_create_manager_approval(
            user,
            db,
            action="update",
            resource_type="employee",
            payload=data,
            resource_id=employee_id,
            employee_id=employee_id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )
        return crud.update_item(db, employee, data)

    if user.role == "employee" and employee.id == current_employee.id:
        data = payload.model_dump()
        data["manager_id"] = employee.manager_id
        return crud.update_item(db, employee, data)

    raise HTTPException(status_code=403, detail="Not allowed")


@router.delete("/{employee_id}", dependencies=[Depends(require_permission("employees.delete"))])
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    employee = crud.get_by_id(db, models.Employee, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    if user.role == "admin":
        crud.delete_item(db, employee)
        return {"status": "deleted"}

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if user.role == "manager" and employee.manager_id == current_employee.id:
        approval = maybe_create_manager_approval(
            user,
            db,
            action="delete",
            resource_type="employee",
            resource_id=employee_id,
            employee_id=employee_id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )
        crud.delete_item(db, employee)
        return {"status": "deleted"}

    raise HTTPException(status_code=403, detail="Not allowed")


@router.get("/departments", response_model=list[schemas.DepartmentOut])
def list_departments(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Department)


@router.post("/departments", response_model=schemas.DepartmentOut, dependencies=[Depends(require_permission("employees.edit"))])
def create_department(
    payload: schemas.DepartmentBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="department",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Department, payload.model_dump())


@router.get("/positions", response_model=list[schemas.PositionOut])
def list_positions(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Position)


@router.post("/positions", response_model=schemas.PositionOut, dependencies=[Depends(require_permission("employees.edit"))])
def create_position(
    payload: schemas.PositionBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="position",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Position, payload.model_dump())


@router.get("/career-changes", response_model=list[schemas.CareerChangeRequestOut])
def list_career_changes(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if user.role == "admin":
        return crud.list_all(db, models.CareerChangeRequest)

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if user.role == "manager":
        team_ids = [
            e.id
            for e in db.query(models.Employee)
            .filter(models.Employee.manager_id == current_employee.id)
            .all()
        ]
        team_ids.append(current_employee.id)
        return (
            db.query(models.CareerChangeRequest)
            .filter(models.CareerChangeRequest.employee_id.in_(team_ids))
            .all()
        )

    return (
        db.query(models.CareerChangeRequest)
        .filter(models.CareerChangeRequest.employee_id == current_employee.id)
        .all()
    )


@router.post("/career-changes", response_model=schemas.CareerChangeRequestOut, dependencies=[Depends(require_permission("employees.edit"))])
def create_career_change(
    payload: schemas.CareerChangeRequestBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if not payload.target_department_id and not payload.target_position_id:
        raise HTTPException(status_code=400, detail="Select a target department or position.")

    if user.role == "employee":
        current_employee = get_employee_for_user(user, db)
        if not current_employee:
            raise HTTPException(status_code=403, detail="Employee record not linked")
        data = payload.model_dump()
        data["employee_id"] = current_employee.id
        data["status"] = "pending"
        return crud.create_item(db, models.CareerChangeRequest, data)

    if user.role == "manager":
        current_employee = get_employee_for_user(user, db)
        if not current_employee:
            raise HTTPException(status_code=403, detail="Employee record not linked")
        if payload.employee_id is None:
            raise HTTPException(status_code=400, detail="Employee ID is required.")
        target_employee = crud.get_by_id(db, models.Employee, payload.employee_id)
        if not target_employee or target_employee.manager_id != current_employee.id:
            raise HTTPException(status_code=403, detail="Not allowed")
        data = payload.model_dump()
        data["status"] = "pending"
        approval = maybe_create_manager_approval(
            user,
            db,
            action="create",
            resource_type="career_change",
            payload=data,
            employee_id=payload.employee_id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )
        return crud.create_item(db, models.CareerChangeRequest, data)

    if payload.employee_id is None:
        raise HTTPException(status_code=400, detail="Employee ID is required.")
    data = payload.model_dump()
    data["status"] = "pending"
    return crud.create_item(db, models.CareerChangeRequest, data)


@router.post("/career-changes/{request_id}/approve", response_model=schemas.CareerChangeRequestOut, dependencies=[Depends(require_permission("employees.edit"))])
def approve_career_change(
    request_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if user.role not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail="Not allowed")

    if user.role == "manager":
        approval = maybe_create_manager_approval(
            user,
            db,
            action="approve",
            resource_type="career_change",
            resource_id=request_id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )

    request = crud.get_by_id(db, models.CareerChangeRequest, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    if user.role == "manager":
        current_employee = get_employee_for_user(user, db)
        if not current_employee:
            raise HTTPException(status_code=403, detail="Employee record not linked")
        employee = crud.get_by_id(db, models.Employee, request.employee_id)
        if not employee or employee.manager_id != current_employee.id:
            raise HTTPException(status_code=403, detail="Not allowed")
    else:
        employee = crud.get_by_id(db, models.Employee, request.employee_id)

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    if request.target_department_id is not None:
        employee.department_id = request.target_department_id
    if request.target_position_id is not None:
        employee.position_id = request.target_position_id

    request.status = "approved"
    request.reviewed_by = user.email
    request.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(request)
    return request


@router.post("/career-changes/{request_id}/reject", response_model=schemas.CareerChangeRequestOut, dependencies=[Depends(require_permission("employees.edit"))])
def reject_career_change(
    request_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if user.role not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail="Not allowed")

    if user.role == "manager":
        approval = maybe_create_manager_approval(
            user,
            db,
            action="reject",
            resource_type="career_change",
            resource_id=request_id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )

    request = crud.get_by_id(db, models.CareerChangeRequest, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    if user.role == "manager":
        current_employee = get_employee_for_user(user, db)
        if not current_employee:
            raise HTTPException(status_code=403, detail="Employee record not linked")
        employee = crud.get_by_id(db, models.Employee, request.employee_id)
        if not employee or employee.manager_id != current_employee.id:
            raise HTTPException(status_code=403, detail="Not allowed")

    request.status = "declined"
    request.reviewed_by = user.email
    request.reviewed_at = datetime.utcnow()
    db.commit()
    db.refresh(request)
    return request


@router.get("/documents", response_model=list[schemas.DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Document)


@router.post("/documents", response_model=schemas.DocumentOut, dependencies=[Depends(require_permission("employees.edit"))])
def create_document(
    payload: schemas.DocumentBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="document",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Document, payload.model_dump())
