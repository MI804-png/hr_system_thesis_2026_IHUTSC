import csv
from io import BytesIO, StringIO
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import Response
from sqlalchemy.orm import Session
from .. import models, schemas
from .deps import get_db, require_permission

router = APIRouter(
    prefix="/intelligence",
    tags=["Management Intelligence"],
    dependencies=[Depends(require_permission("intelligence.view"))],
)

REQUIRED_COLUMNS = {
    "companies": {"company_id", "company_name", "industry", "business_model", "country", "founded_year", "stage_at_pitch"},
    "founders": {"founder_id", "company_id", "name", "role", "background", "leadership_style", "equity_percent"},
    "deals": {"deal_id", "company_id", "season", "episode", "asked_amount", "asked_equity", "valuation", "deal_made", "final_amount", "final_equity", "sharks_involved"},
    "performance": {"performance_id", "company_id", "revenue_before", "revenue_after", "growth_rate", "profitability_status", "exit_status"},
    "process_analysis": {"analysis_id", "company_id", "decision_speed", "risk_tolerance", "operational_maturity", "scalability_readiness", "primary_risk"},
    "kpi_scores": {"company_id", "leadership_readiness_score", "scaling_risk_score", "deal_quality_score", "overall_health_score"},
}

TEMPLATE_ROWS = {
    "companies": ["C001", "AquaPure", "Beverages", "B2C", "USA", "2019", "Growth"],
    "founders": ["F001", "C001", "John Miller", "CEO", "Sales", "Visionary", "45"],
    "deals": ["D001", "C001", "10", "5", "200000", "10", "2000000", "Yes", "200000", "15", "Shark A;Shark B"],
    "performance": ["P001", "C001", "500000", "2000000", "300", "Profitable", "Active"],
    "process_analysis": ["A001", "C001", "Fast", "Medium", "High", "High", "Supply Chain"],
    "kpi_scores": ["C001", "85", "20", "78", "82"],
}

VALID_ENUMS = {
    "stage_at_pitch": {"Idea", "Early", "Growth"},
    "leadership_style": {"Visionary", "Operational", "Sales-driven", "Analytical"},
    "decision_speed": {"Fast", "Medium", "Slow"},
    "risk_tolerance": {"Low", "Medium", "High"},
    "operational_maturity": {"Low", "Medium", "High"},
    "scalability_readiness": {"Low", "Medium", "High"},
    "profitability_status": {"Profitable", "Not Profitable"},
    "exit_status": {"Active", "Acquired", "Closed"},
}

LAST_IMPORT_ERRORS: list[dict[str, str]] = []


def build_dashboard_item(company: models.SharkCompany) -> schemas.SharkDashboardItem:
    founders = company.founders or []
    founder_roles = {f.role.upper() for f in founders if f.role}
    leadership_styles = ", ".join(sorted({f.leadership_style for f in founders if f.leadership_style}))
    missing_roles = [role for role in ["CTO", "COO", "CFO"] if role not in founder_roles]
    team_gap = "Covered" if not missing_roles else f"Missing: {', '.join(missing_roles)}"

    deal = company.deal
    performance = company.performance
    analysis = company.process_analysis
    kpis = company.kpi_scores

    leadership_depth_score = score_leadership_depth(founders)
    execution_risk_score = score_execution_risk(analysis)
    scaling_readiness_score = score_scaling_readiness(analysis, performance, deal)

    return schemas.SharkDashboardItem(
        company_id=company.company_id,
        company_name=company.company_name,
        industry=company.industry,
        country=company.country,
        stage_at_pitch=company.stage_at_pitch,
        leadership_readiness_score=kpis.leadership_readiness_score if kpis else None,
        scaling_risk_score=kpis.scaling_risk_score if kpis else None,
        deal_quality_score=kpis.deal_quality_score if kpis else None,
        overall_health_score=kpis.overall_health_score if kpis else None,
        operational_maturity=analysis.operational_maturity if analysis else None,
        scalability_readiness=analysis.scalability_readiness if analysis else None,
        primary_risk=analysis.primary_risk if analysis else None,
        valuation=deal.valuation if deal else None,
        deal_made=deal.deal_made if deal else None,
        final_amount=deal.final_amount if deal else None,
        final_equity=deal.final_equity if deal else None,
        profitability_status=performance.profitability_status if performance else None,
        growth_rate=performance.growth_rate if performance else None,
        exit_status=performance.exit_status if performance else None,
        founder_count=len(founders),
        leadership_styles=leadership_styles or None,
        team_gap=team_gap,
        leadership_depth_score=leadership_depth_score,
        execution_risk_score=execution_risk_score,
        scaling_readiness_score=scaling_readiness_score,
    )


def clamp_score(value: float) -> float:
    return max(0.0, min(100.0, value))


def score_leadership_depth(founders: list[models.SharkFounder]) -> float:
    score = 40.0
    role_weight = {"CEO": 15.0, "COO": 10.0, "CTO": 10.0, "CFO": 10.0}
    roles = {f.role.upper() for f in founders if f.role}
    for role, weight in role_weight.items():
        if role in roles:
            score += weight
    style_count = len({f.leadership_style for f in founders if f.leadership_style})
    score += min(style_count * 5.0, 15.0)
    if len(founders) >= 3:
        score += 5.0
    return clamp_score(score)


def score_execution_risk(analysis: models.SharkProcessAnalysis | None) -> float:
    if not analysis:
        return 50.0
    maturity_map = {"High": 20.0, "Medium": 45.0, "Low": 70.0}
    speed_map = {"Fast": 30.0, "Medium": 45.0, "Slow": 60.0}
    maturity = maturity_map.get(analysis.operational_maturity or "", 50.0)
    speed = speed_map.get(analysis.decision_speed or "", 50.0)
    risk = (maturity + speed) / 2.0
    if analysis.primary_risk:
        risk += 5.0
    return clamp_score(risk)


def score_scaling_readiness(
    analysis: models.SharkProcessAnalysis | None,
    performance: models.SharkPerformance | None,
    deal: models.SharkDeal | None,
) -> float:
    readiness_map = {"High": 80.0, "Medium": 60.0, "Low": 40.0}
    score = readiness_map.get((analysis.scalability_readiness if analysis else "") or "", 50.0)
    if performance:
        if performance.growth_rate and performance.growth_rate >= 300:
            score += 12.0
        elif performance.growth_rate and performance.growth_rate >= 100:
            score += 8.0
        elif performance.growth_rate and performance.growth_rate >= 20:
            score += 4.0
        if performance.profitability_status and performance.profitability_status.lower() == "profitable":
            score += 8.0
    if deal and deal.deal_made:
        score += 5.0
    return clamp_score(score)


def parse_bool(value: str | None) -> bool:
    if value is None:
        return False
    return str(value).strip().lower() in {"true", "yes", "1"}


def parse_int(value: str | None) -> int | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        return int(float(value))
    except ValueError:
        return None


def parse_float(value: str | None) -> float:
    if value is None or str(value).strip() == "":
        return 0.0
    try:
        return float(value)
    except ValueError:
        return 0.0


def validate_enum(field: str, value: str | None):
    if value is None or value == "":
        return
    allowed = VALID_ENUMS.get(field)
    if allowed and value not in allowed:
        allowed_text = ", ".join(sorted(allowed))
        raise ValueError(f"{field} must be one of: {allowed_text}.")


def validate_range(field: str, value: float, min_value: float | None = None, max_value: float | None = None):
    if min_value is not None and value < min_value:
        raise ValueError(f"{field} must be >= {min_value}.")
    if max_value is not None and value > max_value:
        raise ValueError(f"{field} must be <= {max_value}.")


def validate_row(dataset: str, row: dict[str, str | None]):
    if dataset == "companies":
        founded_year = parse_int(row.get("founded_year"))
        if founded_year is not None:
            validate_range("founded_year", founded_year, 1900, 2100)
        validate_enum("stage_at_pitch", row.get("stage_at_pitch"))
    elif dataset == "founders":
        equity = parse_float(row.get("equity_percent"))
        validate_range("equity_percent", equity, 0.0, 100.0)
        validate_enum("leadership_style", row.get("leadership_style"))
    elif dataset == "deals":
        validate_range("asked_amount", parse_float(row.get("asked_amount")), 0.0)
        validate_range("final_amount", parse_float(row.get("final_amount")), 0.0)
        validate_range("valuation", parse_float(row.get("valuation")), 0.0)
        validate_range("asked_equity", parse_float(row.get("asked_equity")), 0.0, 100.0)
        validate_range("final_equity", parse_float(row.get("final_equity")), 0.0, 100.0)
        season = parse_int(row.get("season"))
        episode = parse_int(row.get("episode"))
        if season is not None:
            validate_range("season", season, 1)
        if episode is not None:
            validate_range("episode", episode, 1)
        parse_bool(row.get("deal_made"))
    elif dataset == "performance":
        validate_range("revenue_before", parse_float(row.get("revenue_before")), 0.0)
        validate_range("revenue_after", parse_float(row.get("revenue_after")), 0.0)
        validate_range("growth_rate", parse_float(row.get("growth_rate")), 0.0)
        validate_enum("profitability_status", row.get("profitability_status"))
        validate_enum("exit_status", row.get("exit_status"))
    elif dataset == "process_analysis":
        validate_enum("decision_speed", row.get("decision_speed"))
        validate_enum("risk_tolerance", row.get("risk_tolerance"))
        validate_enum("operational_maturity", row.get("operational_maturity"))
        validate_enum("scalability_readiness", row.get("scalability_readiness"))
    elif dataset == "kpi_scores":
        validate_range("leadership_readiness_score", parse_float(row.get("leadership_readiness_score")), 0.0, 100.0)
        validate_range("scaling_risk_score", parse_float(row.get("scaling_risk_score")), 0.0, 100.0)
        validate_range("deal_quality_score", parse_float(row.get("deal_quality_score")), 0.0, 100.0)
        validate_range("overall_health_score", parse_float(row.get("overall_health_score")), 0.0, 100.0)


def csv_reader(content: str):
    return csv.DictReader(StringIO(content))


def xlsx_reader(content: bytes):
    from openpyxl import load_workbook

    workbook = load_workbook(filename=BytesIO(content), data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return [], []
    headers = [str(value).strip() if value is not None else "" for value in rows[0]]
    data_rows = []
    for row in rows[1:]:
        item = {headers[idx]: row[idx] if idx < len(row) else None for idx in range(len(headers))}
        data_rows.append(item)
    return headers, data_rows


@router.get("/templates/{dataset}")
def download_template(dataset: str, format: str = "csv"):
    if dataset not in REQUIRED_COLUMNS:
        raise HTTPException(status_code=404, detail="Unknown dataset type")
    headers = list(REQUIRED_COLUMNS[dataset])
    if format.lower() == "xlsx":
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = dataset
        ws.append(headers)
        ws.append(TEMPLATE_ROWS.get(dataset, [""] * len(headers)))
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return Response(
            content=output.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={dataset}_template.xlsx"},
        )

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(headers)
    writer.writerow(TEMPLATE_ROWS.get(dataset, [""] * len(headers)))
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={dataset}_template.csv"},
    )


@router.post("/import/{dataset}", response_model=schemas.SharkImportResult, dependencies=[Depends(require_permission("intelligence.edit"))])
async def import_dataset(dataset: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    if dataset not in REQUIRED_COLUMNS:
        raise HTTPException(status_code=404, detail="Unknown dataset type")
    if not file.filename:
        raise HTTPException(status_code=400, detail="Please upload a file.")

    filename = file.filename.lower()
    if not (filename.endswith(".csv") or filename.endswith(".xlsx")):
        raise HTTPException(status_code=400, detail="Please upload a .csv or .xlsx file.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if filename.endswith(".xlsx"):
        headers, data_rows = xlsx_reader(content)
        if not headers:
            raise HTTPException(status_code=400, detail="Missing Excel header row.")
        missing = REQUIRED_COLUMNS[dataset] - {name.strip() for name in headers if name}
        rows = data_rows
    else:
        raw = content.decode("utf-8", errors="ignore")
        reader = csv_reader(raw)
        if not reader.fieldnames:
            raise HTTPException(status_code=400, detail="Missing CSV header row.")
        missing = REQUIRED_COLUMNS[dataset] - {name.strip() for name in reader.fieldnames if name}
        rows = list(reader)

    if missing:
        missing_text = ", ".join(sorted(missing))
        raise HTTPException(status_code=400, detail=f"Missing required columns: {missing_text}.")

    created = 0
    updated = 0
    failed = 0
    errors: list[schemas.SharkImportError] = []
    global LAST_IMPORT_ERRORS
    LAST_IMPORT_ERRORS = []

    row_index = 1
    for row in rows:
        row_index += 1
        try:
            validate_row(dataset, row)
            if dataset == "companies":
                obj = db.query(models.SharkCompany).filter_by(company_id=row.get("company_id")).first()
                data = dict(
                    company_id=row.get("company_id"),
                    company_name=row.get("company_name"),
                    industry=row.get("industry"),
                    business_model=row.get("business_model"),
                    country=row.get("country"),
                    founded_year=parse_int(row.get("founded_year")),
                    stage_at_pitch=row.get("stage_at_pitch"),
                )
                if obj:
                    for key, value in data.items():
                        setattr(obj, key, value)
                    updated += 1
                else:
                    db.add(models.SharkCompany(**data))
                    created += 1
            elif dataset == "founders":
                obj = db.query(models.SharkFounder).filter_by(founder_id=row.get("founder_id")).first()
                data = dict(
                    founder_id=row.get("founder_id"),
                    company_id=row.get("company_id"),
                    name=row.get("name"),
                    role=row.get("role"),
                    background=row.get("background"),
                    leadership_style=row.get("leadership_style"),
                    equity_percent=parse_float(row.get("equity_percent")),
                )
                if obj:
                    for key, value in data.items():
                        setattr(obj, key, value)
                    updated += 1
                else:
                    db.add(models.SharkFounder(**data))
                    created += 1
            elif dataset == "deals":
                obj = db.query(models.SharkDeal).filter_by(deal_id=row.get("deal_id")).first()
                data = dict(
                    deal_id=row.get("deal_id"),
                    company_id=row.get("company_id"),
                    season=parse_int(row.get("season")),
                    episode=parse_int(row.get("episode")),
                    asked_amount=parse_float(row.get("asked_amount")),
                    asked_equity=parse_float(row.get("asked_equity")),
                    valuation=parse_float(row.get("valuation")),
                    deal_made=parse_bool(row.get("deal_made")),
                    final_amount=parse_float(row.get("final_amount")),
                    final_equity=parse_float(row.get("final_equity")),
                    sharks_involved=row.get("sharks_involved"),
                )
                if obj:
                    for key, value in data.items():
                        setattr(obj, key, value)
                    updated += 1
                else:
                    db.add(models.SharkDeal(**data))
                    created += 1
            elif dataset == "performance":
                obj = db.query(models.SharkPerformance).filter_by(performance_id=row.get("performance_id")).first()
                data = dict(
                    performance_id=row.get("performance_id"),
                    company_id=row.get("company_id"),
                    revenue_before=parse_float(row.get("revenue_before")),
                    revenue_after=parse_float(row.get("revenue_after")),
                    growth_rate=parse_float(row.get("growth_rate")),
                    profitability_status=row.get("profitability_status"),
                    exit_status=row.get("exit_status"),
                )
                if obj:
                    for key, value in data.items():
                        setattr(obj, key, value)
                    updated += 1
                else:
                    db.add(models.SharkPerformance(**data))
                    created += 1
            elif dataset == "process_analysis":
                obj = db.query(models.SharkProcessAnalysis).filter_by(analysis_id=row.get("analysis_id")).first()
                data = dict(
                    analysis_id=row.get("analysis_id"),
                    company_id=row.get("company_id"),
                    decision_speed=row.get("decision_speed"),
                    risk_tolerance=row.get("risk_tolerance"),
                    operational_maturity=row.get("operational_maturity"),
                    scalability_readiness=row.get("scalability_readiness"),
                    primary_risk=row.get("primary_risk"),
                )
                if obj:
                    for key, value in data.items():
                        setattr(obj, key, value)
                    updated += 1
                else:
                    db.add(models.SharkProcessAnalysis(**data))
                    created += 1
            elif dataset == "kpi_scores":
                obj = db.query(models.SharkKpiScore).filter_by(company_id=row.get("company_id")).first()
                data = dict(
                    company_id=row.get("company_id"),
                    leadership_readiness_score=parse_float(row.get("leadership_readiness_score")),
                    scaling_risk_score=parse_float(row.get("scaling_risk_score")),
                    deal_quality_score=parse_float(row.get("deal_quality_score")),
                    overall_health_score=parse_float(row.get("overall_health_score")),
                )
                if obj:
                    for key, value in data.items():
                        setattr(obj, key, value)
                    updated += 1
                else:
                    db.add(models.SharkKpiScore(**data))
                    created += 1
            else:
                raise ValueError("Unknown dataset type")
        except Exception as exc:
            failed += 1
            errors.append(schemas.SharkImportError(row=row_index, message=str(exc)))
            LAST_IMPORT_ERRORS.append({"dataset": dataset, "row": str(row_index), "message": str(exc)})

    db.commit()
    return schemas.SharkImportResult(created=created, updated=updated, failed=failed, errors=errors)


@router.get("/export/file")
def export_file(format: str = "xlsx", db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).all()
    founders = db.query(models.SharkFounder).all()
    deals = db.query(models.SharkDeal).all()
    performance = db.query(models.SharkPerformance).all()
    analysis = db.query(models.SharkProcessAnalysis).all()
    kpis = db.query(models.SharkKpiScore).all()

    if format.lower() == "xlsx":
        from openpyxl import Workbook

        wb = Workbook()
        sheets = {
            "companies": (list(REQUIRED_COLUMNS["companies"]), companies),
            "founders": (list(REQUIRED_COLUMNS["founders"]), founders),
            "deals": (list(REQUIRED_COLUMNS["deals"]), deals),
            "performance": (list(REQUIRED_COLUMNS["performance"]), performance),
            "process_analysis": (list(REQUIRED_COLUMNS["process_analysis"]), analysis),
            "kpi_scores": (list(REQUIRED_COLUMNS["kpi_scores"]), kpis),
        }
        wb.remove(wb.active)
        for name, (headers, items) in sheets.items():
            ws = wb.create_sheet(title=name)
            ws.append(headers)
            for item in items:
                row = [getattr(item, header, None) for header in headers]
                ws.append(row)
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return Response(
            content=output.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=intelligence.xlsx"},
        )

    if format.lower() == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        def shorten(value: object, max_len: int = 80) -> str:
            text = "" if value is None else str(value)
            return text if len(text) <= max_len else f"{text[: max_len - 3]}..."

        def draw_lines(pdf, lines):
            x = 40
            y = 750
            line_height = 14
            for line in lines:
                if y < 40:
                    pdf.showPage()
                    y = 750
                pdf.drawString(x, y, line)
                y -= line_height

        def build_section(title: str, headers: list[str], items: list[object]) -> list[str]:
            section_lines = [title, "", " | ".join(headers)]
            for item in items:
                row = [getattr(item, header, None) for header in headers]
                section_lines.append(" | ".join(shorten(value, 40) for value in row))
            section_lines.append("")
            return section_lines

        output = BytesIO()
        c = canvas.Canvas(output, pagesize=letter)
        lines = ["Management Intelligence Export", ""]
        lines += build_section("Companies", list(REQUIRED_COLUMNS["companies"]), companies)
        lines += build_section("Founders", list(REQUIRED_COLUMNS["founders"]), founders)
        lines += build_section("Deals", list(REQUIRED_COLUMNS["deals"]), deals)
        lines += build_section("Performance", list(REQUIRED_COLUMNS["performance"]), performance)
        lines += build_section("Process Analysis", list(REQUIRED_COLUMNS["process_analysis"]), analysis)
        lines += build_section("KPI Scores", list(REQUIRED_COLUMNS["kpi_scores"]), kpis)
        draw_lines(c, lines)
        c.save()
        output.seek(0)
        return Response(
            content=output.getvalue(),
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=intelligence.pdf"},
        )

    raise HTTPException(status_code=400, detail="Unsupported format. Use xlsx or pdf.")


@router.get("/import-errors/export")
def export_import_errors():
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["dataset", "row", "message"])
    for item in LAST_IMPORT_ERRORS:
        writer.writerow([item.get("dataset", ""), item.get("row", ""), item.get("message", "")])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=intelligence_import_errors.csv"},
    )


@router.get("/companies", response_model=list[schemas.SharkCompanyOut])
def list_companies(db: Session = Depends(get_db)):
    return db.query(models.SharkCompany).all()


@router.get("/companies/{company_id}", response_model=schemas.SharkCompanyDetail)
def get_company(company_id: str, db: Session = Depends(get_db)):
    company = db.query(models.SharkCompany).filter(models.SharkCompany.company_id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    return schemas.SharkCompanyDetail(
        company=company,
        founders=company.founders,
        deal=company.deal,
        performance=company.performance,
        process_analysis=company.process_analysis,
        kpi_scores=company.kpi_scores,
    )


@router.get("/summary", response_model=schemas.SharkSummary)
def get_summary(db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).count()
    deals_made = db.query(models.SharkDeal).filter(models.SharkDeal.deal_made == True).count()
    kpis = db.query(models.SharkKpiScore).all()
    if kpis:
        avg_leadership = sum(k.leadership_readiness_score for k in kpis) / len(kpis)
        avg_scaling = sum(k.scaling_risk_score for k in kpis) / len(kpis)
        avg_deal = sum(k.deal_quality_score for k in kpis) / len(kpis)
        avg_health = sum(k.overall_health_score for k in kpis) / len(kpis)
    else:
        avg_leadership = avg_scaling = avg_deal = avg_health = 0.0
    return schemas.SharkSummary(
        companies=companies,
        deals_made=deals_made,
        avg_leadership_readiness=round(avg_leadership, 2),
        avg_scaling_risk=round(avg_scaling, 2),
        avg_deal_quality=round(avg_deal, 2),
        avg_overall_health=round(avg_health, 2),
    )


@router.get("/dashboards/ceo", response_model=list[schemas.SharkDashboardItem])
def dashboard_ceo(db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).all()
    return [build_dashboard_item(company) for company in companies]


@router.get("/dashboards/ops", response_model=list[schemas.SharkDashboardItem])
def dashboard_ops(db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).all()
    return [build_dashboard_item(company) for company in companies]


@router.get("/dashboards/finance", response_model=list[schemas.SharkDashboardItem])
def dashboard_finance(db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).all()
    return [build_dashboard_item(company) for company in companies]


@router.get("/dashboards/hr", response_model=list[schemas.SharkDashboardItem])
def dashboard_hr(db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).all()
    return [build_dashboard_item(company) for company in companies]


@router.get("/kpi-definitions", response_model=list[schemas.SharkKpiDefinition])
def kpi_definitions():
    return [
        schemas.SharkKpiDefinition(
            name="leadership_readiness_score",
            description="Leadership depth, role coverage, and ability to scale decision-making.",
            scale="0-100 (higher is stronger)",
        ),
        schemas.SharkKpiDefinition(
            name="scaling_risk_score",
            description="Operational and market risks that slow scaling velocity.",
            scale="0-100 (lower is safer)",
        ),
        schemas.SharkKpiDefinition(
            name="deal_quality_score",
            description="Deal alignment between valuation, equity, and growth readiness.",
            scale="0-100 (higher is better)",
        ),
        schemas.SharkKpiDefinition(
            name="overall_health_score",
            description="Composite indicator across leadership, scale risk, and financial traction.",
            scale="0-100 (higher is healthier)",
        ),
        schemas.SharkKpiDefinition(
            name="leadership_depth_score",
            description="Leadership coverage and style diversity from founder structure.",
            scale="0-100 (higher is stronger)",
        ),
        schemas.SharkKpiDefinition(
            name="execution_risk_score",
            description="Decision speed and operational maturity risk signal.",
            scale="0-100 (lower is safer)",
        ),
        schemas.SharkKpiDefinition(
            name="scaling_readiness_score",
            description="Scalability readiness weighted by growth, profitability, and deal traction.",
            scale="0-100 (higher is stronger)",
        ),
    ]


@router.get("/export")
def export_all(db: Session = Depends(get_db)):
    companies = db.query(models.SharkCompany).all()
    return {
        "companies": [schemas.SharkCompanyOut.model_validate(c).model_dump() for c in companies],
        "founders": [schemas.SharkFounderOut.model_validate(f).model_dump() for f in db.query(models.SharkFounder).all()],
        "deals": [schemas.SharkDealOut.model_validate(d).model_dump() for d in db.query(models.SharkDeal).all()],
        "performance": [schemas.SharkPerformanceOut.model_validate(p).model_dump() for p in db.query(models.SharkPerformance).all()],
        "process_analysis": [schemas.SharkProcessAnalysisOut.model_validate(a).model_dump() for a in db.query(models.SharkProcessAnalysis).all()],
        "kpi_scores": [schemas.SharkKpiScoreOut.model_validate(k).model_dump() for k in db.query(models.SharkKpiScore).all()],
    }
