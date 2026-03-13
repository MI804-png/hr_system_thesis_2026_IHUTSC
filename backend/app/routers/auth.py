from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from ..security import hash_password, verify_password, create_access_token, decode_access_token
from .deps import get_db, require_permission

router = APIRouter(prefix="/auth", tags=["Auth"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    country: str | None = None


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    country: str


@router.post("/register")
def register_user(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role="employee",
        country=payload.country,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "role": user.role, "country": user.country}


@router.post("/login")
def login_user(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if payload.country and not user.country:
        user.country = payload.country
        db.commit()
    token = create_access_token({"sub": user.email, "role": user.role})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me")
def get_me(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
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
    return {"id": user.id, "email": user.email, "role": user.role, "country": user.country}


@router.get("/roles", response_model=list[schemas.RoleOut], dependencies=[Depends(require_permission("security.manage"))])
def list_roles(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Role)


@router.post("/roles", response_model=schemas.RoleOut, dependencies=[Depends(require_permission("security.manage"))])
def create_role(payload: schemas.RoleBase, db: Session = Depends(get_db)):
    return crud.create_item(db, models.Role, payload.model_dump())


@router.get("/permissions", response_model=list[schemas.PermissionOut], dependencies=[Depends(require_permission("security.manage"))])
def list_permissions(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Permission)


@router.post("/permissions", response_model=schemas.PermissionOut, dependencies=[Depends(require_permission("security.manage"))])
def create_permission(payload: schemas.PermissionBase, db: Session = Depends(get_db)):
    return crud.create_item(db, models.Permission, payload.model_dump())


@router.get("/role-permissions", response_model=list[schemas.RolePermissionOut], dependencies=[Depends(require_permission("security.manage"))])
def list_role_permissions(db: Session = Depends(get_db)):
    return crud.list_all(db, models.RolePermission)


@router.post("/role-permissions", response_model=schemas.RolePermissionOut, dependencies=[Depends(require_permission("security.manage"))])
def create_role_permission(payload: schemas.RolePermissionBase, db: Session = Depends(get_db)):
    return crud.create_item(db, models.RolePermission, payload.model_dump())
