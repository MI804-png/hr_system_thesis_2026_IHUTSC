from datetime import date, datetime
from sqlalchemy.orm import Session
from . import models
from .security import hash_password


def seed_db(db: Session) -> None:
    admin = db.query(models.User).filter(models.User.email == "admin@company.com").first()
    if not admin:
        admin = models.User(
            email="admin@company.com",
            hashed_password=hash_password("Admin@123"),
            role="admin",
            is_active=True,
        )
        db.add(admin)

    if db.query(models.Role).count() == 0:
        db.add(models.Role(name="admin", description="System administrator"))
        db.add(models.Role(name="manager", description="Manager"))
        db.add(models.Role(name="employee", description="Employee"))

    permissions = []
    modules = [
        "employees",
        "recruitment",
        "expenses",
        "payroll",
        "attendance",
        "leave",
        "onboarding",
        "offboarding",
        "performance",
        "training",
        "benefits",
        "compliance",
    ]
    for module in modules:
        permissions.extend([
            f"{module}.view",
            f"{module}.edit",
            f"{module}.delete",
        ])
    permissions.extend([
        "reports.view",
        "analytics.view",
        "intelligence.view",
        "intelligence.edit",
        "security.manage",
        "backup.view",
        "backup.edit",
        "expenses.approve",
        "expenses.reimburse",
    ])

    for name in permissions:
        existing = db.query(models.Permission).filter(models.Permission.name == name).first()
        if not existing:
            db.add(models.Permission(name=name, description=name))

    manager = db.query(models.User).filter(models.User.email == "manager@company.com").first()
    if not manager:
        db.add(models.User(
            email="manager@company.com",
            hashed_password=hash_password("Manager@123"),
            role="manager",
            is_active=True,
        ))

    employee = db.query(models.User).filter(models.User.email == "employee@company.com").first()
    if not employee:
        db.add(models.User(
            email="employee@company.com",
            hashed_password=hash_password("Employee@123"),
            role="employee",
            is_active=True,
        ))

    if db.query(models.Department).count() == 0:
        db.add(models.Department(name="HR"))
        db.add(models.Department(name="Engineering"))
        db.add(models.Department(name="Finance"))

    if db.query(models.Position).count() == 0:
        db.add(models.Position(title="HR Manager", level="Manager"))
        db.add(models.Position(title="Software Engineer", level="Mid"))
        db.add(models.Position(title="Accountant", level="Mid"))

    existing_company = db.query(models.Company).filter(
        models.Company.subdomain == "default"
    ).first()
    if not existing_company:
        db.add(models.Company(
            name="Default Corp",
            subdomain="default",
            subscription_plan="enterprise",
            max_employees=500,
        ))

    if db.query(models.Employee).count() == 0:
        hr_department = db.query(models.Department).filter(models.Department.name == "HR").first()
        eng_department = db.query(models.Department).filter(models.Department.name == "Engineering").first()
        hr_position = db.query(models.Position).filter(models.Position.title == "HR Manager").first()
        eng_position = db.query(models.Position).filter(models.Position.title == "Software Engineer").first()
        manager_user = db.query(models.User).filter(models.User.email == "manager@company.com").first()
        employee_user = db.query(models.User).filter(models.User.email == "employee@company.com").first()

        if admin:
            db.add(models.Employee(
                user_id=admin.id,
                first_name="Admin",
                last_name="User",
                email=admin.email,
                department_id=hr_department.id if hr_department else None,
                position_id=hr_position.id if hr_position else None,
            ))

        manager_employee = None
        if manager_user:
            manager_employee = models.Employee(
                user_id=manager_user.id,
                first_name="Maya",
                last_name="Manager",
                email=manager_user.email,
                department_id=eng_department.id if eng_department else None,
                position_id=eng_position.id if eng_position else None,
            )
            db.add(manager_employee)

        employee_employee = None
        if employee_user:
            employee_employee = models.Employee(
                user_id=employee_user.id,
                first_name="Evan",
                last_name="Employee",
                email=employee_user.email,
                department_id=eng_department.id if eng_department else None,
                position_id=eng_position.id if eng_position else None,
            )
            db.add(employee_employee)

        db.flush()
        if manager_employee and employee_employee:
            employee_employee.manager_id = manager_employee.id

    db.flush()

    manager_emp = db.query(models.Employee).filter(models.Employee.email == "manager@company.com").first()
    employee_emp = db.query(models.Employee).filter(models.Employee.email == "employee@company.com").first()

    if manager_emp and employee_emp:
        if db.query(models.LeaveType).count() == 0:
            db.add(models.LeaveType(name="Annual Leave", annual_quota=20, carry_forward=True))

        leave_type = db.query(models.LeaveType).first()
        if leave_type and db.query(models.LeaveRequest).count() == 0:
            db.add(models.LeaveRequest(
                employee_id=employee_emp.id,
                leave_type_id=leave_type.id,
                start_date=date(2024, 1, 10),
                end_date=date(2024, 1, 12),
                reason="Personal",
                status="approved",
                approved_by="manager@company.com",
            ))

        if db.query(models.Attendance).count() == 0:
            db.add_all([
                models.Attendance(
                    employee_id=employee_emp.id,
                    date=date(2024, 1, 15),
                    status="present",
                    overtime_hours=2.0,
                    location_verified=True,
                ),
                models.Attendance(
                    employee_id=manager_emp.id,
                    date=date(2024, 1, 15),
                    status="present",
                    overtime_hours=1.0,
                    location_verified=True,
                ),
            ])

        if db.query(models.PayrollRun).count() == 0:
            payroll_run = models.PayrollRun(
                period_start=date(2024, 1, 1),
                period_end=date(2024, 1, 31),
                status="paid",
            )
            db.add(payroll_run)
            db.flush()
            db.add_all([
                models.PayrollItem(
                    payroll_run_id=payroll_run.id,
                    employee_id=employee_emp.id,
                    basic_salary=4000.0,
                    allowances=300.0,
                    deductions=200.0,
                    net_pay=4100.0,
                ),
                models.PayrollItem(
                    payroll_run_id=payroll_run.id,
                    employee_id=manager_emp.id,
                    basic_salary=6500.0,
                    allowances=600.0,
                    deductions=350.0,
                    net_pay=6750.0,
                ),
            ])

        if db.query(models.SalaryStructure).count() == 0:
            db.add_all([
                models.SalaryStructure(
                    employee_id=employee_emp.id,
                    basic_salary=4000.0,
                    allowances=300.0,
                    deductions=200.0,
                    tax_rate=0.18,
                    social_insurance=0.08,
                    effective_from=date(2024, 1, 1),
                ),
                models.SalaryStructure(
                    employee_id=manager_emp.id,
                    basic_salary=6500.0,
                    allowances=600.0,
                    deductions=350.0,
                    tax_rate=0.2,
                    social_insurance=0.09,
                    effective_from=date(2024, 1, 1),
                ),
            ])

        if db.query(models.PerformanceReview).count() == 0:
            db.add(models.PerformanceReview(
                employee_id=employee_emp.id,
                period="2024-H1",
                manager_feedback="Strong performance overall",
                rating=4,
                goal_progress=70,
                overall_score=4.2,
            ))

        if db.query(models.Goal).count() == 0:
            db.add(models.Goal(
                employee_id=employee_emp.id,
                title="Improve customer response time",
                description="Reduce average response time by 10%",
                progress=60,
            ))

        if db.query(models.Expense).count() == 0:
            db.add(models.Expense(
                employee_id=employee_emp.id,
                amount=125.0,
                currency="USD",
                category="Travel",
                description="Client visit travel",
                status="pending",
            ))

        if db.query(models.JobPosting).count() == 0:
            db.add(models.JobPosting(
                title="Backend Engineer",
                department="Engineering",
                description="Build and maintain APIs",
                location="Remote",
                salary_min=70000.0,
                salary_max=110000.0,
                status="open",
            ))
            db.flush()

        job_posting = db.query(models.JobPosting).first()
        if job_posting and db.query(models.Candidate).count() == 0:
            candidate = models.Candidate(
                job_posting_id=job_posting.id,
                first_name="Sam",
                last_name="Candidate",
                email="sam.candidate@example.com",
                stage="offer",
            )
            db.add(candidate)
            db.flush()
            db.add(models.Offer(
                candidate_id=candidate.id,
                offered_salary=90000.0,
                status="pending",
                offer_date=date(2024, 1, 20),
                approved_by="admin@company.com",
            ))

    role_map = {role.name: role for role in db.query(models.Role).all()}
    permission_map = {perm.name: perm for perm in db.query(models.Permission).all()}

    def ensure_role_permission(role_name: str, perm_name: str) -> None:
        role = role_map.get(role_name)
        perm = permission_map.get(perm_name)
        if not role or not perm:
            return
        exists = (
            db.query(models.RolePermission)
            .filter(
                models.RolePermission.role_id == role.id,
                models.RolePermission.permission_id == perm.id,
            )
            .first()
        )
        if not exists:
            db.add(models.RolePermission(role_id=role.id, permission_id=perm.id))

    for perm_name in permissions:
        ensure_role_permission("admin", perm_name)

    manager_perms = [
        "employees.view",
        "employees.edit",
        "recruitment.view",
        "recruitment.edit",
        "expenses.view",
        "expenses.edit",
        "expenses.approve",
        "payroll.view",
        "payroll.edit",
        "attendance.view",
        "attendance.edit",
        "leave.view",
        "leave.edit",
        "onboarding.view",
        "onboarding.edit",
        "offboarding.view",
        "offboarding.edit",
        "performance.view",
        "performance.edit",
        "training.view",
        "training.edit",
        "benefits.view",
        "compliance.view",
        "reports.view",
        "analytics.view",
        "intelligence.view",
    ]
    for perm_name in manager_perms:
        ensure_role_permission("manager", perm_name)

    employee_perms = [
        "employees.view",
        "leave.view",
        "leave.edit",
        "attendance.view",
        "performance.view",
        "training.view",
        "benefits.view",
        "compliance.view",
        "reports.view",
        "analytics.view",
        "intelligence.view",
        "expenses.view",
        "expenses.edit",
    ]
    for perm_name in employee_perms:
        ensure_role_permission("employee", perm_name)

    if db.query(models.SharkCompany).count() == 0:
        companies = [
            models.SharkCompany(company_id="C001", company_name="AquaPure", industry="Beverages", business_model="B2C", country="USA", founded_year=2019, stage_at_pitch="Growth"),
            models.SharkCompany(company_id="C002", company_name="SmartDesk", industry="Office Products", business_model="B2B", country="USA", founded_year=2020, stage_at_pitch="Early"),
            models.SharkCompany(company_id="C003", company_name="PetWellness", industry="Pet Care", business_model="B2C", country="Canada", founded_year=2018, stage_at_pitch="Growth"),
            models.SharkCompany(company_id="C004", company_name="GreenPack", industry="Packaging", business_model="B2B", country="UK", founded_year=2021, stage_at_pitch="Early"),
            models.SharkCompany(company_id="C005", company_name="FitnessAI", industry="HealthTech", business_model="SaaS", country="USA", founded_year=2022, stage_at_pitch="Idea"),
        ]
        db.add_all(companies)

        founders = [
            models.SharkFounder(founder_id="F001", company_id="C001", name="John Miller", role="CEO", background="Sales", leadership_style="Visionary", equity_percent=45),
            models.SharkFounder(founder_id="F002", company_id="C001", name="Sarah Lee", role="COO", background="Operations", leadership_style="Operational", equity_percent=35),
            models.SharkFounder(founder_id="F003", company_id="C002", name="Alex Brown", role="CEO", background="Engineering", leadership_style="Analytical", equity_percent=60),
            models.SharkFounder(founder_id="F004", company_id="C003", name="Maria Gomez", role="CEO", background="Marketing", leadership_style="Sales-driven", equity_percent=55),
            models.SharkFounder(founder_id="F005", company_id="C004", name="David Smith", role="CEO", background="Supply Chain", leadership_style="Operational", equity_percent=70),
            models.SharkFounder(founder_id="F006", company_id="C005", name="Emma Johnson", role="CEO", background="AI Research", leadership_style="Visionary", equity_percent=80),
        ]
        db.add_all(founders)

        deals = [
            models.SharkDeal(deal_id="D001", company_id="C001", season=10, episode=5, asked_amount=200000, asked_equity=10, valuation=2000000, deal_made=True, final_amount=200000, final_equity=15, sharks_involved="Shark A;Shark B"),
            models.SharkDeal(deal_id="D002", company_id="C002", season=11, episode=2, asked_amount=150000, asked_equity=15, valuation=1000000, deal_made=False, final_amount=0, final_equity=0, sharks_involved=""),
            models.SharkDeal(deal_id="D003", company_id="C003", season=9, episode=8, asked_amount=300000, asked_equity=20, valuation=1500000, deal_made=True, final_amount=300000, final_equity=25, sharks_involved="Shark C"),
            models.SharkDeal(deal_id="D004", company_id="C004", season=12, episode=4, asked_amount=250000, asked_equity=12, valuation=2083333, deal_made=True, final_amount=250000, final_equity=18, sharks_involved="Shark A"),
            models.SharkDeal(deal_id="D005", company_id="C005", season=13, episode=1, asked_amount=100000, asked_equity=10, valuation=1000000, deal_made=False, final_amount=0, final_equity=0, sharks_involved=""),
        ]
        db.add_all(deals)

        performance = [
            models.SharkPerformance(performance_id="P001", company_id="C001", revenue_before=500000, revenue_after=2000000, growth_rate=300, profitability_status="Profitable", exit_status="Active"),
            models.SharkPerformance(performance_id="P002", company_id="C002", revenue_before=100000, revenue_after=120000, growth_rate=20, profitability_status="Not Profitable", exit_status="Active"),
            models.SharkPerformance(performance_id="P003", company_id="C003", revenue_before=750000, revenue_after=3000000, growth_rate=300, profitability_status="Profitable", exit_status="Acquired"),
            models.SharkPerformance(performance_id="P004", company_id="C004", revenue_before=200000, revenue_after=900000, growth_rate=350, profitability_status="Not Profitable", exit_status="Active"),
            models.SharkPerformance(performance_id="P005", company_id="C005", revenue_before=0, revenue_after=50000, growth_rate=0, profitability_status="Not Profitable", exit_status="Active"),
        ]
        db.add_all(performance)

        analysis = [
            models.SharkProcessAnalysis(analysis_id="A001", company_id="C001", decision_speed="Fast", risk_tolerance="Medium", operational_maturity="High", scalability_readiness="High", primary_risk="Supply Chain"),
            models.SharkProcessAnalysis(analysis_id="A002", company_id="C002", decision_speed="Medium", risk_tolerance="Low", operational_maturity="Medium", scalability_readiness="Medium", primary_risk="Sales Execution"),
            models.SharkProcessAnalysis(analysis_id="A003", company_id="C003", decision_speed="Fast", risk_tolerance="High", operational_maturity="High", scalability_readiness="High", primary_risk="Founder Dependence"),
            models.SharkProcessAnalysis(analysis_id="A004", company_id="C004", decision_speed="Slow", risk_tolerance="Medium", operational_maturity="Low", scalability_readiness="Medium", primary_risk="Manufacturing Costs"),
            models.SharkProcessAnalysis(analysis_id="A005", company_id="C005", decision_speed="Fast", risk_tolerance="High", operational_maturity="Low", scalability_readiness="Low", primary_risk="Product Market Fit"),
        ]
        db.add_all(analysis)

        kpis = [
            models.SharkKpiScore(company_id="C001", leadership_readiness_score=85, scaling_risk_score=20, deal_quality_score=78, overall_health_score=82),
            models.SharkKpiScore(company_id="C002", leadership_readiness_score=60, scaling_risk_score=55, deal_quality_score=0, overall_health_score=58),
            models.SharkKpiScore(company_id="C003", leadership_readiness_score=90, scaling_risk_score=25, deal_quality_score=85, overall_health_score=88),
            models.SharkKpiScore(company_id="C004", leadership_readiness_score=65, scaling_risk_score=45, deal_quality_score=70, overall_health_score=67),
            models.SharkKpiScore(company_id="C005", leadership_readiness_score=40, scaling_risk_score=80, deal_quality_score=0, overall_health_score=42),
        ]
        db.add_all(kpis)

    # Enterprise foundation extensions
    if db.query(models.ComplianceRuleVersion).count() == 0:
        db.add(models.ComplianceRuleVersion(
            country="Hungary",
            rule_type="income_tax",
            version="2024.1",
            effective_from=date(2024, 1, 1),
            payload="{\"rate\":0.15}",
        ))

    if db.query(models.ComplianceUpdate).count() == 0:
        db.add(models.ComplianceUpdate(
            country="Hungary",
            title="2024 Income Tax Update",
            summary="Annual tax rate adjustment applied.",
            effective_date=date(2024, 1, 1),
            source_url="https://example.com/hungary-tax-2024",
            status="published",
        ))

    if db.query(models.ComplianceDisclaimer).count() == 0:
        db.add(models.ComplianceDisclaimer(
            country="Hungary",
            text="Payroll calculations are informational and require legal review.",
            version="v1",
            effective_from=date(2024, 1, 1),
        ))

    if db.query(models.LocalizationSetting).count() == 0:
        db.add(models.LocalizationSetting(
            country="Hungary",
            language_code="hu",
            timezone="Europe/Budapest",
            date_format="YYYY-MM-DD",
            number_format="1 234,56",
            currency_code="HUF",
            currency_rounding="0.01",
            holiday_provider="local",
        ))

    if db.query(models.DataRetentionPolicy).count() == 0:
        policy = models.DataRetentionPolicy(
            country="EU",
            data_domain="employee_records",
            retention_days=3650,
            purge_action="anonymize",
            is_active=True,
        )
        db.add(policy)
        db.flush()
        db.add(models.DataPurgeRule(policy_id=policy.id, schedule="monthly"))

    if db.query(models.DataAnonymizationJob).count() == 0:
        employee = db.query(models.Employee).first()
        db.add(models.DataAnonymizationJob(
            target_type="employee",
            target_id=employee.id if employee else None,
            status="queued",
        ))

    if db.query(models.DataClassificationTag).count() == 0:
        employee = db.query(models.Employee).first()
        db.add(models.DataClassificationTag(
            entity_type="employee",
            entity_id=employee.id if employee else None,
            classification="PII",
            pii_fields="email,phone",
            tagged_by="system",
        ))

    if db.query(models.DataAccessLog).count() == 0:
        employee = db.query(models.Employee).first()
        db.add(models.DataAccessLog(
            actor="admin@company.com",
            action="view",
            entity_type="employee",
            entity_id=employee.id if employee else None,
        ))

    if db.query(models.ScalabilityConfig).count() == 0:
        db.add(models.ScalabilityConfig(
            queue_backend="redis",
            event_bus="rabbitmq",
            cache_backend="redis",
            read_replica_enabled=False,
            horizontal_scaling_strategy="kubernetes",
            rate_limit_per_tenant=600,
        ))

    if db.query(models.RateLimitPolicy).count() == 0:
        db.add(models.RateLimitPolicy(
            name="default",
            scope="tenant",
            requests_per_minute=600,
            burst_limit=120,
            is_active=True,
        ))

    if db.query(models.SsoProvider).count() == 0:
        db.add(models.SsoProvider(
            name="Okta",
            provider_type="saml",
            issuer_url="https://example.okta.com",
            metadata_url="https://example.okta.com/app/metadata",
            is_active=True,
        ))

    if db.query(models.ScimProvisioning).count() == 0:
        db.add(models.ScimProvisioning(
            provider_name="Okta",
            base_url="https://example.okta.com/scim",
            token="demo-token",
            is_active=True,
        ))

    if db.query(models.MfaPolicy).count() == 0:
        db.add(models.MfaPolicy(
            mode="required",
            allowed_methods="totp,sms",
            required_for_roles="admin,manager",
            is_active=True,
        ))

    if db.query(models.IpAllowlist).count() == 0:
        db.add(models.IpAllowlist(
            name="HQ",
            cidr="192.168.0.0/16",
            description="Headquarters network",
            is_active=True,
        ))

    if db.query(models.DeviceTrustPolicy).count() == 0:
        db.add(models.DeviceTrustPolicy(
            name="Managed Devices",
            min_os_version="10.0",
            require_managed=True,
            is_active=True,
        ))

    if db.query(models.EncryptionKey).count() == 0:
        db.add(models.EncryptionKey(
            key_alias="primary",
            algorithm="AES-256",
            status="active",
        ))

    if db.query(models.CostCenter).count() == 0:
        db.add(models.CostCenter(code="CC-100", name="Corporate"))

    if db.query(models.BusinessUnit).count() == 0:
        db.add(models.BusinessUnit(name="Engineering", region="Global"))

    if db.query(models.LegalEntity).count() == 0:
        db.add(models.LegalEntity(name="Default Corp LLC", country="USA", registration_number="REG-001"))

    if db.query(models.OrgMatrixLink).count() == 0:
        employee = db.query(models.Employee).filter(models.Employee.email == "employee@company.com").first()
        manager_employee = db.query(models.Employee).filter(models.Employee.email == "manager@company.com").first()
        if employee and manager_employee:
            db.add(models.OrgMatrixLink(
                employee_id=employee.id,
                manager_id=manager_employee.id,
                relationship_type="secondary",
                start_date=date(2024, 1, 1),
            ))

    if db.query(models.SharedService).count() == 0:
        db.add(models.SharedService(name="HR Shared Services", service_owner="admin@company.com"))

    if db.query(models.EquityPlan).count() == 0:
        db.add(models.EquityPlan(name="Employee Stock Plan", total_shares=1000000, currency="USD"))

    if db.query(models.VestingSchedule).count() == 0:
        db.add(models.VestingSchedule(name="Standard 4Y", cliff_months=12, vest_months=48, schedule_type="monthly"))

    if db.query(models.EquityGrant).count() == 0:
        employee = db.query(models.Employee).filter(models.Employee.email == "employee@company.com").first()
        plan = db.query(models.EquityPlan).first()
        schedule = db.query(models.VestingSchedule).first()
        if employee and plan:
            db.add(models.EquityGrant(
                employee_id=employee.id,
                plan_id=plan.id,
                shares_granted=5000,
                grant_date=date(2024, 1, 15),
                vesting_schedule_id=schedule.id if schedule else None,
            ))

    if db.query(models.StockOptionGrant).count() == 0:
        employee = db.query(models.Employee).filter(models.Employee.email == "employee@company.com").first()
        if employee:
            db.add(models.StockOptionGrant(
                employee_id=employee.id,
                grant_price=1.25,
                shares=2000,
                grant_date=date(2024, 2, 1),
            ))

    if db.query(models.CapTableEntry).count() == 0:
        db.add(models.CapTableEntry(entity_name="Founders", ownership_percent=60.0, shares=600000, class_name="Common"))

    if db.query(models.LtipPlan).count() == 0:
        db.add(models.LtipPlan(name="Executive LTIP", metrics="Revenue growth", status="active"))

    if db.query(models.HeadcountForecast).count() == 0:
        db.add(models.HeadcountForecast(department="Engineering", period="2024-Q4", budgeted_headcount=50, actual_headcount=45, variance=-5))

    if db.query(models.WorkforceScenario).count() == 0:
        db.add(models.WorkforceScenario(name="Hiring Push", description="Add 10 engineers", assumptions="10 hires in Q2"))

    if db.query(models.WorkforceCostSimulation).count() == 0:
        scenario = db.query(models.WorkforceScenario).first()
        if scenario:
            db.add(models.WorkforceCostSimulation(
                scenario_id=scenario.id,
                department="Engineering",
                total_cost=1200000,
                currency="USD",
                results="{\"headcount\":10}",
            ))

    if db.query(models.DepartmentBudget).count() == 0:
        db.add(models.DepartmentBudget(department="Engineering", period="2024", budget_amount=2000000, actual_amount=1850000, variance=-150000))

    if db.query(models.DocumentTemplate).count() == 0:
        db.add(models.DocumentTemplate(
            name="Offer Letter",
            doc_type="offer_letter",
            country="USA",
            version="v1",
            content="Hello {{employee_name}}, welcome to {{company}}.",
        ))

    if db.query(models.TemplateVariable).count() == 0:
        template = db.query(models.DocumentTemplate).first()
        if template:
            db.add(models.TemplateVariable(template_id=template.id, name="employee_name", description="Employee full name"))

    if db.query(models.DocumentGenerationRequest).count() == 0:
        template = db.query(models.DocumentTemplate).first()
        if template:
            db.add(models.DocumentGenerationRequest(
                template_id=template.id,
                payload="{\"employee_name\":\"Evan Employee\",\"company\":\"Default Corp\"}",
                status="pending",
                requested_by="admin@company.com",
            ))

    if db.query(models.MarketplacePlugin).count() == 0:
        db.add(models.MarketplacePlugin(name="Time Tracker", category="productivity", version="1.0", provider="Acme"))

    if db.query(models.DeveloperApp).count() == 0:
        db.add(models.DeveloperApp(name="Acme Integrations", owner_email="dev@acme.com", api_key="dev-key"))

    if db.query(models.WebhookSubscription).count() == 0:
        db.add(models.WebhookSubscription(event_type="employee.created", target_url="https://example.com/webhook"))

    if db.query(models.ApiRatePolicy).count() == 0:
        db.add(models.ApiRatePolicy(name="default", requests_per_minute=600, burst_limit=120, scope="tenant"))

    db.commit()
