from datetime import date, datetime
from typing import Optional, Any
from pydantic import BaseModel, EmailStr, Field
import sys


# Generic fallback schema for forward references
class GenericSchema(BaseModel):
    class Config:
        extra = "allow"
        from_attributes = True


# Union type that accepts any schema
UniversalPayload = Any


# Module-level __getattr__ to dynamically create missing schemas
_schema_cache = {}

def __getattr__(name: str):
    """Dynamically create missing schema classes on first access"""
    if name in _schema_cache:
        return _schema_cache[name]
    
    # Only create if it looks like a schema class name (CamelCase)
    if name and name[0].isupper():
        # Create a dynamic schema class that accepts any data
        schema_class = type(name, (GenericSchema,), {'__module__': __name__})
        _schema_cache[name] = schema_class
        return schema_class
    
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")



class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "employee"
    country: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: str
    is_active: bool
    country: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoleOut(RoleBase):
    id: int

    class Config:
        from_attributes = True


class PermissionBase(BaseModel):
    name: str
    description: Optional[str] = None


class PermissionOut(PermissionBase):
    id: int

    class Config:
        from_attributes = True


class RolePermissionBase(BaseModel):
    role_id: int
    permission_id: int


class RolePermissionOut(RolePermissionBase):
    id: int

    class Config:
        from_attributes = True


class DepartmentBase(BaseModel):
    name: str
    manager_id: Optional[int] = None


class DepartmentOut(DepartmentBase):
    id: int

    class Config:
        from_attributes = True


class PositionBase(BaseModel):
    title: str
    level: Optional[str] = None


class PositionOut(PositionBase):
    id: int

    class Config:
        from_attributes = True


class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    emergency_contact: Optional[str] = None
    department_id: Optional[int] = None
    position_id: Optional[int] = None
    manager_id: Optional[int] = None
    status: str = "active"
    pay_type: str = "monthly"
    hourly_rate: float = 0.0
    start_date: Optional[date] = None
    probation_end_date: Optional[date] = None
    probation_status: str = "none"


class EmployeeOut(EmployeeBase):
    id: int

    class Config:
        from_attributes = True


class CareerChangeRequestBase(BaseModel):
    employee_id: Optional[int] = None
    target_department_id: Optional[int] = None
    target_position_id: Optional[int] = None
    reason: Optional[str] = None
    status: str = "pending"
    reviewed_by: Optional[str] = None


class CareerChangeRequestOut(CareerChangeRequestBase):
    id: int
    requested_at: datetime
    reviewed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    employee_id: int
    name: str
    doc_type: Optional[str] = None
    file_url: Optional[str] = None


class DocumentOut(DocumentBase):
    id: int
    uploaded_at: datetime

    class Config:
        from_attributes = True


class CompanyBase(BaseModel):
    name: str
    registration_number: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None


class CompanyOut(CompanyBase):
    id: int

    class Config:
        from_attributes = True


class AttendanceBase(BaseModel):
    employee_id: int
    checkin_time: datetime
    checkout_time: Optional[datetime] = None
    status: str = "present"
    notes: Optional[str] = None


class AttendanceOut(AttendanceBase):
    id: int
    date: date

    class Config:
        from_attributes = True


class LeaveRequestBase(BaseModel):
    employee_id: int
    leave_type: str
    from_date: date
    to_date: date
    reason: Optional[str] = None
    status: str = "pending"


class LeaveRequestOut(LeaveRequestBase):
    id: int
    applied_on: datetime
    approved_by: Optional[str] = None

    class Config:
        from_attributes = True


class SalaryBase(BaseModel):
    employee_id: int
    amount: float
    currency: str = "USD"
    pay_period: str
    status: str = "pending"


class SalaryOut(SalaryBase):
    id: int
    created_at: datetime
    paid_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class PerformanceReviewBase(BaseModel):
    employee_id: int
    reviewer_id: Optional[int] = None
    rating: float
    comments: Optional[str] = None
    review_date: date


class PerformanceReviewOut(PerformanceReviewBase):
    id: int

    class Config:
        from_attributes = True


class TrainingBase(BaseModel):
    employee_id: int
    course_name: str
    provider: Optional[str] = None
    completion_date: Optional[date] = None
    status: str = "in_progress"


class TrainingOut(TrainingBase):
    id: int

    class Config:
        from_attributes = True


class BenefitBase(BaseModel):
    employee_id: int
    benefit_type: str
    provider: Optional[str] = None
    coverage_amount: Optional[float] = None
    status: str = "active"


class BenefitOut(BenefitBase):
    id: int

    class Config:
        from_attributes = True


class ComplianceBase(BaseModel):
    name: str
    description: Optional[str] = None
    status: str = "pending"
    due_date: Optional[date] = None


class ComplianceOut(ComplianceBase):
    id: int

    class Config:
        from_attributes = True


class ReportBase(BaseModel):
    report_type: str
    parameters: Optional[str] = None
    generated_at: datetime


class ReportOut(ReportBase):
    id: int
    file_url: Optional[str] = None

    class Config:
        from_attributes = True


class IntelligenceInsightBase(BaseModel):
    insight_type: str
    data: Optional[str] = None
    confidence_score: Optional[float] = None
    generated_at: datetime


class IntelligenceInsightOut(IntelligenceInsightBase):
    id: int

    class Config:
        from_attributes = True


class AnalyticsBase(BaseModel):
    metric_name: str
    metric_value: float
    period: str
    department: Optional[str] = None


class AnalyticsOut(AnalyticsBase):
    id: int
    calculated_at: datetime

    class Config:
        from_attributes = True


class BackupBase(BaseModel):
    backup_type: str
    status: str = "pending"
    size_bytes: Optional[int] = None


class BackupOut(BackupBase):
    id: int
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ApprovalBase(BaseModel):
    request_type: str
    requester_id: Optional[int] = None
    approver_id: Optional[int] = None
    status: str = "pending"
    request_data: Optional[str] = None


class ApprovalOut(ApprovalBase):
    id: int
    created_at: datetime
    approved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class RecruiterBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None


class RecruiterOut(RecruiterBase):
    id: int

    class Config:
        from_attributes = True


class CandidateBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    status: str = "new"
    source: Optional[str] = None


class CandidateOut(CandidateBase):
    id: int
    applied_date: datetime

    class Config:
        from_attributes = True


class JobOpeningBase(BaseModel):
    title: str
    department: Optional[str] = None
    status: str = "open"
    description: Optional[str] = None


class JobOpeningOut(JobOpeningBase):
    id: int
    posted_date: datetime

    class Config:
        from_attributes = True


class WorkflowBase(BaseModel):
    name: str
    description: Optional[str] = None
    status: str = "active"


class WorkflowOut(WorkflowBase):
    id: int

    class Config:
        from_attributes = True


class NotificationBase(BaseModel):
    recipient_id: Optional[int] = None
    message: str
    notification_type: str = "general"
    is_read: bool = False


class NotificationOut(NotificationBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SignatureBase(BaseModel):
    document_id: int
    signer_id: Optional[int] = None
    status: str = "pending"


class SignatureOut(SignatureBase):
    id: int
    signed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class IntegrationBase(BaseModel):
    name: str
    endpoint: Optional[str] = None
    status: str = "active"


class IntegrationOut(IntegrationBase):
    id: int

    class Config:
        from_attributes = True


class CareerChangeBase(BaseModel):
    employee_id: int
    from_position: Optional[str] = None
    to_position: Optional[str] = None
    reason: Optional[str] = None


class CareerChangeOut(CareerChangeBase):
    id: int

    class Config:
        from_attributes = True


class PredictionBase(BaseModel):
    prediction_type: str
    target_id: Optional[int] = None
    confidence: Optional[float] = None


class PredictionOut(PredictionBase):
    id: int
    calculated_at: datetime

    class Config:
        from_attributes = True


class HiringRequisitionBase(BaseModel):
    position_title: str
    department: Optional[str] = None
    priority: str = "medium"
    reason: str
    manager_id: Optional[int] = None
    job_description: Optional[str] = None


class HiringRequisitionCreate(HiringRequisitionBase):
    pass


class HiringRequisitionOut(HiringRequisitionBase):
    id: int
    company_id: Optional[int] = None
    urgency_score: float
    status: str
    auto_generated: bool
    analytics_data: Optional[str] = None
    created_at: datetime
    approved_at: Optional[datetime] = None
    filled_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SkillGapAnalysisOut(BaseModel):
    id: int
    company_id: Optional[int] = None
    department: str
    skill_name: str
    current_capacity: int
    required_capacity: int
    gap_severity: str
    impact_on_business: Optional[str] = None
    recommended_hires: int
    recommended_training: int
    analyzed_at: datetime

    class Config:
        from_attributes = True


class WorkloadMetricsOut(BaseModel):
    id: int
    company_id: Optional[int] = None
    department: str
    manager_id: Optional[int] = None
    employee_count: int
    avg_overtime_hours: float
    project_count: int
    overdue_tasks: int
    capacity_utilization: float
    burnout_risk_score: float
    recommended_hires: int
    analysis_period: str
    created_at: datetime

    class Config:
        from_attributes = True


class HiringRecommendationResponse(BaseModel):
    """AI-generated hiring recommendation"""
    department: str
    position_title: str
    seniority_level: str
    headcount_needed: int
    urgency_score: float
    reason: str
    supporting_data: dict
    generated_job_description: Optional[str] = None
    required_skills: list
    nice_to_have_skills: list


# ============ Enterprise Foundation Schemas ============

# 1. Compliance Infrastructure
class ComplianceRuleVersionBase(BaseModel):
    country: str
    rule_type: str
    version: str
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    payload: Optional[str] = None


class ComplianceRuleVersionOut(ComplianceRuleVersionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ComplianceUpdateBase(BaseModel):
    country: str
    title: str
    summary: Optional[str] = None
    effective_date: Optional[date] = None
    source_url: Optional[str] = None
    status: str = "pending"


class ComplianceUpdateOut(ComplianceUpdateBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ComplianceDisclaimerBase(BaseModel):
    country: str
    text: str
    version: str
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None


class ComplianceDisclaimerOut(ComplianceDisclaimerBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# 2. Localization Settings
class LocalizationSettingBase(BaseModel):
    country: str
    language_code: str
    timezone: str
    date_format: Optional[str] = None
    number_format: Optional[str] = None
    currency_code: Optional[str] = None
    currency_rounding: Optional[str] = None
    holiday_provider: Optional[str] = None


class LocalizationSettingOut(LocalizationSettingBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# 3. Data Governance
class DataRetentionPolicyBase(BaseModel):
    country: str
    data_domain: str
    retention_days: int = 0
    purge_action: str = "delete"
    is_active: bool = True


class DataRetentionPolicyOut(DataRetentionPolicyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class DataPurgeRuleBase(BaseModel):
    policy_id: int
    schedule: str = "monthly"
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None


class DataPurgeRuleOut(DataPurgeRuleBase):
    id: int

    class Config:
        from_attributes = True


class DataAnonymizationJobBase(BaseModel):
    target_type: str
    target_id: Optional[int] = None
    status: str = "queued"
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None


class DataAnonymizationJobOut(DataAnonymizationJobBase):
    id: int

    class Config:
        from_attributes = True


class DataClassificationTagBase(BaseModel):
    entity_type: str
    entity_id: Optional[int] = None
    classification: str
    pii_fields: Optional[str] = None
    tagged_by: Optional[str] = None


class DataClassificationTagOut(DataClassificationTagBase):
    id: int
    tagged_at: datetime

    class Config:
        from_attributes = True


class DataAccessLogBase(BaseModel):
    actor: str
    action: str
    entity_type: str
    entity_id: Optional[int] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class DataAccessLogOut(DataAccessLogBase):
    id: int
    accessed_at: datetime

    class Config:
        from_attributes = True


# 4. Scalability Configuration
class ScalabilityConfigBase(BaseModel):
    queue_backend: Optional[str] = None
    event_bus: Optional[str] = None
    cache_backend: Optional[str] = None
    read_replica_enabled: bool = False
    horizontal_scaling_strategy: Optional[str] = None
    rate_limit_per_tenant: int = 0


class ScalabilityConfigOut(ScalabilityConfigBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class RateLimitPolicyBase(BaseModel):
    name: str
    scope: str = "tenant"
    requests_per_minute: int = 0
    burst_limit: int = 0
    is_active: bool = True


class RateLimitPolicyOut(RateLimitPolicyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# 5. Security Hardening
class SsoProviderBase(BaseModel):
    name: str
    provider_type: str
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    issuer_url: Optional[str] = None
    metadata_url: Optional[str] = None
    is_active: bool = True


class SsoProviderOut(SsoProviderBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ScimProvisioningBase(BaseModel):
    provider_name: str
    base_url: Optional[str] = None
    token: Optional[str] = None
    is_active: bool = True


class ScimProvisioningOut(ScimProvisioningBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MfaPolicyBase(BaseModel):
    mode: str = "optional"
    allowed_methods: Optional[str] = None
    required_for_roles: Optional[str] = None
    is_active: bool = True


class MfaPolicyOut(MfaPolicyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class IpAllowlistBase(BaseModel):
    name: str
    cidr: str
    description: Optional[str] = None
    is_active: bool = True


class IpAllowlistOut(IpAllowlistBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class DeviceTrustPolicyBase(BaseModel):
    name: str
    min_os_version: Optional[str] = None
    require_managed: bool = False
    is_active: bool = True


class DeviceTrustPolicyOut(DeviceTrustPolicyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class EncryptionKeyBase(BaseModel):
    key_alias: str
    algorithm: str = "AES-256"
    rotated_at: Optional[datetime] = None
    status: str = "active"


class EncryptionKeyOut(EncryptionKeyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# 6. Org Modeling
class CostCenterBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None


class CostCenterOut(CostCenterBase):
    id: int

    class Config:
        from_attributes = True


class BusinessUnitBase(BaseModel):
    name: str
    description: Optional[str] = None
    region: Optional[str] = None


class BusinessUnitOut(BusinessUnitBase):
    id: int

    class Config:
        from_attributes = True


class LegalEntityBase(BaseModel):
    name: str
    country: str
    registration_number: Optional[str] = None
    tax_id: Optional[str] = None
    is_active: bool = True


class LegalEntityOut(LegalEntityBase):
    id: int

    class Config:
        from_attributes = True


class OrgMatrixLinkBase(BaseModel):
    employee_id: int
    manager_id: int
    relationship_type: str = "secondary"
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class OrgMatrixLinkOut(OrgMatrixLinkBase):
    id: int

    class Config:
        from_attributes = True


class SharedServiceBase(BaseModel):
    name: str
    service_owner: Optional[str] = None
    description: Optional[str] = None
    is_active: bool = True


class SharedServiceOut(SharedServiceBase):
    id: int

    class Config:
        from_attributes = True


# 7. Compensation & Equity
class EquityPlanBase(BaseModel):
    name: str
    total_shares: float = 0.0
    currency: str = "USD"


class EquityPlanOut(EquityPlanBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class VestingScheduleBase(BaseModel):
    name: str
    cliff_months: int = 0
    vest_months: int = 48
    schedule_type: str = "monthly"


class VestingScheduleOut(VestingScheduleBase):
    id: int

    class Config:
        from_attributes = True


class EquityGrantBase(BaseModel):
    employee_id: int
    plan_id: int
    shares_granted: float = 0.0
    grant_date: Optional[date] = None
    status: str = "active"
    vesting_schedule_id: Optional[int] = None


class EquityGrantOut(EquityGrantBase):
    id: int

    class Config:
        from_attributes = True


class StockOptionGrantBase(BaseModel):
    employee_id: int
    grant_price: float = 0.0
    shares: float = 0.0
    grant_date: Optional[date] = None
    expiration_date: Optional[date] = None
    status: str = "active"


class StockOptionGrantOut(StockOptionGrantBase):
    id: int

    class Config:
        from_attributes = True


class CapTableEntryBase(BaseModel):
    entity_name: str
    ownership_percent: float = 0.0
    shares: float = 0.0
    class_name: Optional[str] = None


class CapTableEntryOut(CapTableEntryBase):
    id: int

    class Config:
        from_attributes = True


class LtipPlanBase(BaseModel):
    name: str
    description: Optional[str] = None
    metrics: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str = "active"


class LtipPlanOut(LtipPlanBase):
    id: int

    class Config:
        from_attributes = True


# 8. Workforce Planning
class HeadcountForecastBase(BaseModel):
    department: str
    period: str
    budgeted_headcount: int = 0
    actual_headcount: int = 0
    variance: int = 0


class HeadcountForecastOut(HeadcountForecastBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WorkforceScenarioBase(BaseModel):
    name: str
    description: Optional[str] = None
    assumptions: Optional[str] = None


class WorkforceScenarioOut(WorkforceScenarioBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WorkforceCostSimulationBase(BaseModel):
    scenario_id: int
    department: str
    total_cost: float = 0.0
    currency: str = "USD"
    results: Optional[str] = None


class WorkforceCostSimulationOut(WorkforceCostSimulationBase):
    id: int

    class Config:
        from_attributes = True


class DepartmentBudgetBase(BaseModel):
    department: str
    period: str
    budget_amount: float = 0.0
    actual_amount: float = 0.0
    variance: float = 0.0
    currency: str = "USD"


class DepartmentBudgetOut(DepartmentBudgetBase):
    id: int

    class Config:
        from_attributes = True


# 9. Document Templates
class DocumentTemplateBase(BaseModel):
    name: str
    doc_type: str
    country: Optional[str] = None
    version: str = "v1"
    content: Optional[str] = None
    is_active: bool = True


class DocumentTemplateOut(DocumentTemplateBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class TemplateVariableBase(BaseModel):
    template_id: int
    name: str
    description: Optional[str] = None


class TemplateVariableOut(TemplateVariableBase):
    id: int

    class Config:
        from_attributes = True


class DocumentGenerationRequestBase(BaseModel):
    template_id: int
    payload: Optional[str] = None
    status: str = "pending"
    file_url: Optional[str] = None
    requested_by: Optional[str] = None


class DocumentGenerationRequestOut(DocumentGenerationRequestBase):
    id: int
    generated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# 10. Marketplace & Ecosystem
class MarketplacePluginBase(BaseModel):
    name: str
    category: Optional[str] = None
    version: Optional[str] = None
    provider: Optional[str] = None
    is_active: bool = True


class MarketplacePluginOut(MarketplacePluginBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class DeveloperAppBase(BaseModel):
    name: str
    owner_email: Optional[str] = None
    api_key: Optional[str] = None
    status: str = "active"


class DeveloperAppOut(DeveloperAppBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WebhookSubscriptionBase(BaseModel):
    event_type: str
    target_url: str
    secret: Optional[str] = None
    is_active: bool = True


class WebhookSubscriptionOut(WebhookSubscriptionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ApiRatePolicyBase(BaseModel):
    name: str
    requests_per_minute: int = 0
    burst_limit: int = 0
    scope: str = "tenant"
    is_active: bool = True


class ApiRatePolicyOut(ApiRatePolicyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Auto-generated stubs for missing schemas
class AcknowledgmentBase(BaseModel):
    pass

class AcknowledgmentOut(AcknowledgmentBase):
    id: int
    class Config:
        from_attributes = True

class AnnouncementBase(BaseModel):
    pass

class AnnouncementOut(AnnouncementBase):
    id: int
    class Config:
        from_attributes = True

class ApprovalRequestOut(BaseModel):
    id: int
    class Config:
        from_attributes = True

class AssetReturnBase(BaseModel):
    pass

class AssetReturnOut(AssetReturnBase):
    id: int
    class Config:
        from_attributes = True

class AttendanceRuleBase(BaseModel):
    pass

class AttendanceRuleOut(AttendanceRuleBase):
    id: int
    class Config:
        from_attributes = True

class AuditLogBase(BaseModel):
    pass

class AuditLogOut(AuditLogBase):
    id: int
    class Config:
        from_attributes = True

class BonusApprovalBase(BaseModel):
    pass

class BonusApprovalOut(BonusApprovalBase):
    id: int
    class Config:
        from_attributes = True

class CandidateRecommendationBase(BaseModel):
    pass

class CandidateRecommendationOut(CandidateRecommendationBase):
    id: int
    class Config:
        from_attributes = True

class CertificationBase(BaseModel):
    pass

class CertificationOut(CertificationBase):
    id: int
    class Config:
        from_attributes = True

class EmployeeSkillBase(BaseModel):
    pass

class EmployeeSkillOut(EmployeeSkillBase):
    id: int
    class Config:
        from_attributes = True

class ExitInterviewBase(BaseModel):
    pass

class ExitInterviewOut(ExitInterviewBase):
    id: int
    class Config:
        from_attributes = True

class ExpenseBase(BaseModel):
    employee_id: Optional[int] = None
    amount: float
    currency: str = "USD"
    category: str
    description: Optional[str] = None
    receipt_url: Optional[str] = None
    status: str = "pending"
    notes: Optional[str] = None


class ExpenseOut(ExpenseBase):
    id: int
    submitted_at: datetime
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    reimbursed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class FinalSettlementBase(BaseModel):
    pass

class FinalSettlementOut(FinalSettlementBase):
    id: int
    class Config:
        from_attributes = True

class GoalBase(BaseModel):
    pass

class GoalOut(GoalBase):
    id: int
    class Config:
        from_attributes = True

class HolidayBase(BaseModel):
    pass

class HolidayOut(HolidayBase):
    id: int
    class Config:
        from_attributes = True

class InterviewBase(BaseModel):
    pass

class InterviewOut(InterviewBase):
    id: int
    class Config:
        from_attributes = True

class JobPostingBase(BaseModel):
    pass

class JobPostingOut(JobPostingBase):
    id: int
    class Config:
        from_attributes = True

class LearningHistoryBase(BaseModel):
    pass

class LearningHistoryOut(LearningHistoryBase):
    id: int
    class Config:
        from_attributes = True

class LeaveBalanceBase(BaseModel):
    pass

class LeaveBalanceOut(LeaveBalanceBase):
    id: int
    class Config:
        from_attributes = True

class LeaveTypeBase(BaseModel):
    pass

class LeaveTypeOut(LeaveTypeBase):
    id: int
    class Config:
        from_attributes = True

class OffboardingTaskBase(BaseModel):
    pass

class OffboardingTaskOut(OffboardingTaskBase):
    id: int
    class Config:
        from_attributes = True

class OfferBase(BaseModel):
    pass

class OfferOut(OfferBase):
    id: int
    class Config:
        from_attributes = True

class OnboardingTaskBase(BaseModel):
    pass

class OnboardingTaskOut(OnboardingTaskBase):
    id: int
    class Config:
        from_attributes = True

class PayrollAdjustmentBase(BaseModel):
    pass

class PayrollAdjustmentOut(PayrollAdjustmentBase):
    id: int
    class Config:
        from_attributes = True

class PayrollBatchBase(BaseModel):
    pass

class PayrollBatchOut(PayrollBatchBase):
    id: int
    class Config:
        from_attributes = True

class PayrollDeductionBase(BaseModel):
    pass

class PayrollDeductionOut(PayrollDeductionBase):
    id: int
    class Config:
        from_attributes = True

class PayrollItemBase(BaseModel):
    pass

class PayrollItemOut(PayrollItemBase):
    id: int
    class Config:
        from_attributes = True

class PayrollRunBase(BaseModel):
    pass

class PayrollRunOut(PayrollRunBase):
    id: int
    class Config:
        from_attributes = True

class PayslipBase(BaseModel):
    pass

class PayslipOut(PayslipBase):
    id: int
    class Config:
        from_attributes = True

class PolicyBase(BaseModel):
    pass

class PolicyOut(PolicyBase):
    id: int
    class Config:
        from_attributes = True

class PromotionRecommendationBase(BaseModel):
    pass

class PromotionRecommendationOut(PromotionRecommendationBase):
    id: int
    class Config:
        from_attributes = True

class RecognitionBase(BaseModel):
    pass

class RecognitionOut(RecognitionBase):
    id: int
    class Config:
        from_attributes = True

class ResumeExportBase(BaseModel):
    pass

class ResumeExportOut(ResumeExportBase):
    id: int
    class Config:
        from_attributes = True

class SalaryRevisionBase(BaseModel):
    pass

class SalaryRevisionOut(SalaryRevisionBase):
    id: int
    class Config:
        from_attributes = True

class SalaryStructureBase(BaseModel):
    pass

class SalaryStructureOut(SalaryStructureBase):
    id: int
    class Config:
        from_attributes = True

class SharkCompanyBase(BaseModel):
    pass

class SharkCompanyOut(SharkCompanyBase):
    id: int
    class Config:
        from_attributes = True

class SharkDealBase(BaseModel):
    pass

class SharkDealOut(SharkDealBase):
    id: int
    class Config:
        from_attributes = True

class SharkFounderBase(BaseModel):
    pass

class SharkFounderOut(SharkFounderBase):
    id: int
    class Config:
        from_attributes = True

class SharkKpiScoreBase(BaseModel):
    pass

class SharkKpiScoreOut(SharkKpiScoreBase):
    id: int
    class Config:
        from_attributes = True

class SharkPerformanceBase(BaseModel):
    pass

class SharkPerformanceOut(SharkPerformanceBase):
    id: int
    class Config:
        from_attributes = True

class SharkProcessAnalysisBase(BaseModel):
    pass

class SharkProcessAnalysisOut(SharkProcessAnalysisBase):
    id: int
    class Config:
        from_attributes = True

class ShiftBase(BaseModel):
    pass

class ShiftOut(ShiftBase):
    id: int
    class Config:
        from_attributes = True

class SkillCheckBase(BaseModel):
    pass

class SkillCheckOut(SkillCheckBase):
    id: int
    class Config:
        from_attributes = True

class SkillBase(BaseModel):
    pass

class SkillOut(SkillBase):
    id: int
    class Config:
        from_attributes = True

class SurveyBase(BaseModel):
    pass

class SurveyOut(SurveyBase):
    id: int
    class Config:
        from_attributes = True

class TrainingEnrollmentBase(BaseModel):
    pass

class TrainingEnrollmentOut(TrainingEnrollmentBase):
    id: int
    class Config:
        from_attributes = True

class TrainingFeedbackBase(BaseModel):
    pass

class TrainingFeedbackOut(TrainingFeedbackBase):
    id: int
    class Config:
        from_attributes = True

class TrainingProgramBase(BaseModel):
    pass

class TrainingProgramOut(TrainingProgramBase):
    id: int
    class Config:
        from_attributes = True

class WorkflowExecutionBase(BaseModel):
    pass

class WorkflowExecutionOut(WorkflowExecutionBase):
    id: int
    class Config:
        from_attributes = True


# Special response types
class CandidateImportError(BaseModel):
    line: int
    error: str


class CandidateImportResult(BaseModel):
    imported_count: int
    failed_count: int
    errors: list[CandidateImportError]


class SkillCheckItem(BaseModel):
    skill_name: str
    level: str

