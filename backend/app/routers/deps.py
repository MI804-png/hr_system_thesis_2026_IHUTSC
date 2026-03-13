from typing import Generator
import json
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session
from ..db import SessionLocal
from .. import models
from ..security import decode_access_token


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> models.User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1].strip()
    payload = decode_access_token(token)
    email = payload.get("sub")
    if not email:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


def get_employee_for_user(user: models.User, db: Session) -> models.Employee | None:
    if user.employee:
        return user.employee
    return db.query(models.Employee).filter(models.Employee.email == user.email).first()


def require_permission(permission_name: str):
    def _dependency(
        user: models.User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> models.User:
        if user.role == "admin":
            return user

        role = db.query(models.Role).filter(models.Role.name == user.role).first()
        if not role:
            raise HTTPException(status_code=403, detail="Role not found")

        permission = db.query(models.Permission).filter(models.Permission.name == permission_name).first()
        if not permission:
            raise HTTPException(status_code=403, detail="Permission not found")

        link = (
            db.query(models.RolePermission)
            .filter(
                models.RolePermission.role_id == role.id,
                models.RolePermission.permission_id == permission.id,
            )
            .first()
        )
        if not link:
            raise HTTPException(status_code=403, detail="Permission denied")
        return user

    return _dependency


def ensure_manager_scope(
    user: models.User,
    db: Session,
    employee_id: int | None,
) -> None:
    if user.role != "manager" or employee_id is None:
        return

    current_employee = get_employee_for_user(user, db)
    if not current_employee:
        raise HTTPException(status_code=403, detail="Employee record not linked")

    if employee_id == current_employee.id:
        return

    employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not employee or employee.manager_id != current_employee.id:
        raise HTTPException(status_code=403, detail="Not allowed")


def get_team_employee_ids(user: models.User, db: Session) -> list[int] | None:
    if user.role == "admin":
        return None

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
        return team_ids

    return [current_employee.id]


def create_approval_request(
    db: Session,
    user: models.User,
    action: str,
    resource_type: str,
    payload: dict[str, object] | None = None,
    resource_id: int | None = None,
) -> models.ApprovalRequest:
    request = models.ApprovalRequest(
        resource_type=resource_type,
        action=action,
        resource_id=resource_id,
        payload=json.dumps(payload or {}),
        status="pending",
        requested_by=user.email,
    )
    db.add(request)
    db.commit()
    db.refresh(request)
    return request


def maybe_create_manager_approval(
    user: models.User,
    db: Session,
    action: str,
    resource_type: str,
    payload: dict[str, object] | None = None,
    resource_id: int | None = None,
    employee_id: int | None = None,
) -> models.ApprovalRequest | None:
    if user.role != "manager":
        return None
    ensure_manager_scope(user, db, employee_id)
    return create_approval_request(
        db=db,
        user=user,
        action=action,
        resource_type=resource_type,
        payload=payload,
        resource_id=resource_id,
    )
