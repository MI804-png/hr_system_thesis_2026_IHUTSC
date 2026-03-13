from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import datetime, timedelta
import json
from .. import models, schemas, crud
from .deps import get_db, get_current_user, require_permission

router = APIRouter(
    prefix="/hiring-intelligence",
    tags=["Hiring Intelligence"],
)


@router.get("/recommendations", response_model=List[schemas.HiringRecommendationResponse])
def get_hiring_recommendations(
    department: str = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """
    AI-powered hiring recommendations based on:
    - Workload analysis (overtime, capacity utilization)
    - Skill gap analysis
    - Team size vs. project count
    - Burnout risk scores
    """
    recommendations = []
    
    # Query workload metrics
    query = db.query(models.WorkloadMetrics)
    if department:
        query = query.filter(models.WorkloadMetrics.department == department)
    
    workload_metrics = query.all()
    
    for metric in workload_metrics:
        # Calculate urgency score based on multiple factors
        urgency_score = 0.0
        
        # Factor 1: Capacity utilization (weight: 30%)
        if metric.capacity_utilization > 100:
            urgency_score += ((metric.capacity_utilization - 100) / 100) * 30
        
        # Factor 2: Burnout risk (weight: 25%)
        urgency_score += (metric.burnout_risk_score / 10) * 25
        
        # Factor 3: Overtime hours (weight: 20%)
        if metric.avg_overtime_hours > 10:
            urgency_score += (min(metric.avg_overtime_hours, 30) / 30) * 20
        
        # Factor 4: Overdue tasks (weight: 15%)
        if metric.overdue_tasks > 0:
            urgency_score += (min(metric.overdue_tasks, 20) / 20) * 15
        
        # Factor 5: Project load per employee (weight: 10%)
        projects_per_employee = metric.project_count / max(metric.employee_count, 1)
        if projects_per_employee > 3:
            urgency_score += (min(projects_per_employee, 10) / 10) * 10
        
        urgency_score = min(urgency_score, 100)  # Cap at 100
        
        # Only recommend if urgency is significant
        if urgency_score > 30 and metric.recommended_hires > 0:
            # Check for skill gaps in this department
            skill_gaps = db.query(models.SkillGapAnalysis).filter(
                models.SkillGapAnalysis.department == metric.department
            ).all()
            
            # Determine seniority needed based on team composition
            dept_obj = db.query(models.Department).filter(
                models.Department.name == metric.department
            ).first()
            
            existing_employees = 0
            if dept_obj:
                existing_employees = db.query(models.Employee).filter(
                    models.Employee.department_id == dept_obj.id
                ).count()
            
            # Default to mid-level if team is small, senior if team needs leadership
            seniority = "mid"
            if existing_employees < 3:
                seniority = "senior"  # Need experienced folks for small teams
            elif metric.capacity_utilization > 120:
                seniority = "senior"  # Critical need
            elif urgency_score < 50:
                seniority = "junior"  # Can afford to onboard
            
            # Generate job description
            job_description = generate_job_description(
                metric.department, 
                seniority,
                skill_gaps,
                metric
            )
            
            # Extract required skills from gaps
            required_skills = []
            nice_to_have = []
            for gap in skill_gaps:
                if gap.gap_severity in ["critical", "high"]:
                    required_skills.append(gap.skill_name)
                else:
                    nice_to_have.append(gap.skill_name)
            
            # If no skill gaps, use generic skills
            if not required_skills:
                required_skills = get_default_skills(metric.department, seniority)
            
            recommendations.append(schemas.HiringRecommendationResponse(
                department=metric.department,
                position_title=f"{seniority.capitalize()} {metric.department} Specialist",
                seniority_level=seniority,
                headcount_needed=metric.recommended_hires,
                urgency_score=urgency_score,
                reason=determine_hiring_reason(metric, skill_gaps),
                supporting_data={
                    "capacity_utilization": metric.capacity_utilization,
                    "avg_overtime_hours": metric.avg_overtime_hours,
                    "burnout_risk_score": metric.burnout_risk_score,
                    "overdue_tasks": metric.overdue_tasks,
                    "project_count": metric.project_count,
                    "employee_count": metric.employee_count,
                    "skill_gaps": len(skill_gaps)
                },
                generated_job_description=job_description,
                required_skills=required_skills,
                nice_to_have_skills=nice_to_have
            ))
    
    # Sort by urgency
    recommendations.sort(key=lambda x: x.urgency_score, reverse=True)
    
    return recommendations


@router.post("/recommendations/{department}/create-requisition", response_model=schemas.HiringRequisitionOut)
def create_requisition_from_recommendation(
    department: str,
    seniority_level: str,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Create a hiring requisition from AI recommendation"""
    
    # Get the recommendation data
    recommendations = get_hiring_recommendations(department, db, user)
    matching_rec = next(
        (r for r in recommendations if r.seniority_level == seniority_level),
        None
    )
    
    if not matching_rec:
        raise HTTPException(status_code=404, detail="No recommendation found for this criteria")
    
    # Create requisition
    requisition = models.HiringRequisition(
        department=department,
        position_title=matching_rec.position_title,
        seniority_level=seniority_level,
        required_skills=json.dumps(matching_rec.required_skills),
        nice_to_have_skills=json.dumps(matching_rec.nice_to_have_skills),
        headcount_needed=matching_rec.headcount_needed,
        priority="high" if matching_rec.urgency_score > 70 else "medium",
        reason=matching_rec.reason,
        manager_id=user.id if user.role == "manager" else None,
        urgency_score=matching_rec.urgency_score,
        status="draft",
        auto_generated=True,
        analytics_data=json.dumps(matching_rec.supporting_data),
        job_description=matching_rec.generated_job_description
    )
    
    db.add(requisition)
    db.commit()
    db.refresh(requisition)
    
    return requisition


@router.get("/requisitions", response_model=List[schemas.HiringRequisitionOut])
def list_requisitions(
    status: str = None,
    department: str = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """List all hiring requisitions"""
    query = db.query(models.HiringRequisition)
    
    if status:
        query = query.filter(models.HiringRequisition.status == status)
    
    if department:
        query = query.filter(models.HiringRequisition.department == department)
    
    # Managers only see their own requisitions
    if user.role == "manager":
        query = query.filter(models.HiringRequisition.manager_id == user.id)
    
    return query.order_by(models.HiringRequisition.urgency_score.desc()).all()


@router.post("/requisitions", response_model=schemas.HiringRequisitionOut)
def create_requisition(
    payload: schemas.HiringRequisitionCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Manually create a hiring requisition"""
    requisition = models.HiringRequisition(
        **payload.model_dump(),
        auto_generated=False
    )
    
    db.add(requisition)
    db.commit()
    db.refresh(requisition)
    
    return requisition


@router.patch("/requisitions/{requisition_id}/approve", dependencies=[Depends(require_permission("recruitment.approve"))])
def approve_requisition(
    requisition_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Approve a hiring requisition and auto-create job posting"""
    requisition = db.query(models.HiringRequisition).filter(
        models.HiringRequisition.id == requisition_id
    ).first()
    
    if not requisition:
        raise HTTPException(status_code=404, detail="Requisition not found")
    
    requisition.status = "approved"
    requisition.approved_at = datetime.utcnow()
    
    # Auto-create job posting
    job_posting = models.JobPosting(
        title=requisition.position_title,
        description=requisition.job_description or f"We are hiring a {requisition.position_title}",
        department=requisition.department,
        location="Remote",  # Default
        salary_min=0,
        salary_max=0,
        status="open",
        posted_date=datetime.utcnow()
    )
    
    db.add(job_posting)
    db.commit()
    db.refresh(requisition)
    
    return {"message": "Requisition approved and job posted", "job_posting_id": job_posting.id}


@router.get("/skill-gaps", response_model=List[schemas.SkillGapAnalysisOut])
def get_skill_gaps(
    department: str = None,
    severity: str = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get skill gap analysis for departments"""
    query = db.query(models.SkillGapAnalysis)
    
    if department:
        query = query.filter(models.SkillGapAnalysis.department == department)
    
    if severity:
        query = query.filter(models.SkillGapAnalysis.gap_severity == severity)
    
    return query.order_by(models.SkillGapAnalysis.gap_severity.desc()).all()


@router.get("/workload-metrics", response_model=List[schemas.WorkloadMetricsOut])
def get_workload_metrics(
    department: str = None,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Get workload metrics for departments"""
    query = db.query(models.WorkloadMetrics)
    
    if department:
        query = query.filter(models.WorkloadMetrics.department == department)
    
    # Managers only see their own department
    if user.role == "manager":
        query = query.filter(models.WorkloadMetrics.manager_id == user.id)
    
    return query.order_by(models.WorkloadMetrics.burnout_risk_score.desc()).all()


@router.post("/analyze-hiring-needs", dependencies=[Depends(require_permission("analytics.view"))])
def analyze_hiring_needs(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """
    Run AI analysis to compute hiring needs based on:
    - Attendance/overtime data
    - Performance metrics
    - Project count
    - Employee count per department
    """
    
    # Get all departments
    departments = db.query(models.Department.name).all()
    
    results = []
    
    for (dept,) in departments:
        # Get department object
        dept_obj = db.query(models.Department).filter(
            models.Department.name == dept
        ).first()
        
        if not dept_obj:
            continue
        
        # Count employees
        employee_count = db.query(models.Employee).filter(
            models.Employee.department_id == dept_obj.id
        ).count()
        
        if employee_count == 0:
            continue
        
        # Calculate average overtime (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        overtime_data = db.query(
            func.avg(models.Attendance.hours_worked - 8)
        ).join(
            models.Employee
        ).filter(
            models.Employee.department_id == dept_obj.id,
            models.Attendance.date >= thirty_days_ago,
            models.Attendance.hours_worked > 8
        ).scalar()
        
        avg_overtime = overtime_data or 0.0
        
        # Simple workload calculation
        capacity_utilization = 100 + (avg_overtime * 5)  # Each hour OT = 5% over capacity
        
        # Calculate burnout risk (0-10 scale)
        burnout_risk = min((avg_overtime / 4), 10)  # 4+ hours OT = max risk
        
        # Recommended hires
        recommended_hires = 0
        if capacity_utilization > 120:
            recommended_hires = max(1, int(employee_count * 0.2))  # 20% increase
        elif capacity_utilization > 110:
            recommended_hires = 1
        
        # Create or update workload metrics
        existing_metric = db.query(models.WorkloadMetrics).filter(
            models.WorkloadMetrics.department == dept,
            models.WorkloadMetrics.analysis_period == datetime.utcnow().strftime("%Y-%m")
        ).first()
        
        if existing_metric:
            existing_metric.employee_count = employee_count
            existing_metric.avg_overtime_hours = avg_overtime
            existing_metric.capacity_utilization = capacity_utilization
            existing_metric.burnout_risk_score = burnout_risk
            existing_metric.recommended_hires = recommended_hires
        else:
            metric = models.WorkloadMetrics(
                department=dept,
                employee_count=employee_count,
                avg_overtime_hours=avg_overtime,
                capacity_utilization=capacity_utilization,
                burnout_risk_score=burnout_risk,
                recommended_hires=recommended_hires,
                analysis_period=datetime.utcnow().strftime("%Y-%m")
            )
            db.add(metric)
        
        results.append({
            "department": dept,
            "employee_count": employee_count,
            "avg_overtime_hours": round(avg_overtime, 2),
            "capacity_utilization": round(capacity_utilization, 2),
            "burnout_risk_score": round(burnout_risk, 2),
            "recommended_hires": recommended_hires
        })
    
    db.commit()
    
    return {
        "analyzed_departments": len(results),
        "results": results,
        "message": "Hiring needs analysis complete"
    }


# Helper functions
def generate_job_description(department: str, seniority: str, skill_gaps: list, metrics) -> str:
    """Generate AI-powered job description"""
    desc = f"""We are seeking a talented {seniority.capitalize()} {department} professional to join our growing team.

**About the Role:**
Our {department} team is expanding, and we need someone who can hit the ground running. This role is critical to supporting our current workload and helping the team achieve their goals.

**Key Responsibilities:**
- Collaborate with the {department} team on key projects
- Contribute to technical decision-making and architecture
- Mentor junior team members (for senior roles)
- Deliver high-quality work on time

**Required Skills:**
"""
    
    if skill_gaps:
        for gap in skill_gaps:
            if gap.gap_severity in ["critical", "high"]:
                desc += f"- {gap.skill_name}\n"
    else:
        desc += f"- Strong {department} domain expertise\n"
        desc += "- Problem-solving skills\n"
        desc += "- Team collaboration\n"
    
    desc += f"""
**Why Join Us:**
- Work on challenging projects
- Collaborative team environment
- Growth opportunities
- Competitive compensation

**Team Stats:**
- Current team size: {metrics.employee_count}
- Project portfolio: {metrics.project_count} active projects
- Department capacity: {metrics.capacity_utilization:.0f}%
"""
    
    return desc


def determine_hiring_reason(metric, skill_gaps) -> str:
    """Determine primary reason for hiring"""
    if metric.capacity_utilization > 120:
        return "workload"
    elif metric.burnout_risk_score > 7:
        return "workload"
    elif len(skill_gaps) > 0 and any(g.gap_severity == "critical" for g in skill_gaps):
        return "skills_gap"
    elif metric.project_count > metric.employee_count * 3:
        return "growth"
    else:
        return "workload"


def get_default_skills(department: str, seniority: str) -> List[str]:
    """Get default skills for common departments"""
    skills_map = {
        "Engineering": ["Python", "JavaScript", "SQL", "Git", "APIs", "Testing"],
        "Product": ["Product Strategy", "Roadmap Planning", "User Research", "Analytics"],
        "Design": ["UI/UX Design", "Figma", "Prototyping", "User Testing"],
        "Marketing": ["Digital Marketing", "SEO", "Content Strategy", "Analytics"],
        "Sales": ["Sales Strategy", "CRM", "Negotiation", "Account Management"],
        "Finance": ["Financial Analysis", "Excel", "Accounting", "Budgeting"],
        "HR": ["Recruitment", "Employee Relations", "HRIS", "Compliance"],
    }
    
    skills = skills_map.get(department, ["Communication", "Problem Solving", "Teamwork"])
    
    if seniority in ["senior", "lead", "principal"]:
        skills.extend(["Leadership", "Mentoring", "Strategic Thinking"])
    
    return skills[:5]  # Return top 5
