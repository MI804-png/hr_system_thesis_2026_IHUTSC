from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Date, DateTime, Boolean, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from .db import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="employee", index=True)
    is_active = Column(Boolean, default=True)
    country = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="user", uselist=False)


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)

    employees = relationship("Employee", back_populates="department", foreign_keys="Employee.department_id")
    manager = relationship("Employee", foreign_keys=[manager_id])


class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, unique=True, nullable=False)
    level = Column(String, nullable=True)


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String, nullable=True)
    emergency_contact = Column(String, nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    position_id = Column(Integer, ForeignKey("positions.id"), nullable=True)
    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    status = Column(String, default="active")
    pay_type = Column(String, default="monthly")
    hourly_rate = Column(Float, default=0.0)
    start_date = Column(Date, nullable=True)
    probation_end_date = Column(Date, nullable=True)
    probation_status = Column(String, default="none")

    user = relationship("User", back_populates="employee")
    department = relationship("Department", back_populates="employees", foreign_keys=[department_id])
    manager = relationship("Employee", remote_side=[id])
    documents = relationship("Document", back_populates="employee")
    attendance = relationship("Attendance", back_populates="employee")
    leave_requests = relationship("LeaveRequest", back_populates="employee")
    performance_reviews = relationship("PerformanceReview", back_populates="employee")
    goals = relationship("Goal", back_populates="employee")
    trainings = relationship("TrainingEnrollment", back_populates="employee")
    skills = relationship("EmployeeSkill", back_populates="employee")
    certifications = relationship("Certification", back_populates="employee")
    leave_balances = relationship("LeaveBalance", back_populates="employee")
    salary_structures = relationship("SalaryStructure", back_populates="employee")
    salary_revisions = relationship("SalaryRevision", back_populates="employee")
    bonus_approvals = relationship("BonusApproval", back_populates="employee")
    learning_history = relationship("LearningHistory", back_populates="employee")


class CareerChangeRequest(Base):
    __tablename__ = "career_change_requests"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    target_department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    target_position_id = Column(Integer, ForeignKey("positions.id"), nullable=True)
    reason = Column(Text, nullable=True)
    status = Column(String, default="pending")
    requested_at = Column(DateTime, default=datetime.utcnow)
    reviewed_by = Column(String, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    name = Column(String, nullable=False)
    doc_type = Column(String, nullable=True)
    file_url = Column(String, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="documents")


class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    department = Column(String, nullable=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    description = Column(Text, nullable=True)
    location = Column(String, nullable=True)
    salary_min = Column(Float, default=0.0)
    salary_max = Column(Float, default=0.0)
    status = Column(String, default="open")
    posted_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"), nullable=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    resume_url = Column(String, nullable=True)
    parsed_resume = Column(Text, nullable=True)
    stage = Column(String, default="applied")
    created_at = Column(DateTime, default=datetime.utcnow)

    recommendations = relationship("CandidateRecommendation", back_populates="candidate")
    resume_exports = relationship("ResumeExport", back_populates="candidate")


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    interviewer = Column(String, nullable=True)
    scheduled_at = Column(DateTime, nullable=True)
    feedback = Column(Text, nullable=True)
    rating = Column(Integer, nullable=True)


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    offered_salary = Column(Float, nullable=True)
    status = Column(String, default="pending")
    offer_date = Column(Date, nullable=True)
    offer_letter_url = Column(String, nullable=True)
    approved_by = Column(String, nullable=True)


class CandidateRecommendation(Base):
    __tablename__ = "candidate_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    score = Column(Float, default=0.0)
    summary = Column(Text, nullable=True)
    recommended_by = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    candidate = relationship("Candidate", back_populates="recommendations")


class ResumeExport(Base):
    __tablename__ = "resume_exports"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    format = Column(String, default="pdf")
    file_url = Column(String, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)

    candidate = relationship("Candidate", back_populates="resume_exports")


class OnboardingTask(Base):
    __tablename__ = "onboarding_tasks"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    title = Column(String, nullable=False)
    due_date = Column(Date, nullable=True)
    completed = Column(Boolean, default=False)


class OffboardingTask(Base):
    __tablename__ = "offboarding_tasks"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    title = Column(String, nullable=False)
    due_date = Column(Date, nullable=True)
    completed = Column(Boolean, default=False)


class AssetReturn(Base):
    __tablename__ = "asset_returns"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    asset_name = Column(String, nullable=False)
    returned = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)


class Shift(Base):
    __tablename__ = "shifts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    start_time = Column(String, nullable=False)
    end_time = Column(String, nullable=False)


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    date = Column(Date, nullable=False)
    clock_in = Column(String, nullable=True)
    clock_out = Column(String, nullable=True)
    status = Column(String, default="present")
    overtime_hours = Column(Float, default=0.0)
    gps_latitude = Column(Float, nullable=True)
    gps_longitude = Column(Float, nullable=True)
    location_verified = Column(Boolean, default=False)

    employee = relationship("Employee", back_populates="attendance")


class AttendanceRule(Base):
    __tablename__ = "attendance_rules"

    id = Column(Integer, primary_key=True, index=True)
    late_threshold_minutes = Column(Integer, default=15)
    early_threshold_minutes = Column(Integer, default=15)
    overtime_rate = Column(Float, default=1.0)
    effective_from = Column(Date, nullable=True)


class Holiday(Base):
    __tablename__ = "holidays"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    date = Column(Date, nullable=False)
    type = Column(String, default="company")


class LeaveType(Base):
    __tablename__ = "leave_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    annual_quota = Column(Integer, default=0)
    carry_forward = Column(Boolean, default=False)


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(Text, nullable=True)
    status = Column(String, default="pending")
    approved_by = Column(String, nullable=True)

    employee = relationship("Employee", back_populates="leave_requests")


class LeaveBalance(Base):
    __tablename__ = "leave_balances"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"))
    balance = Column(Integer, default=0)

    employee = relationship("Employee", back_populates="leave_balances")


class PayrollRun(Base):
    __tablename__ = "payroll_runs"

    id = Column(Integer, primary_key=True, index=True)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    status = Column(String, default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)


class PayrollItem(Base):
    __tablename__ = "payroll_items"

    id = Column(Integer, primary_key=True, index=True)
    payroll_run_id = Column(Integer, ForeignKey("payroll_runs.id"))
    employee_id = Column(Integer, ForeignKey("employees.id"))
    basic_salary = Column(Float, default=0.0)
    allowances = Column(Float, default=0.0)
    deductions = Column(Float, default=0.0)
    net_pay = Column(Float, default=0.0)


class SalaryStructure(Base):
    __tablename__ = "salary_structures"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    basic_salary = Column(Float, default=0.0)
    allowances = Column(Float, default=0.0)
    deductions = Column(Float, default=0.0)
    tax_rate = Column(Float, default=0.0)
    social_insurance = Column(Float, default=0.0)
    effective_from = Column(Date, nullable=True)

    employee = relationship("Employee", back_populates="salary_structures")


class Payslip(Base):
    __tablename__ = "payslips"

    id = Column(Integer, primary_key=True, index=True)
    payroll_item_id = Column(Integer, ForeignKey("payroll_items.id"))
    file_url = Column(String, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)


class PayrollDeduction(Base):
    __tablename__ = "payroll_deductions"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    name = Column(String, nullable=False)
    formula = Column(String, nullable=False)
    calculated_amount = Column(Float, default=0.0)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    category = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    receipt_url = Column(String, nullable=True)
    status = Column(String, default="pending")
    submitted_at = Column(DateTime, default=datetime.utcnow)
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    reimbursed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)


class PerformanceReview(Base):
    __tablename__ = "performance_reviews"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    period = Column(String, nullable=False)
    manager_feedback = Column(Text, nullable=True)
    self_feedback = Column(Text, nullable=True)
    rating = Column(Integer, nullable=True)
    goal_progress = Column(Integer, default=0)
    overall_score = Column(Float, default=0.0)

    employee = relationship("Employee", back_populates="performance_reviews")


class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    progress = Column(Integer, default=0)

    employee = relationship("Employee", back_populates="goals")


class PromotionRecommendation(Base):
    __tablename__ = "promotion_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    recommended_title = Column(String, nullable=True)
    justification = Column(Text, nullable=True)
    status = Column(String, default="pending")
    approved_by = Column(String, nullable=True)


class TrainingProgram(Base):
    __tablename__ = "training_programs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)


class TrainingFeedback(Base):
    __tablename__ = "training_feedback"

    id = Column(Integer, primary_key=True, index=True)
    training_program_id = Column(Integer, ForeignKey("training_programs.id"))
    employee_id = Column(Integer, ForeignKey("employees.id"))
    rating = Column(Integer, nullable=True)
    comments = Column(Text, nullable=True)


class TrainingEnrollment(Base):
    __tablename__ = "training_enrollments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    training_program_id = Column(Integer, ForeignKey("training_programs.id"))
    completed = Column(Boolean, default=False)
    completed_at = Column(Date, nullable=True)

    employee = relationship("Employee", back_populates="trainings")


class LearningHistory(Base):
    __tablename__ = "learning_history"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    training_program_id = Column(Integer, ForeignKey("training_programs.id"))
    status = Column(String, default="in_progress")
    completed_at = Column(Date, nullable=True)

    employee = relationship("Employee", back_populates="learning_history")


class Benefit(Base):
    __tablename__ = "benefits"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)


class BonusApproval(Base):
    __tablename__ = "bonus_approvals"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    amount = Column(Float, default=0.0)
    reason = Column(Text, nullable=True)
    status = Column(String, default="pending")
    approved_by = Column(String, nullable=True)

    employee = relationship("Employee", back_populates="bonus_approvals")


class SalaryRevision(Base):
    __tablename__ = "salary_revisions"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    previous_salary = Column(Float, default=0.0)
    new_salary = Column(Float, default=0.0)
    effective_date = Column(Date, nullable=True)
    status = Column(String, default="pending")
    approved_by = Column(String, nullable=True)

    employee = relationship("Employee", back_populates="salary_revisions")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)


class EmployeeSkill(Base):
    __tablename__ = "employee_skills"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    skill_id = Column(Integer, ForeignKey("skills.id"))
    level = Column(String, nullable=True)
    rating = Column(Integer, nullable=True)
    assessed_at = Column(Date, nullable=True)
    assessed_by = Column(String, nullable=True)

    employee = relationship("Employee", back_populates="skills")


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=True)
    published_at = Column(DateTime, default=datetime.utcnow)


class Acknowledgment(Base):
    __tablename__ = "acknowledgments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    policy_id = Column(Integer, ForeignKey("policies.id"))
    acknowledged_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String, nullable=False)
    action = Column(String, nullable=False)
    entity = Column(String, nullable=False)
    entity_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(Integer, primary_key=True, index=True)
    resource_type = Column(String, nullable=False)
    action = Column(String, nullable=False)
    resource_id = Column(Integer, nullable=True)
    payload = Column(Text, nullable=True)
    status = Column(String, default="pending")
    requested_by = Column(String, nullable=False)
    requested_at = Column(DateTime, default=datetime.utcnow)
    reviewed_by = Column(String, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)


class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    name = Column(String, nullable=False)
    issuer = Column(String, nullable=True)
    issued_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)
    file_url = Column(String, nullable=True)

    employee = relationship("Employee", back_populates="certifications")


class ExitInterview(Base):
    __tablename__ = "exit_interviews"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    interview_date = Column(Date, nullable=True)
    summary = Column(Text, nullable=True)


class FinalSettlement(Base):
    __tablename__ = "final_settlements"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    amount = Column(Float, default=0.0)
    status = Column(String, default="pending")
    approved_by = Column(String, nullable=True)


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)


class RolePermission(Base):
    __tablename__ = "role_permissions"

    id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.id"))
    permission_id = Column(Integer, ForeignKey("permissions.id"))


class SharkCompany(Base):
    __tablename__ = "st_companies"

    company_id = Column(String, primary_key=True, index=True)
    company_name = Column(String, nullable=False)
    industry = Column(String, nullable=False)
    business_model = Column(String, nullable=False)
    country = Column(String, nullable=False)
    founded_year = Column(Integer, nullable=True)
    stage_at_pitch = Column(String, nullable=True)

    founders = relationship("SharkFounder", back_populates="company")
    deal = relationship("SharkDeal", back_populates="company", uselist=False)
    performance = relationship("SharkPerformance", back_populates="company", uselist=False)
    process_analysis = relationship("SharkProcessAnalysis", back_populates="company", uselist=False)
    kpi_scores = relationship("SharkKpiScore", back_populates="company", uselist=False)


class SharkFounder(Base):
    __tablename__ = "st_founders"

    founder_id = Column(String, primary_key=True, index=True)
    company_id = Column(String, ForeignKey("st_companies.company_id"), index=True)
    name = Column(String, nullable=False)
    role = Column(String, nullable=True)
    background = Column(String, nullable=True)
    leadership_style = Column(String, nullable=True)
    equity_percent = Column(Float, nullable=True)

    company = relationship("SharkCompany", back_populates="founders")


class SharkDeal(Base):
    __tablename__ = "st_deals"

    deal_id = Column(String, primary_key=True, index=True)
    company_id = Column(String, ForeignKey("st_companies.company_id"), index=True, unique=True)
    season = Column(Integer, nullable=True)
    episode = Column(Integer, nullable=True)
    asked_amount = Column(Float, default=0.0)
    asked_equity = Column(Float, default=0.0)
    valuation = Column(Float, default=0.0)
    deal_made = Column(Boolean, default=False)
    final_amount = Column(Float, default=0.0)
    final_equity = Column(Float, default=0.0)
    sharks_involved = Column(Text, nullable=True)

    company = relationship("SharkCompany", back_populates="deal")


class SharkPerformance(Base):
    __tablename__ = "st_performance"

    performance_id = Column(String, primary_key=True, index=True)
    company_id = Column(String, ForeignKey("st_companies.company_id"), index=True, unique=True)
    revenue_before = Column(Float, default=0.0)
    revenue_after = Column(Float, default=0.0)
    growth_rate = Column(Float, default=0.0)
    profitability_status = Column(String, nullable=True)
    exit_status = Column(String, nullable=True)

    company = relationship("SharkCompany", back_populates="performance")


class SharkProcessAnalysis(Base):
    __tablename__ = "st_process_analysis"

    analysis_id = Column(String, primary_key=True, index=True)
    company_id = Column(String, ForeignKey("st_companies.company_id"), index=True, unique=True)
    decision_speed = Column(String, nullable=True)
    risk_tolerance = Column(String, nullable=True)
    operational_maturity = Column(String, nullable=True)
    scalability_readiness = Column(String, nullable=True)
    primary_risk = Column(String, nullable=True)

    company = relationship("SharkCompany", back_populates="process_analysis")


class SharkKpiScore(Base):
    __tablename__ = "st_kpi_scores"

    company_id = Column(String, ForeignKey("st_companies.company_id"), primary_key=True)
    leadership_readiness_score = Column(Float, default=0.0)
    scaling_risk_score = Column(Float, default=0.0)
    deal_quality_score = Column(Float, default=0.0)
    overall_health_score = Column(Float, default=0.0)

    company = relationship("SharkCompany", back_populates="kpi_scores")


# ============================================================================
# NEW ENTERPRISE FEATURES
# ============================================================================

# 1. Workflow Automation Engine
class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    trigger_type = Column(String, nullable=False)  # leave_request, expense_claim, attendance, etc.
    trigger_condition = Column(Text, nullable=True)  # JSON condition
    actions = Column(Text, nullable=True)  # JSON actions list
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String, nullable=True)


class WorkflowExecution(Base):
    __tablename__ = "workflow_executions"

    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    entity_type = Column(String, nullable=False)
    entity_id = Column(Integer, nullable=False)
    status = Column(String, default="pending")  # pending, completed, failed
    executed_at = Column(DateTime, default=datetime.utcnow)
    result = Column(Text, nullable=True)


# 2. Notifications & Communication
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String, default="info")  # info, warning, success, error
    is_read = Column(Boolean, default=False)
    action_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Announcement(Base):
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    priority = Column(String, default="normal")  # low, normal, high, urgent
    target_audience = Column(String, default="all")  # all, managers, employees, department_id
    published_by = Column(String, nullable=True)
    published_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)


# 3. Digital Signatures
class Signature(Base):
    __tablename__ = "signatures"

    id = Column(Integer, primary_key=True, index=True)
    document_type = Column(String, nullable=False)  # contract, policy, offer_letter, etc.
    document_id = Column(Integer, nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    signature_data = Column(Text, nullable=True)  # Base64 signature image or hash
    ip_address = Column(String, nullable=True)
    device_info = Column(String, nullable=True)
    signed_at = Column(DateTime, default=datetime.utcnow)
    verified = Column(Boolean, default=False)


# 4. Integration Marketplace
class Integration(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # QuickBooks, Slack, etc.
    type = Column(String, nullable=False)  # accounting, communication, biometric, etc.
    api_key = Column(String, nullable=True)
    api_secret = Column(String, nullable=True)
    config = Column(Text, nullable=True)  # JSON configuration
    is_active = Column(Boolean, default=False)
    last_sync = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# 5. Multi-Tenant SaaS
class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    subdomain = Column(String, unique=True, nullable=True)
    logo_url = Column(String, nullable=True)
    primary_color = Column(String, default="#0f4c9a")
    subscription_plan = Column(String, default="basic")  # basic, pro, enterprise
    subscription_status = Column(String, default="active")  # active, suspended, cancelled
    max_employees = Column(Integer, default=25)
    features = Column(Text, nullable=True)  # JSON feature flags
    created_at = Column(DateTime, default=datetime.utcnow)
    billing_contact = Column(String, nullable=True)


# 6. Advanced Permissions
class CustomRole(Base):
    __tablename__ = "custom_roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    permissions = Column(Text, nullable=True)  # JSON permissions array
    field_permissions = Column(Text, nullable=True)  # JSON field-level permissions
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    country = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# 7. Enhanced Audit Logging
class EnhancedAuditLog(Base):
    __tablename__ = "enhanced_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)  # create, update, delete, approve, etc.
    entity_type = Column(String, nullable=False)  # employee, payroll, leave, etc.
    entity_id = Column(Integer, nullable=False)
    old_value = Column(Text, nullable=True)  # JSON old state
    new_value = Column(Text, nullable=True)  # JSON new state
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    reason = Column(Text, nullable=True)


# 8. Employee Engagement
class Survey(Base):
    __tablename__ = "surveys"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    type = Column(String, default="satisfaction")  # satisfaction, pulse, feedback, exit
    questions = Column(Text, nullable=True)  # JSON questions array
    is_anonymous = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)


class SurveyResponse(Base):
    __tablename__ = "survey_responses"

    id = Column(Integer, primary_key=True, index=True)
    survey_id = Column(Integer, ForeignKey("surveys.id"))
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    responses = Column(Text, nullable=True)  # JSON responses
    submitted_at = Column(DateTime, default=datetime.utcnow)


class Recognition(Base):
    __tablename__ = "recognitions"

    id = Column(Integer, primary_key=True, index=True)
    from_employee_id = Column(Integer, ForeignKey("employees.id"))
    to_employee_id = Column(Integer, ForeignKey("employees.id"))
    type = Column(String, default="peer")  # peer, manager, award
    category = Column(String, nullable=True)  # teamwork, innovation, excellence, etc.
    message = Column(Text, nullable=False)
    points = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


# 9. Advanced Payroll Features
class PayrollBatch(Base):
    __tablename__ = "payroll_batches"

    id = Column(Integer, primary_key=True, index=True)
    batch_name = Column(String, nullable=False)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    status = Column(String, default="draft")  # draft, preview, approved, locked, paid
    total_employees = Column(Integer, default=0)
    total_gross = Column(Float, default=0.0)
    total_net = Column(Float, default=0.0)
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    locked_at = Column(DateTime, nullable=True)
    bank_file_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class PayrollAdjustment(Base):
    __tablename__ = "payroll_adjustments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    payroll_item_id = Column(Integer, ForeignKey("payroll_items.id"), nullable=True)
    adjustment_type = Column(String, nullable=False)  # retroactive, correction, bonus, etc.
    amount = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    effective_date = Column(Date, nullable=False)
    approved_by = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# 10. AI/ML Predictions
class PredictionModel(Base):
    __tablename__ = "prediction_models"

    id = Column(Integer, primary_key=True, index=True)
    model_type = Column(String, nullable=False)  # attrition, salary_anomaly, overtime_abuse, etc.
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    prediction_score = Column(Float, nullable=False)
    confidence = Column(Float, default=0.0)
    factors = Column(Text, nullable=True)  # JSON contributing factors
    recommendation = Column(Text, nullable=True)
    predicted_at = Column(DateTime, default=datetime.utcnow)
    is_actioned = Column(Boolean, default=False)


# 11. Intelligent Hiring & Workforce Planning
class HiringRequisition(Base):
    __tablename__ = "hiring_requisitions"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, default=1)
    department = Column(String, nullable=False)
    position_title = Column(String, nullable=False)
    seniority_level = Column(String, nullable=False)  # junior, mid, senior, lead, principal
    required_skills = Column(Text, nullable=False)  # JSON array
    nice_to_have_skills = Column(Text, nullable=True)  # JSON array
    headcount_needed = Column(Integer, default=1)
    priority = Column(String, default="medium")  # low, medium, high, urgent
    reason = Column(String, nullable=False)  # workload, skills_gap, replacement, growth
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    urgency_score = Column(Float, default=0.0)  # AI-calculated urgency
    status = Column(String, default="draft")  # draft, approved, posted, filled, cancelled
    auto_generated = Column(Boolean, default=False)  # true if AI-generated
    analytics_data = Column(Text, nullable=True)  # JSON with supporting analytics
    job_description = Column(Text, nullable=True)  # auto-generated JD
    created_at = Column(DateTime, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
    filled_at = Column(DateTime, nullable=True)


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analysis"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, default=1)
    department = Column(String, nullable=False)
    skill_name = Column(String, nullable=False)
    current_capacity = Column(Integer, default=0)  # number of employees with skill
    required_capacity = Column(Integer, nullable=False)  # needed for projects
    gap_severity = Column(String, default="medium")  # low, medium, high, critical
    impact_on_business = Column(Text, nullable=True)
    recommended_hires = Column(Integer, default=0)  # AI recommendation
    recommended_training = Column(Integer, default=0)  # existing employees to train
    analyzed_at = Column(DateTime, default=datetime.utcnow)


class WorkloadMetrics(Base):
    __tablename__ = "workload_metrics"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True, default=1)
    department = Column(String, nullable=False)
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    employee_count = Column(Integer, nullable=False)
    avg_overtime_hours = Column(Float, default=0.0)
    project_count = Column(Integer, default=0)
    overdue_tasks = Column(Integer, default=0)
    capacity_utilization = Column(Float, default=0.0)  # percentage 0-100+
    burnout_risk_score = Column(Float, default=0.0)  # 0-10 scale
    recommended_hires = Column(Integer, default=0)  # AI recommendation
    analysis_period = Column(String, nullable=False)  # e.g., "2024-01"
    created_at = Column(DateTime, default=datetime.utcnow)


# ============================================================================
# ENTERPRISE FOUNDATION EXTENSIONS
# ============================================================================

# Global Compliance Infrastructure
class ComplianceRuleVersion(Base):
    __tablename__ = "compliance_rule_versions"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, nullable=False)
    rule_type = Column(String, nullable=False)
    version = Column(String, nullable=False)
    effective_from = Column(Date, nullable=True)
    effective_to = Column(Date, nullable=True)
    payload = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ComplianceUpdate(Base):
    __tablename__ = "compliance_updates"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, nullable=False)
    title = Column(String, nullable=False)
    summary = Column(Text, nullable=True)
    effective_date = Column(Date, nullable=True)
    source_url = Column(String, nullable=True)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)


class ComplianceDisclaimer(Base):
    __tablename__ = "compliance_disclaimers"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, nullable=False)
    text = Column(Text, nullable=False)
    version = Column(String, nullable=False)
    effective_from = Column(Date, nullable=True)
    effective_to = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Localization
class LocalizationSetting(Base):
    __tablename__ = "localization_settings"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, nullable=False)
    language_code = Column(String, nullable=False)
    timezone = Column(String, nullable=False)
    date_format = Column(String, nullable=True)
    number_format = Column(String, nullable=True)
    currency_code = Column(String, nullable=True)
    currency_rounding = Column(String, nullable=True)
    holiday_provider = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Enterprise Data Governance
class DataRetentionPolicy(Base):
    __tablename__ = "data_retention_policies"

    id = Column(Integer, primary_key=True, index=True)
    country = Column(String, nullable=False)
    data_domain = Column(String, nullable=False)
    retention_days = Column(Integer, default=0)
    purge_action = Column(String, default="delete")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DataPurgeRule(Base):
    __tablename__ = "data_purge_rules"

    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("data_retention_policies.id"))
    schedule = Column(String, default="monthly")
    last_run_at = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)


class DataAnonymizationJob(Base):
    __tablename__ = "data_anonymization_jobs"

    id = Column(Integer, primary_key=True, index=True)
    target_type = Column(String, nullable=False)
    target_id = Column(Integer, nullable=True)
    status = Column(String, default="queued")
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)


class DataClassificationTag(Base):
    __tablename__ = "data_classification_tags"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String, nullable=False)
    entity_id = Column(Integer, nullable=True)
    classification = Column(String, nullable=False)
    pii_fields = Column(Text, nullable=True)
    tagged_at = Column(DateTime, default=datetime.utcnow)
    tagged_by = Column(String, nullable=True)


class DataAccessLog(Base):
    __tablename__ = "data_access_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String, nullable=False)
    action = Column(String, nullable=False)
    entity_type = Column(String, nullable=False)
    entity_id = Column(Integer, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    accessed_at = Column(DateTime, default=datetime.utcnow)


# Scalability & Performance
class ScalabilityConfig(Base):
    __tablename__ = "scalability_configs"

    id = Column(Integer, primary_key=True, index=True)
    queue_backend = Column(String, nullable=True)
    event_bus = Column(String, nullable=True)
    cache_backend = Column(String, nullable=True)
    read_replica_enabled = Column(Boolean, default=False)
    horizontal_scaling_strategy = Column(String, nullable=True)
    rate_limit_per_tenant = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class RateLimitPolicy(Base):
    __tablename__ = "rate_limit_policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    scope = Column(String, default="tenant")
    requests_per_minute = Column(Integer, default=0)
    burst_limit = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Enterprise Security Hardening
class SsoProvider(Base):
    __tablename__ = "sso_providers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    provider_type = Column(String, nullable=False)
    client_id = Column(String, nullable=True)
    client_secret = Column(String, nullable=True)
    issuer_url = Column(String, nullable=True)
    metadata_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ScimProvisioning(Base):
    __tablename__ = "scim_provisioning"

    id = Column(Integer, primary_key=True, index=True)
    provider_name = Column(String, nullable=False)
    base_url = Column(String, nullable=True)
    token = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class MfaPolicy(Base):
    __tablename__ = "mfa_policies"

    id = Column(Integer, primary_key=True, index=True)
    mode = Column(String, default="optional")
    allowed_methods = Column(Text, nullable=True)
    required_for_roles = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class IpAllowlist(Base):
    __tablename__ = "ip_allowlist"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    cidr = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DeviceTrustPolicy(Base):
    __tablename__ = "device_trust_policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    min_os_version = Column(String, nullable=True)
    require_managed = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class EncryptionKey(Base):
    __tablename__ = "encryption_keys"

    id = Column(Integer, primary_key=True, index=True)
    key_alias = Column(String, nullable=False)
    algorithm = Column(String, default="AES-256")
    rotated_at = Column(DateTime, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)


# Advanced Organizational Modeling
class CostCenter(Base):
    __tablename__ = "cost_centers"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    parent_id = Column(Integer, ForeignKey("cost_centers.id"), nullable=True)


class BusinessUnit(Base):
    __tablename__ = "business_units"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    region = Column(String, nullable=True)


class LegalEntity(Base):
    __tablename__ = "legal_entities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    country = Column(String, nullable=False)
    registration_number = Column(String, nullable=True)
    tax_id = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)


class OrgMatrixLink(Base):
    __tablename__ = "org_matrix_links"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    manager_id = Column(Integer, ForeignKey("employees.id"))
    relationship_type = Column(String, default="secondary")
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)


class SharedService(Base):
    __tablename__ = "shared_services"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    service_owner = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)


# Compensation & Equity Management
class EquityPlan(Base):
    __tablename__ = "equity_plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    total_shares = Column(Float, default=0.0)
    currency = Column(String, default="USD")
    created_at = Column(DateTime, default=datetime.utcnow)


class VestingSchedule(Base):
    __tablename__ = "vesting_schedules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    cliff_months = Column(Integer, default=0)
    vest_months = Column(Integer, default=48)
    schedule_type = Column(String, default="monthly")


class EquityGrant(Base):
    __tablename__ = "equity_grants"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    plan_id = Column(Integer, ForeignKey("equity_plans.id"))
    shares_granted = Column(Float, default=0.0)
    grant_date = Column(Date, nullable=True)
    status = Column(String, default="active")
    vesting_schedule_id = Column(Integer, ForeignKey("vesting_schedules.id"), nullable=True)


class StockOptionGrant(Base):
    __tablename__ = "stock_option_grants"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    grant_price = Column(Float, default=0.0)
    shares = Column(Float, default=0.0)
    grant_date = Column(Date, nullable=True)
    expiration_date = Column(Date, nullable=True)
    status = Column(String, default="active")


class CapTableEntry(Base):
    __tablename__ = "cap_table_entries"

    id = Column(Integer, primary_key=True, index=True)
    entity_name = Column(String, nullable=False)
    ownership_percent = Column(Float, default=0.0)
    shares = Column(Float, default=0.0)
    class_name = Column(String, nullable=True)


class LtipPlan(Base):
    __tablename__ = "ltip_plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    metrics = Column(Text, nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    status = Column(String, default="active")


# Advanced Workforce Planning
class HeadcountForecast(Base):
    __tablename__ = "headcount_forecasts"

    id = Column(Integer, primary_key=True, index=True)
    department = Column(String, nullable=False)
    period = Column(String, nullable=False)
    budgeted_headcount = Column(Integer, default=0)
    actual_headcount = Column(Integer, default=0)
    variance = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class WorkforceScenario(Base):
    __tablename__ = "workforce_scenarios"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    assumptions = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class WorkforceCostSimulation(Base):
    __tablename__ = "workforce_cost_simulations"

    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("workforce_scenarios.id"))
    department = Column(String, nullable=False)
    total_cost = Column(Float, default=0.0)
    currency = Column(String, default="USD")
    results = Column(Text, nullable=True)


class DepartmentBudget(Base):
    __tablename__ = "department_budgets"

    id = Column(Integer, primary_key=True, index=True)
    department = Column(String, nullable=False)
    period = Column(String, nullable=False)
    budget_amount = Column(Float, default=0.0)
    actual_amount = Column(Float, default=0.0)
    variance = Column(Float, default=0.0)
    currency = Column(String, default="USD")


# Document & Template Engine
class DocumentTemplate(Base):
    __tablename__ = "document_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    doc_type = Column(String, nullable=False)
    country = Column(String, nullable=True)
    version = Column(String, default="v1")
    content = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class TemplateVariable(Base):
    __tablename__ = "template_variables"

    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(Integer, ForeignKey("document_templates.id"))
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)


class DocumentGenerationRequest(Base):
    __tablename__ = "document_generation_requests"

    id = Column(Integer, primary_key=True, index=True)
    template_id = Column(Integer, ForeignKey("document_templates.id"))
    payload = Column(Text, nullable=True)
    status = Column(String, default="pending")
    file_url = Column(String, nullable=True)
    requested_by = Column(String, nullable=True)
    generated_at = Column(DateTime, nullable=True)


# Marketplace & Ecosystem
class MarketplacePlugin(Base):
    __tablename__ = "marketplace_plugins"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=True)
    version = Column(String, nullable=True)
    provider = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class DeveloperApp(Base):
    __tablename__ = "developer_apps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    owner_email = Column(String, nullable=True)
    api_key = Column(String, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)


class WebhookSubscription(Base):
    __tablename__ = "webhook_subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, nullable=False)
    target_url = Column(String, nullable=False)
    secret = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ApiRatePolicy(Base):
    __tablename__ = "api_rate_policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    requests_per_minute = Column(Integer, default=0)
    burst_limit = Column(Integer, default=0)
    scope = Column(String, default="tenant")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
