from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_employee_for_user, require_permission

router = APIRouter(
    prefix="/engagement",
    tags=["Employee Engagement"],
)


# Surveys
@router.get("/surveys", response_model=List[schemas.SurveyOut])
def list_surveys(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List active surveys"""
    return db.query(models.Survey).filter(models.Survey.is_active == True).all()


@router.post("/surveys", response_model=schemas.SurveyOut, dependencies=[Depends(require_permission("surveys.edit"))])
def create_survey(
    payload: schemas.SurveyBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a new survey"""
    return crud.create_item(db, models.Survey, payload.model_dump())


@router.post("/surveys/{survey_id}/respond")
def submit_survey_response(
    survey_id: int,
    responses: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Submit survey response"""
    survey = db.query(models.Survey).filter(models.Survey.id == survey_id).first()
    if not survey or not survey.is_active:
        raise HTTPException(status_code=404, detail="Survey not found or inactive")
    
    employee = get_employee_for_user(user, db)
    employee_id = employee.id if employee and not survey.is_anonymous else None
    
    response = models.SurveyResponse(
        survey_id=survey_id,
        employee_id=employee_id,
        responses=responses
    )
    db.add(response)
    db.commit()
    
    return {"message": "Survey response submitted"}


@router.get("/surveys/{survey_id}/results", dependencies=[Depends(require_permission("surveys.view"))])
def get_survey_results(
    survey_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get survey results (admin/manager only)"""
    responses = db.query(models.SurveyResponse).filter(models.SurveyResponse.survey_id == survey_id).all()
    return {
        "survey_id": survey_id,
        "total_responses": len(responses),
        "responses": [{"id": r.id, "submitted_at": r.submitted_at, "data": r.responses} for r in responses]
    }


# Recognition System
@router.post("/recognition", response_model=schemas.RecognitionOut)
def give_recognition(
    payload: schemas.RecognitionCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Give recognition to a colleague"""
    from_employee = get_employee_for_user(user, db)
    if not from_employee:
        raise HTTPException(status_code=403, detail="Employee record not found")
    
    recognition = models.Recognition(
        from_employee_id=from_employee.id,
        to_employee_id=payload.to_employee_id,
        type=payload.type,
        category=payload.category,
        message=payload.message,
        points=payload.points
    )
    
    db.add(recognition)
    db.commit()
    db.refresh(recognition)
    
    # TODO: Send notification to recipient
    
    return recognition


@router.get("/recognition/received", response_model=List[schemas.RecognitionOut])
def get_my_recognitions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get recognitions received by current user"""
    employee = get_employee_for_user(user, db)
    if not employee:
        return []
    
    return db.query(models.Recognition).filter(
        models.Recognition.to_employee_id == employee.id
    ).order_by(models.Recognition.created_at.desc()).limit(50).all()


@router.get("/recognition/leaderboard")
def get_recognition_leaderboard(
    limit: int = 10,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get top recognized employees"""
    from sqlalchemy import func
    
    results = db.query(
        models.Recognition.to_employee_id,
        func.count(models.Recognition.id).label("recognition_count"),
        func.sum(models.Recognition.points).label("total_points")
    ).group_by(models.Recognition.to_employee_id).order_by(func.sum(models.Recognition.points).desc()).limit(limit).all()
    
    leaderboard = []
    for result in results:
        employee = db.query(models.Employee).filter(models.Employee.id == result.to_employee_id).first()
        if employee:
            leaderboard.append({
                "employee_id": employee.id,
                "name": f"{employee.first_name} {employee.last_name}",
                "recognition_count": result.recognition_count,
                "total_points": result.total_points or 0
            })
    
    return {"leaderboard": leaderboard}
