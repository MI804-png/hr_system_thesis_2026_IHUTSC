from fastapi import APIRouter, Depends, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import date as date_type, datetime
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission, get_employee_for_user

router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"],
    dependencies=[Depends(require_permission("attendance.view"))],
)


@router.get("/records", response_model=list[schemas.AttendanceOut])
def list_records(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.Attendance)
    return db.query(models.Attendance).filter(models.Attendance.employee_id.in_(team_ids)).all()


@router.post("/records", response_model=schemas.AttendanceOut, dependencies=[Depends(require_permission("attendance.edit"))])
def create_record(
    payload: schemas.AttendanceBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="attendance",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Attendance, payload.model_dump())


@router.get("/shifts", response_model=list[schemas.ShiftOut])
def list_shifts(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Shift)


@router.post("/shifts", response_model=schemas.ShiftOut, dependencies=[Depends(require_permission("attendance.edit"))])
def create_shift(
    payload: schemas.ShiftBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="shift",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Shift, payload.model_dump())


@router.get("/rules", response_model=list[schemas.AttendanceRuleOut])
def list_rules(db: Session = Depends(get_db)):
    return crud.list_all(db, models.AttendanceRule)


@router.post("/rules", response_model=schemas.AttendanceRuleOut, dependencies=[Depends(require_permission("attendance.edit"))])
def create_rule(
    payload: schemas.AttendanceRuleBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="attendance_rule",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.AttendanceRule, payload.model_dump())


@router.get("/holidays", response_model=list[schemas.HolidayOut])
def list_holidays(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Holiday)


@router.post("/holidays", response_model=schemas.HolidayOut, dependencies=[Depends(require_permission("attendance.edit"))])
def create_holiday(
    payload: schemas.HolidayBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="holiday",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Holiday, payload.model_dump())


@router.post("/clock-in")
def clock_in(
    latitude: float = Query(None, description="GPS Latitude"),
    longitude: float = Query(None, description="GPS Longitude"),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """
    Clock in for the current user with optional GPS location
    """
    employee = get_employee_for_user(user, db)
    if not employee:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "Employee record not found"}
        )
    
    today = date_type.today()
    
    # Check if already clocked in today
    existing = db.query(models.Attendance).filter(
        models.Attendance.employee_id == employee.id,
        models.Attendance.date == today
    ).first()
    
    if existing and existing.clock_in:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": "Already clocked in today", "attendance": {"id": existing.id, "clock_in": existing.clock_in}}
        )
    
    # Create new attendance record
    now = datetime.now().strftime("%H:%M:%S")
    
    location_verified = False
    if latitude is not None and longitude is not None:
        # Simple verification: could add office location checking here
        location_verified = True
    
    attendance_data = {
        "employee_id": employee.id,
        "date": today,
        "clock_in": now,
        "status": "present",
        "gps_latitude": latitude,
        "gps_longitude": longitude,
        "location_verified": location_verified,
    }
    
    if existing:
        # Update existing record
        for key, value in attendance_data.items():
            setattr(existing, key, value)
        db.commit()
        db.refresh(existing)
        record = existing
    else:
        record = crud.create_item(db, models.Attendance, attendance_data)
    
    return {
        "message": "Clocked in successfully",
        "attendance": {
            "id": record.id,
            "date": str(record.date),
            "clock_in": record.clock_in,
            "gps_location": f"{latitude}, {longitude}" if latitude and longitude else None,
            "location_verified": record.location_verified,
        }
    }


@router.post("/clock-out")
def clock_out(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """
    Clock out for the current user
    """
    employee = get_employee_for_user(user, db)
    if not employee:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "Employee record not found"}
        )
    
    today = date_type.today()
    
    # Find today's attendance record
    attendance = db.query(models.Attendance).filter(
        models.Attendance.employee_id == employee.id,
        models.Attendance.date == today
    ).first()
    
    if not attendance or not attendance.clock_in:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": "No clock-in record found for today"}
        )
    
    if attendance.clock_out:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": "Already clocked out today"}
        )
    
    now = datetime.now().strftime("%H:%M:%S")
    attendance.clock_out = now
    
    # Calculate overtime (simple example: more than 8 hours)
    try:
        clock_in_time = datetime.strptime(attendance.clock_in, "%H:%M:%S")
        clock_out_time = datetime.strptime(now, "%H:%M:%S")
        hours_worked = (clock_out_time - clock_in_time).total_seconds() / 3600
        
        if hours_worked > 8:
            attendance.overtime_hours = round(hours_worked - 8, 2)
    except:
        pass
    
    db.commit()
    db.refresh(attendance)
    
    return {
        "message": "Clocked out successfully",
        "attendance": {
            "id": attendance.id,
            "date": str(attendance.date),
            "clock_in": attendance.clock_in,
            "clock_out": attendance.clock_out,
            "overtime_hours": attendance.overtime_hours,
        }
    }


@router.get("/my-attendance")
def my_attendance(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get attendance records for the current user"""
    employee = get_employee_for_user(user, db)
    if not employee:
        return {"records": []}
    
    records = db.query(models.Attendance).filter(
        models.Attendance.employee_id == employee.id
    ).order_by(models.Attendance.date.desc()).limit(30).all()
    
    return {
        "employee_id": employee.id,
        "records": [
            {
                "id": r.id,
                "date": str(r.date),
                "clock_in": r.clock_in,
                "clock_out": r.clock_out,
                "status": r.status,
                "overtime_hours": r.overtime_hours,
                "location_verified": r.location_verified,
            }
            for r in records
        ]
    }
