from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_db, get_current_user

router = APIRouter(
    prefix="/marketplace",
    tags=["Marketplace & Ecosystem"],
)


@router.get("/plugins", response_model=list[schemas.MarketplacePluginOut])
def list_plugins(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.MarketplacePlugin)


@router.post("/plugins", response_model=schemas.MarketplacePluginOut)
def create_plugin(
    payload: schemas.MarketplacePluginBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.MarketplacePlugin, payload.model_dump())


@router.get("/developer-apps", response_model=list[schemas.DeveloperAppOut])
def list_developer_apps(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.DeveloperApp)


@router.post("/developer-apps", response_model=schemas.DeveloperAppOut)
def create_developer_app(
    payload: schemas.DeveloperAppBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.DeveloperApp, payload.model_dump())


@router.get("/webhooks", response_model=list[schemas.WebhookSubscriptionOut])
def list_webhooks(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.WebhookSubscription)


@router.post("/webhooks", response_model=schemas.WebhookSubscriptionOut)
def create_webhook(
    payload: schemas.WebhookSubscriptionBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.WebhookSubscription, payload.model_dump())


@router.get("/rate-policies", response_model=list[schemas.ApiRatePolicyOut])
def list_rate_policies(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.list_all(db, models.ApiRatePolicy)


@router.post("/rate-policies", response_model=schemas.ApiRatePolicyOut)
def create_rate_policy(
    payload: schemas.ApiRatePolicyBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return crud.create_item(db, models.ApiRatePolicy, payload.model_dump())
