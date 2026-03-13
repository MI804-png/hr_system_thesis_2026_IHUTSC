from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_current_user, get_db, get_team_employee_ids, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/training",
    tags=["Training"],
    dependencies=[Depends(require_permission("training.view"))],
)


@router.get("/programs", response_model=list[schemas.TrainingProgramOut])
def list_programs(db: Session = Depends(get_db)):
    return crud.list_all(db, models.TrainingProgram)


@router.post("/programs", response_model=schemas.TrainingProgramOut, dependencies=[Depends(require_permission("training.edit"))])
def create_program(
    payload: schemas.TrainingProgramBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="training_program",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.TrainingProgram, payload.model_dump())


@router.get("/enrollments", response_model=list[schemas.TrainingEnrollmentOut])
def list_enrollments(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.TrainingEnrollment)
    return db.query(models.TrainingEnrollment).filter(models.TrainingEnrollment.employee_id.in_(team_ids)).all()


@router.post("/enrollments", response_model=schemas.TrainingEnrollmentOut, dependencies=[Depends(require_permission("training.edit"))])
def create_enrollment(
    payload: schemas.TrainingEnrollmentBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="training_enrollment",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.TrainingEnrollment, payload.model_dump())


@router.get("/feedback", response_model=list[schemas.TrainingFeedbackOut])
def list_feedback(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.TrainingFeedback)
    return db.query(models.TrainingFeedback).filter(models.TrainingFeedback.employee_id.in_(team_ids)).all()


@router.post("/feedback", response_model=schemas.TrainingFeedbackOut, dependencies=[Depends(require_permission("training.edit"))])
def create_feedback(
    payload: schemas.TrainingFeedbackBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="training_feedback",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.TrainingFeedback, payload.model_dump())


@router.get("/learning-history", response_model=list[schemas.LearningHistoryOut])
def list_learning_history(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.LearningHistory)
    return db.query(models.LearningHistory).filter(models.LearningHistory.employee_id.in_(team_ids)).all()


@router.post("/learning-history", response_model=schemas.LearningHistoryOut, dependencies=[Depends(require_permission("training.edit"))])
def create_learning_history(
    payload: schemas.LearningHistoryBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="learning_history",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.LearningHistory, payload.model_dump())


@router.get("/skills", response_model=list[schemas.SkillOut])
def list_skills(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Skill)


@router.post("/skills", response_model=schemas.SkillOut, dependencies=[Depends(require_permission("training.edit"))])
def create_skill(
    payload: schemas.SkillBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="skill",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    existing = db.query(models.Skill).filter(models.Skill.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Skill already exists")
    try:
        return crud.create_item(db, models.Skill, payload.model_dump())
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Skill already exists")


@router.get("/employee-skills", response_model=list[schemas.EmployeeSkillOut])
def list_employee_skills(db: Session = Depends(get_db)):
    return crud.list_all(db, models.EmployeeSkill)


@router.post("/employee-skills", response_model=schemas.EmployeeSkillOut, dependencies=[Depends(require_permission("training.edit"))])
def create_employee_skill(
    payload: schemas.EmployeeSkillBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="employee_skill",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.EmployeeSkill, payload.model_dump())


@router.get("/certifications", response_model=list[schemas.CertificationOut])
def list_certifications(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Certification)


@router.post("/certifications", response_model=schemas.CertificationOut, dependencies=[Depends(require_permission("training.edit"))])
def create_certification(
    payload: schemas.CertificationBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="certification",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Certification, payload.model_dump())
