from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/workforce-planning",
    tags=["Workforce Planning"],
)


@router.get("/headcount-forecasts", response_model=list[schemas.HeadcountForecastOut])
def list_headcount_forecasts(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.HeadcountForecast)


@router.post("/headcount-forecasts", response_model=schemas.HeadcountForecastOut)
def create_headcount_forecast(
    payload: schemas.HeadcountForecastBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.HeadcountForecast, payload.model_dump())


@router.get("/scenarios", response_model=list[schemas.WorkforceScenarioOut])
def list_workforce_scenarios(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.WorkforceScenario)


@router.post("/scenarios", response_model=schemas.WorkforceScenarioOut)
def create_workforce_scenario(
    payload: schemas.WorkforceScenarioBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.WorkforceScenario, payload.model_dump())


@router.get("/cost-simulations", response_model=list[schemas.WorkforceCostSimulationOut])
def list_cost_simulations(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.WorkforceCostSimulation)


@router.post("/cost-simulations", response_model=schemas.WorkforceCostSimulationOut)
def create_cost_simulation(
    payload: schemas.WorkforceCostSimulationBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.WorkforceCostSimulation, payload.model_dump())


@router.get("/department-budgets", response_model=list[schemas.DepartmentBudgetOut])
def list_department_budgets(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DepartmentBudget)


@router.post("/department-budgets", response_model=schemas.DepartmentBudgetOut)
def create_department_budget(
    payload: schemas.DepartmentBudgetBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DepartmentBudget, payload.model_dump())
