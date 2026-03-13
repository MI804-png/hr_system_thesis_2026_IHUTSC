import csv
from io import BytesIO, StringIO

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session
from .. import models
from .deps import get_db, require_permission

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
    dependencies=[Depends(require_permission("reports.view"))],
)


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    return build_summary(db)


def build_summary(db: Session) -> dict[str, int]:
    return {
        "employees": db.query(models.Employee).count(),
        "departments": db.query(models.Department).count(),
        "open_jobs": db.query(models.JobPosting).filter(models.JobPosting.status == "open").count(),
        "pending_leaves": db.query(models.LeaveRequest).filter(models.LeaveRequest.status == "pending").count(),
        "payroll_runs": db.query(models.PayrollRun).count(),
    }


def build_detailed_report(db: Session) -> dict[str, object]:
    employees_by_status = db.query(
        models.Employee.status,
        func.count(models.Employee.id),
    ).group_by(models.Employee.status).all()

    employees_by_department = db.query(
        func.coalesce(models.Department.name, "Unassigned"),
        func.count(models.Employee.id),
    ).outerjoin(models.Department, models.Employee.department_id == models.Department.id).group_by(
        models.Department.name
    ).all()

    employees_by_position = db.query(
        func.coalesce(models.Position.title, "Unassigned"),
        func.count(models.Employee.id),
    ).outerjoin(models.Position, models.Employee.position_id == models.Position.id).group_by(
        models.Position.title
    ).all()

    jobs_by_status = db.query(
        models.JobPosting.status,
        func.count(models.JobPosting.id),
    ).group_by(models.JobPosting.status).all()

    candidates_by_stage = db.query(
        models.Candidate.stage,
        func.count(models.Candidate.id),
    ).group_by(models.Candidate.stage).all()

    offers_by_status = db.query(
        models.Offer.status,
        func.count(models.Offer.id),
    ).group_by(models.Offer.status).all()

    interviews_total = db.query(models.Interview).count()

    leave_by_status = db.query(
        models.LeaveRequest.status,
        func.count(models.LeaveRequest.id),
    ).group_by(models.LeaveRequest.status).all()

    leave_by_type = db.query(
        func.coalesce(models.LeaveType.name, "Unknown"),
        func.count(models.LeaveRequest.id),
    ).outerjoin(models.LeaveType, models.LeaveRequest.leave_type_id == models.LeaveType.id).group_by(
        models.LeaveType.name
    ).all()

    payroll_runs_by_status = db.query(
        models.PayrollRun.status,
        func.count(models.PayrollRun.id),
    ).group_by(models.PayrollRun.status).all()

    payroll_totals = db.query(
        func.coalesce(func.sum(models.PayrollItem.basic_salary), 0.0),
        func.coalesce(func.sum(models.PayrollItem.allowances), 0.0),
        func.coalesce(func.sum(models.PayrollItem.deductions), 0.0),
        func.coalesce(func.sum(models.PayrollItem.net_pay), 0.0),
    ).one()

    recent_payroll_runs = db.query(models.PayrollRun).order_by(
        models.PayrollRun.period_start.desc()
    ).limit(5).all()

    attendance_by_status = db.query(
        models.Attendance.status,
        func.count(models.Attendance.id),
    ).group_by(models.Attendance.status).all()

    attendance_last_7_days = db.query(
        models.Attendance.date,
        func.count(models.Attendance.id),
    ).group_by(models.Attendance.date).order_by(models.Attendance.date.desc()).limit(7).all()

    return {
        "summary": build_summary(db),
        "employees": {
            "by_status": employees_by_status,
            "by_department": employees_by_department,
            "by_position": employees_by_position,
        },
        "recruitment": {
            "jobs_by_status": jobs_by_status,
            "candidates_by_stage": candidates_by_stage,
            "offers_by_status": offers_by_status,
            "interviews_total": interviews_total,
        },
        "leave": {
            "requests_by_status": leave_by_status,
            "requests_by_type": leave_by_type,
        },
        "payroll": {
            "runs_by_status": payroll_runs_by_status,
            "totals": {
                "basic_salary": payroll_totals[0],
                "allowances": payroll_totals[1],
                "deductions": payroll_totals[2],
                "net_pay": payroll_totals[3],
            },
            "recent_runs": [
                {
                    "period": f"{run.period_start} to {run.period_end}",
                    "status": run.status,
                }
                for run in recent_payroll_runs
            ],
        },
        "attendance": {
            "records_by_status": attendance_by_status,
            "last_7_days": attendance_last_7_days,
        },
    }


@router.get("/export")
def export_summary(format: str = "xlsx", db: Session = Depends(get_db)):
    report = build_detailed_report(db)
    summary = report["summary"]
    headers = ["metric", "value"]
    rows = [(key, summary[key]) for key in summary]

    if format.lower() == "csv":
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["section", "metric", "value"])
        for key, value in rows:
            writer.writerow(["summary", key, value])
        for name, value in report["employees"]["by_status"]:
            writer.writerow(["employees", f"status:{name}", value])
        for name, value in report["employees"]["by_department"]:
            writer.writerow(["employees", f"department:{name}", value])
        for name, value in report["employees"]["by_position"]:
            writer.writerow(["employees", f"position:{name}", value])
        for name, value in report["recruitment"]["jobs_by_status"]:
            writer.writerow(["recruitment", f"job_status:{name}", value])
        for name, value in report["recruitment"]["candidates_by_stage"]:
            writer.writerow(["recruitment", f"candidate_stage:{name}", value])
        for name, value in report["recruitment"]["offers_by_status"]:
            writer.writerow(["recruitment", f"offer_status:{name}", value])
        writer.writerow(["recruitment", "interviews_total", report["recruitment"]["interviews_total"]])
        for name, value in report["leave"]["requests_by_status"]:
            writer.writerow(["leave", f"status:{name}", value])
        for name, value in report["leave"]["requests_by_type"]:
            writer.writerow(["leave", f"type:{name}", value])
        for name, value in report["payroll"]["runs_by_status"]:
            writer.writerow(["payroll", f"run_status:{name}", value])
        for key, value in report["payroll"]["totals"].items():
            writer.writerow(["payroll", f"total:{key}", value])
        for run in report["payroll"]["recent_runs"]:
            writer.writerow(["payroll", f"recent_run:{run['period']}", run["status"]])
        for name, value in report["attendance"]["records_by_status"]:
            writer.writerow(["attendance", f"status:{name}", value])
        for date_value, value in report["attendance"]["last_7_days"]:
            writer.writerow(["attendance", f"date:{date_value}", value])
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=reports.csv"},
        )

    if format.lower() == "xlsx":
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "Summary"
        ws.append(headers)
        for row in rows:
            ws.append(list(row))

        ws_employees = wb.create_sheet("Employees")
        ws_employees.append(["category", "name", "count"])
        for name, value in report["employees"]["by_status"]:
            ws_employees.append(["status", name, value])
        for name, value in report["employees"]["by_department"]:
            ws_employees.append(["department", name, value])
        for name, value in report["employees"]["by_position"]:
            ws_employees.append(["position", name, value])

        ws_recruitment = wb.create_sheet("Recruitment")
        ws_recruitment.append(["category", "name", "count"])
        for name, value in report["recruitment"]["jobs_by_status"]:
            ws_recruitment.append(["job_status", name, value])
        for name, value in report["recruitment"]["candidates_by_stage"]:
            ws_recruitment.append(["candidate_stage", name, value])
        for name, value in report["recruitment"]["offers_by_status"]:
            ws_recruitment.append(["offer_status", name, value])
        ws_recruitment.append(["interviews_total", "total", report["recruitment"]["interviews_total"]])

        ws_leave = wb.create_sheet("Leave")
        ws_leave.append(["category", "name", "count"])
        for name, value in report["leave"]["requests_by_status"]:
            ws_leave.append(["status", name, value])
        for name, value in report["leave"]["requests_by_type"]:
            ws_leave.append(["type", name, value])

        ws_payroll = wb.create_sheet("Payroll")
        ws_payroll.append(["category", "name", "value"])
        for name, value in report["payroll"]["runs_by_status"]:
            ws_payroll.append(["run_status", name, value])
        for key, value in report["payroll"]["totals"].items():
            ws_payroll.append(["total", key, value])
        for run in report["payroll"]["recent_runs"]:
            ws_payroll.append(["recent_run", run["period"], run["status"]])

        ws_attendance = wb.create_sheet("Attendance")
        ws_attendance.append(["category", "name", "count"])
        for name, value in report["attendance"]["records_by_status"]:
            ws_attendance.append(["status", name, value])
        for date_value, value in report["attendance"]["last_7_days"]:
            ws_attendance.append(["date", str(date_value), value])
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=reports.xlsx"},
        )

    if format.lower() == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        def draw_lines(pdf, lines):
            x = 40
            y = 750
            line_height = 16
            for line in lines:
                if y < 40:
                    pdf.showPage()
                    y = 750
                pdf.drawString(x, y, line)
                y -= line_height

        output = BytesIO()
        pdf = canvas.Canvas(output, pagesize=letter)
        lines = ["HR Reports Export", "", "Summary", "Metric | Value"]
        for key, value in rows:
            lines.append(f"{key} | {value}")
        lines.append("")
        lines.append("Employees")
        for name, value in report["employees"]["by_status"]:
            lines.append(f"status:{name} | {value}")
        for name, value in report["employees"]["by_department"]:
            lines.append(f"department:{name} | {value}")
        for name, value in report["employees"]["by_position"]:
            lines.append(f"position:{name} | {value}")
        lines.append("")
        lines.append("Recruitment")
        for name, value in report["recruitment"]["jobs_by_status"]:
            lines.append(f"job_status:{name} | {value}")
        for name, value in report["recruitment"]["candidates_by_stage"]:
            lines.append(f"candidate_stage:{name} | {value}")
        for name, value in report["recruitment"]["offers_by_status"]:
            lines.append(f"offer_status:{name} | {value}")
        lines.append(f"interviews_total | {report['recruitment']['interviews_total']}")
        lines.append("")
        lines.append("Leave")
        for name, value in report["leave"]["requests_by_status"]:
            lines.append(f"status:{name} | {value}")
        for name, value in report["leave"]["requests_by_type"]:
            lines.append(f"type:{name} | {value}")
        lines.append("")
        lines.append("Payroll")
        for name, value in report["payroll"]["runs_by_status"]:
            lines.append(f"run_status:{name} | {value}")
        for key, value in report["payroll"]["totals"].items():
            lines.append(f"total:{key} | {value}")
        for run in report["payroll"]["recent_runs"]:
            lines.append(f"recent_run:{run['period']} | {run['status']}")
        lines.append("")
        lines.append("Attendance")
        for name, value in report["attendance"]["records_by_status"]:
            lines.append(f"status:{name} | {value}")
        for date_value, value in report["attendance"]["last_7_days"]:
            lines.append(f"date:{date_value} | {value}")
        draw_lines(pdf, lines)
        pdf.save()
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=reports.pdf"},
        )

    raise HTTPException(status_code=400, detail="Unsupported format. Use csv, xlsx, or pdf.")
