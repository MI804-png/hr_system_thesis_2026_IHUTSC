from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user, get_team_employee_ids, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/performance",
    tags=["Performance"],
    dependencies=[Depends(require_permission("performance.view"))],
)


@router.get("/reviews", response_model=list[schemas.PerformanceReviewOut])
def list_reviews(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.PerformanceReview)
    return db.query(models.PerformanceReview).filter(models.PerformanceReview.employee_id.in_(team_ids)).all()


@router.post("/reviews", response_model=schemas.PerformanceReviewOut, dependencies=[Depends(require_permission("performance.edit"))])
def create_review(
    payload: schemas.PerformanceReviewBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="performance_review",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    data = payload.model_dump()
    ratings = db.query(models.EmployeeSkill.rating).filter(
        models.EmployeeSkill.employee_id == payload.employee_id,
        models.EmployeeSkill.rating.isnot(None),
    ).all()
    skill_ratings = [row[0] for row in ratings if row[0] is not None]
    goal_score = (payload.goal_progress or 0) / 10
    if skill_ratings:
        avg_skill = sum(skill_ratings) / len(skill_ratings)
        overall = (goal_score + avg_skill) / 2
    else:
        overall = goal_score
    data["overall_score"] = round(overall, 2)
    return crud.create_item(db, models.PerformanceReview, data)


@router.get("/goals", response_model=list[schemas.GoalOut])
def list_goals(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.Goal)
    return db.query(models.Goal).filter(models.Goal.employee_id.in_(team_ids)).all()


@router.post("/goals", response_model=schemas.GoalOut, dependencies=[Depends(require_permission("performance.edit"))])
def create_goal(
    payload: schemas.GoalBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="goal",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Goal, payload.model_dump())


@router.get("/promotions", response_model=list[schemas.PromotionRecommendationOut])
def list_promotions(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    team_ids = get_team_employee_ids(user, db)
    if team_ids is None:
        return crud.list_all(db, models.PromotionRecommendation)
    return db.query(models.PromotionRecommendation).filter(models.PromotionRecommendation.employee_id.in_(team_ids)).all()


@router.post("/promotions", response_model=schemas.PromotionRecommendationOut, dependencies=[Depends(require_permission("performance.edit"))])
def create_promotion(
    payload: schemas.PromotionRecommendationBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="promotion_recommendation",
        payload=payload.model_dump(),
        employee_id=payload.employee_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.PromotionRecommendation, payload.model_dump())
