from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .db import Base, engine, SessionLocal
from .migrations import migrate_db
from .seed import seed_db
from .routers import (
    auth,
    employees,
    recruitment,
    onboarding,
    offboarding,
    attendance,
    leave,
    payroll,
    performance,
    training,
    benefits,
    compliance,
    reports,
    intelligence,
    analytics,
    backup,
    approvals,
    expenses,
    # New Enterprise Features
    workflows,
    notifications,
    signatures,
    integrations,
    engagement,
    predictions,
    hiring_intelligence,
    compliance_infrastructure,
    localization,
    data_governance,
    scalability,
    security_hardening,
    org_modeling,
    compensation,
    workforce_planning,
    document_templates,
    marketplace,
    # Critical Production-Readiness Features
    observability,
    feature_lifecycle,
    disaster_recovery,
    api_governance,
    financial_integrity,
    ai_governance,
    data_architecture,
    billing,
    global_mobility,
    labor_relations,
    hse,
    case_management,
    knowledge_base,
    data_warehouse,
    mobile_app,
    accessibility,
    esg_reporting,
    certifications,
)
from .routers.deps import get_current_user

app = FastAPI(title="HR System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    migrate_db(engine)
    db = SessionLocal()
    try:
        seed_db(db)
    finally:
        db.close()
    backup.start_backup_scheduler()


@app.get("/")
def root():
    return {"status": "ok", "message": "HR System API"}


app.include_router(auth.router)
app.include_router(employees.router, dependencies=[Depends(get_current_user)])
app.include_router(recruitment.router, dependencies=[Depends(get_current_user)])
app.include_router(onboarding.router, dependencies=[Depends(get_current_user)])
app.include_router(offboarding.router, dependencies=[Depends(get_current_user)])
app.include_router(attendance.router, dependencies=[Depends(get_current_user)])
app.include_router(leave.router, dependencies=[Depends(get_current_user)])
app.include_router(payroll.router, dependencies=[Depends(get_current_user)])
app.include_router(performance.router, dependencies=[Depends(get_current_user)])
app.include_router(training.router, dependencies=[Depends(get_current_user)])
app.include_router(benefits.router, dependencies=[Depends(get_current_user)])
app.include_router(compliance.router, dependencies=[Depends(get_current_user)])
app.include_router(reports.router, dependencies=[Depends(get_current_user)])
app.include_router(intelligence.router, dependencies=[Depends(get_current_user)])
app.include_router(analytics.router, dependencies=[Depends(get_current_user)])
app.include_router(backup.router, dependencies=[Depends(get_current_user)])
app.include_router(approvals.router, dependencies=[Depends(get_current_user)])
app.include_router(expenses.router, dependencies=[Depends(get_current_user)])

# New Enterprise Features
app.include_router(workflows.router, dependencies=[Depends(get_current_user)])
app.include_router(notifications.router, dependencies=[Depends(get_current_user)])
app.include_router(signatures.router, dependencies=[Depends(get_current_user)])
app.include_router(integrations.router, dependencies=[Depends(get_current_user)])
app.include_router(engagement.router, dependencies=[Depends(get_current_user)])
app.include_router(predictions.router, dependencies=[Depends(get_current_user)])
app.include_router(hiring_intelligence.router, dependencies=[Depends(get_current_user)])

# Enterprise foundation extensions
app.include_router(compliance_infrastructure.router, dependencies=[Depends(get_current_user)])
app.include_router(localization.router, dependencies=[Depends(get_current_user)])
app.include_router(data_governance.router, dependencies=[Depends(get_current_user)])
app.include_router(scalability.router, dependencies=[Depends(get_current_user)])
app.include_router(security_hardening.router, dependencies=[Depends(get_current_user)])
app.include_router(org_modeling.router, dependencies=[Depends(get_current_user)])
app.include_router(compensation.router, dependencies=[Depends(get_current_user)])
app.include_router(workforce_planning.router, dependencies=[Depends(get_current_user)])
app.include_router(document_templates.router, dependencies=[Depends(get_current_user)])
app.include_router(marketplace.router, dependencies=[Depends(get_current_user)])

# Critical Production-Readiness Features
app.include_router(observability.router)  # Health checks, metrics, status pages (public)
app.include_router(feature_lifecycle.router, dependencies=[Depends(get_current_user)])
app.include_router(disaster_recovery.router, dependencies=[Depends(get_current_user)])
app.include_router(api_governance.router, dependencies=[Depends(get_current_user)])
app.include_router(financial_integrity.router, dependencies=[Depends(get_current_user)])
app.include_router(ai_governance.router, dependencies=[Depends(get_current_user)])
app.include_router(data_architecture.router, dependencies=[Depends(get_current_user)])
app.include_router(billing.router, dependencies=[Depends(get_current_user)])

# Enterprise add-ons for multinationals and compliance
app.include_router(global_mobility.router, dependencies=[Depends(get_current_user)])
app.include_router(labor_relations.router, dependencies=[Depends(get_current_user)])
app.include_router(hse.router, dependencies=[Depends(get_current_user)])
app.include_router(case_management.router, dependencies=[Depends(get_current_user)])
app.include_router(knowledge_base.router, dependencies=[Depends(get_current_user)])
app.include_router(data_warehouse.router, dependencies=[Depends(get_current_user)])
app.include_router(mobile_app.router, dependencies=[Depends(get_current_user)])
app.include_router(accessibility.router, dependencies=[Depends(get_current_user)])
app.include_router(esg_reporting.router, dependencies=[Depends(get_current_user)])
app.include_router(certifications.router, dependencies=[Depends(get_current_user)])
