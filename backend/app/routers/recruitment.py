import csv
import os
import re
from io import BytesIO, StringIO
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse, StreamingResponse, Response, JSONResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session
from .. import models, schemas, crud
from .deps import get_current_user, get_db, maybe_create_manager_approval, require_permission

router = APIRouter(
    prefix="/recruitment",
    tags=["Recruitment"],
    dependencies=[Depends(require_permission("recruitment.view"))],
)


@router.get("/job-postings", response_model=list[schemas.JobPostingOut])
def list_job_postings(db: Session = Depends(get_db)):
    return crud.list_all(db, models.JobPosting)


@router.post("/job-postings", response_model=schemas.JobPostingOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def create_job_posting(
    payload: schemas.JobPostingBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="job_posting",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.JobPosting, payload.model_dump())


@router.get("/candidates", response_model=list[schemas.CandidateOut])
def list_candidates(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Candidate)


@router.post("/candidates", response_model=schemas.CandidateOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def create_candidate(
    payload: schemas.CandidateBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="candidate",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Candidate, payload.model_dump())


def _normalize_header(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    return text.replace(" ", "_").replace("-", "_")


def _coerce_int(value: object) -> int | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if not text:
        return None
    try:
        return int(float(text))
    except ValueError:
        return None


def _coerce_float(value: object) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


@router.get("/candidates/template")
def download_candidate_template():
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Candidates"
    ws.append(["first_name", "last_name", "email", "job_posting_id", "stage", "resume_url"])
    ws.append(["Ava", "Nguyen", "ava.nguyen@example.com", "", "applied", ""])
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    headers = {"Content-Disposition": "attachment; filename=candidates_template.xlsx"}
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers=headers,
    )


def _candidate_rows_from_excel(content: bytes) -> list[tuple[int, dict[str, object]]]:
    from openpyxl import load_workbook

    workbook = load_workbook(filename=BytesIO(content), data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [_normalize_header(value) for value in rows[0]]
    field_map = {idx: field for idx, field in enumerate(headers) if field}
    mapped_rows = []
    for row_index, row in enumerate(rows[1:], start=2):
        raw = {}
        for idx, field in field_map.items():
            value = row[idx] if idx < len(row) else None
            raw[field] = value
        mapped_rows.append((row_index, raw))
    return mapped_rows


def _candidate_rows_from_csv(content: str) -> list[tuple[int, dict[str, object]]]:
    reader = csv.DictReader(StringIO(content))
    mapped_rows = []
    row_index = 1
    for row in reader:
        row_index += 1
        mapped_rows.append((row_index, {k: v for k, v in row.items()}))
    return mapped_rows


@router.post("/candidates/import", response_model=schemas.CandidateImportResult, dependencies=[Depends(require_permission("recruitment.edit"))])
async def import_candidates(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Please upload a file.")

    filename = file.filename.lower()
    if not (filename.endswith(".xlsx") or filename.endswith(".csv")):
        raise HTTPException(status_code=400, detail="Please upload a .xlsx or .csv file.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        if filename.endswith(".xlsx"):
            rows = _candidate_rows_from_excel(content)
        else:
            rows = _candidate_rows_from_csv(content.decode("utf-8", errors="ignore"))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read file: {exc}")

    if not rows:
        raise HTTPException(status_code=400, detail="No rows found in file.")

    allowed_fields = {"first_name", "last_name", "email", "job_posting_id", "stage", "resume_url", "parsed_resume"}
    required_fields = {"first_name", "last_name", "email"}
    header_fields = {k for _, row in rows for k in row.keys() if k}
    missing_fields = required_fields - header_fields
    if missing_fields:
        missing = ", ".join(sorted(missing_fields))
        raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}.")

    errors: list[schemas.CandidateImportError] = []
    created = 0

    if user.role == "manager":
        pending_rows = []
        for _, row in rows:
            raw = {}
            for field in allowed_fields:
                value = row.get(field)
                if field == "job_posting_id":
                    raw[field] = _coerce_int(value)
                elif field in {"first_name", "last_name", "email", "stage", "resume_url", "parsed_resume"}:
                    raw[field] = str(value).strip() if value not in (None, "") else None
            raw = {k: v for k, v in raw.items() if v not in (None, "")}
            if raw:
                pending_rows.append(raw)

        approval = maybe_create_manager_approval(
            user,
            db,
            action="create",
            resource_type="candidate_batch",
            payload={"rows": pending_rows},
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )

    for row_index, row in rows:
        raw = {}
        for field in allowed_fields:
            value = row.get(field)
            if field == "job_posting_id":
                raw[field] = _coerce_int(value)
            elif field in {"first_name", "last_name", "email", "stage", "resume_url", "parsed_resume"}:
                raw[field] = str(value).strip() if value not in (None, "") else None

        raw = {k: v for k, v in raw.items() if v not in (None, "")}
        if not raw:
            continue

        try:
            payload = schemas.CandidateBase(**raw)
        except ValidationError as exc:
            message = exc.errors()[0].get("msg", "Invalid row")
            errors.append(schemas.CandidateImportError(row=row_index, message=message))
            continue

        candidate = models.Candidate(**payload.model_dump())
        db.add(candidate)
        created += 1

    if created:
        db.commit()

    failed = len(errors)
    return schemas.CandidateImportResult(created=created, failed=failed, errors=errors)


@router.get("/candidates/export")
def export_candidates(format: str = "xlsx", db: Session = Depends(get_db)):
    candidates = db.query(models.Candidate).order_by(models.Candidate.id).all()
    headers = ["id", "first_name", "last_name", "email", "job_posting_id", "stage", "resume_url", "created_at"]

    if format.lower() == "csv":
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(headers)
        for c in candidates:
            writer.writerow([
                c.id,
                c.first_name,
                c.last_name,
                c.email,
                c.job_posting_id,
                c.stage,
                c.resume_url,
                c.created_at,
            ])
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=candidates.csv"},
        )

    if format.lower() == "xlsx":
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.title = "Candidates"
        ws.append(headers)
        for c in candidates:
            ws.append([
                c.id,
                c.first_name,
                c.last_name,
                c.email,
                c.job_posting_id,
                c.stage,
                c.resume_url,
                c.created_at.isoformat() if c.created_at else None,
            ])
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=candidates.xlsx"},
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

        output = BytesIO()
        c = canvas.Canvas(output, pagesize=letter)
        lines = ["Candidates Export", "", " | ".join(headers)]
        for item in candidates:
            row = [
                item.id,
                item.first_name,
                item.last_name,
                item.email,
                item.job_posting_id,
                item.stage,
                item.resume_url,
                item.created_at.isoformat() if item.created_at else None,
            ]
            lines.append(" | ".join(shorten(value, 40) for value in row))
        draw_lines(c, lines)
        c.save()
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=candidates.pdf"},
        )

    raise HTTPException(status_code=400, detail="Unsupported format. Use csv, xlsx, or pdf.")


@router.get("/interviews", response_model=list[schemas.InterviewOut])
def list_interviews(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Interview)


@router.post("/interviews", response_model=schemas.InterviewOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def create_interview(
    payload: schemas.InterviewBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="interview",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Interview, payload.model_dump())


@router.get("/offers", response_model=list[schemas.OfferOut])
def list_offers(db: Session = Depends(get_db)):
    return crud.list_all(db, models.Offer)


@router.post("/offers", response_model=schemas.OfferOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def create_offer(
    payload: schemas.OfferBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="offer",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Offer, payload.model_dump())


@router.post("/candidates/{candidate_id}/convert", response_model=schemas.EmployeeOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def convert_candidate(
    candidate_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    employee_data = {
        "first_name": candidate.first_name,
        "last_name": candidate.last_name,
        "email": candidate.email,
        "status": "active",
    }
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="employee",
        payload=employee_data,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.Employee, employee_data)


@router.post("/candidates/{candidate_id}/resume", response_model=schemas.CandidateOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def upload_resume(
    candidate_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    if user.role == "manager":
        storage_dir = Path("storage/resumes/pending")
        storage_dir.mkdir(parents=True, exist_ok=True)
        file_path = storage_dir / f"candidate_{candidate_id}_{file.filename}"
        with open(file_path, "wb") as f:
            f.write(file.file.read())
        approval = maybe_create_manager_approval(
            user,
            db,
            action="update",
            resource_type="candidate",
            payload={"resume_url": str(file_path)},
            resource_id=candidate_id,
        )
        if approval:
            return JSONResponse(
                status_code=status.HTTP_202_ACCEPTED,
                content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
            )

    storage_dir = Path("storage/resumes")
    storage_dir.mkdir(parents=True, exist_ok=True)
    file_path = storage_dir / f"candidate_{candidate_id}_{file.filename}"
    with open(file_path, "wb") as f:
        f.write(file.file.read())

    candidate.resume_url = str(file_path)
    db.commit()
    db.refresh(candidate)
    return candidate


@router.get("/candidates/{candidate_id}/resume")
def download_resume(candidate_id: int, db: Session = Depends(get_db)):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate or not candidate.resume_url:
        raise HTTPException(status_code=404, detail="Resume not found")
    return FileResponse(candidate.resume_url, filename=os.path.basename(candidate.resume_url))


@router.post("/candidates/{candidate_id}/parse", response_model=schemas.CandidateOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def parse_resume(
    candidate_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate or not candidate.resume_url:
        raise HTTPException(status_code=404, detail="Resume not found")

    content = _extract_resume_text(Path(candidate.resume_url))
    parsed = content[:10000] if content else ""
    approval = maybe_create_manager_approval(
        user,
        db,
        action="update",
        resource_type="candidate",
        payload={"parsed_resume": parsed},
        resource_id=candidate_id,
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )

    candidate.parsed_resume = parsed
    db.commit()
    db.refresh(candidate)
    return candidate


def _extract_resume_text(resume_path: Path) -> str:
    if resume_path.suffix.lower() == ".txt":
        return resume_path.read_text(errors="ignore")
    if resume_path.suffix.lower() == ".docx":
        from docx import Document
        doc = Document(str(resume_path))
        return "\n".join(p.text for p in doc.paragraphs)
    if resume_path.suffix.lower() == ".pdf":
        from pdfminer.high_level import extract_text
        return extract_text(str(resume_path))
    return ""


def _expertise_from_score(years: int, weighted_score: float) -> str:
    if years >= 5 or weighted_score >= 4:
        return "advanced"
    if years >= 2 or weighted_score >= 2:
        return "intermediate"
    return "beginner"


def _extract_sections(text: str) -> dict[str, str]:
    headings = {
        "experience": "experience",
        "work experience": "experience",
        "professional experience": "experience",
        "projects": "projects",
        "skills": "skills",
        "education": "education",
        "certifications": "certifications",
        "certification": "certifications",
    }
    pattern = re.compile(r"^(experience|work experience|professional experience|projects|skills|education|certifications?)\b.*$", re.IGNORECASE | re.MULTILINE)
    matches = list(pattern.finditer(text))
    if not matches:
        return {"general": text}

    sections = {}
    for idx, match in enumerate(matches):
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        heading = match.group(1).strip().lower()
        key = headings.get(heading, heading)
        sections[key] = text[start:end].strip()
    return sections


def _section_weight(section: str) -> float:
    weights = {
        "experience": 1.5,
        "projects": 1.2,
        "skills": 1.0,
        "certifications": 1.1,
        "education": 0.8,
        "general": 1.0,
    }
    return weights.get(section, 1.0)


def _find_years_near(text: str, match_start: int, match_end: int) -> int:
    window = text[max(0, match_start - 120):min(len(text), match_end + 120)]
    year_patterns = [
        r"(\d{1,2})\s*\+?\s*(years|yrs|year)",
        r"(\d{1,2})\s*(?:-\s*\d{1,2})?\s*(years|yrs)",
    ]
    best = 0
    for pattern in year_patterns:
        for match in re.finditer(pattern, window, re.IGNORECASE):
            try:
                value = int(match.group(1))
                best = max(best, value)
            except (TypeError, ValueError):
                continue
    return best


def _extract_skill_candidates(text: str) -> list[str]:
    sections = _extract_sections(text)
    skill_text = sections.get("skills", "")
    extra_lines = []
    for line in text.splitlines():
        if "skills" in line.lower() and ":" in line:
            extra_lines.append(line.split(":", 1)[1])
    combined = "\n".join([skill_text] + extra_lines)
    if not combined.strip():
        return []

    cleaned = re.sub(r"[\u2022\u2023\u25E6\u2043\u2219\-•]+", ",", combined)
    raw_tokens = re.split(r"[,;\n\t\|/]+", cleaned)
    stopwords = {
        "and",
        "or",
        "with",
        "skills",
        "ability",
        "knowledge",
        "experience",
        "proficient",
        "familiar",
        "strong",
    }
    candidates = []
    seen = set()
    for token in raw_tokens:
        parts = [p.strip() for p in re.split(r"\band\b", token, flags=re.IGNORECASE)]
        for part in parts:
            normalized = re.sub(r"\s+", " ", part.strip())
            if not normalized:
                continue
            lowered = normalized.lower()
            if lowered in stopwords:
                continue
            if len(lowered) < 2 or len(lowered) > 40:
                continue
            if re.fullmatch(r"\d+", lowered):
                continue
            if lowered not in seen:
                seen.add(lowered)
                candidates.append(normalized)
    return candidates


def _match_skills(text: str, skill_names: list[str]) -> list[schemas.SkillCheckItem]:
    if not text:
        return []
    normalized = text.lower()
    sections = _extract_sections(text)
    results = []
    for name in skill_names:
        name = name.strip()
        if not name:
            continue
        pattern = r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)"
        matches = list(re.finditer(pattern, normalized))
        occurrences = len(matches)
        if not occurrences:
            continue

        section_score = 0.0
        for section_name, section_text in sections.items():
            section_matches = len(re.findall(pattern, section_text.lower()))
            if section_matches:
                section_score += section_matches * _section_weight(section_name)

        years = 0
        for match in matches:
            years = max(years, _find_years_near(normalized, match.start(), match.end()))

        weighted_score = round(section_score / max(occurrences, 1), 2)
        expertise = _expertise_from_score(years, weighted_score)
        results.append(
            schemas.SkillCheckItem(
                skill=name,
                occurrences=occurrences,
                expertise=expertise,
                years_experience=years or None,
                weighted_score=weighted_score,
            )
        )
    results.sort(key=lambda item: (-item.weighted_score, -item.occurrences, item.skill.lower()))
    return results


@router.get("/candidates/{candidate_id}/skill-check", response_model=schemas.SkillCheckOut)
def skill_check(candidate_id: int, db: Session = Depends(get_db)):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if not candidate.parsed_resume:
        if not candidate.resume_url:
            raise HTTPException(status_code=404, detail="Resume not found")
        content = _extract_resume_text(Path(candidate.resume_url))
        candidate.parsed_resume = content[:10000] if content else ""
        db.commit()
        db.refresh(candidate)

    skills = db.query(models.Skill).order_by(models.Skill.name).all()
    skill_names = [skill.name for skill in skills]
    extracted = _extract_skill_candidates(candidate.parsed_resume or "")
    combined = []
    seen = set()
    for name in skill_names + extracted:
        key = name.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        combined.append(name)
    matched = _match_skills(candidate.parsed_resume or "", combined)
    return schemas.SkillCheckOut(
        candidate_id=candidate_id,
        total_skills=len(matched),
        matched_skills=matched,
    )


@router.post("/candidates/{candidate_id}/export", response_model=schemas.ResumeExportOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def export_resume(
    candidate_id: int,
    format: str = "pdf",
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")

    export_dir = Path("storage/exports")
    export_dir.mkdir(parents=True, exist_ok=True)
    filename_base = f"candidate_{candidate_id}_resume"

    content = candidate.parsed_resume or f"{candidate.first_name} {candidate.last_name}\n{candidate.email}"

    if format.lower() == "pdf":
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        file_path = export_dir / f"{filename_base}.pdf"
        c = canvas.Canvas(str(file_path), pagesize=letter)
        textobject = c.beginText(40, 750)
        for line in content.splitlines():
            textobject.textLine(line)
        c.drawText(textobject)
        c.save()
    elif format.lower() in {"docx", "word"}:
        from docx import Document
        file_path = export_dir / f"{filename_base}.docx"
        doc = Document()
        for line in content.splitlines():
            doc.add_paragraph(line)
        doc.save(str(file_path))
        format = "docx"
    else:
        raise HTTPException(status_code=400, detail="Unsupported format. Use pdf or docx.")

    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="resume_export",
        payload={
            "candidate_id": candidate_id,
            "format": format.lower(),
            "file_url": str(file_path),
        },
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )

    export = models.ResumeExport(candidate_id=candidate_id, format=format.lower(), file_url=str(file_path))
    db.add(export)
    db.commit()
    db.refresh(export)
    return export


@router.get("/resume-exports", response_model=list[schemas.ResumeExportOut])
def list_resume_exports(db: Session = Depends(get_db)):
    return crud.list_all(db, models.ResumeExport)


@router.post("/recommendations", response_model=schemas.CandidateRecommendationOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def create_recommendation(
    payload: schemas.CandidateRecommendationBase,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="candidate_recommendation",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.CandidateRecommendation, payload.model_dump())


@router.get("/recommendations", response_model=list[schemas.CandidateRecommendationOut])
def list_recommendations(db: Session = Depends(get_db)):
    return crud.list_all(db, models.CandidateRecommendation)


@router.post("/candidates/{candidate_id}/recommendation", response_model=schemas.CandidateRecommendationOut, dependencies=[Depends(require_permission("recruitment.edit"))])
def generate_recommendation(
    candidate_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    candidate = crud.get_by_id(db, models.Candidate, candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if not candidate.parsed_resume:
        if not candidate.resume_url:
            raise HTTPException(status_code=404, detail="Resume not found")
        content = _extract_resume_text(Path(candidate.resume_url))
        candidate.parsed_resume = content[:10000] if content else ""
        db.commit()
        db.refresh(candidate)

    skills = db.query(models.Skill).order_by(models.Skill.name).all()
    skill_names = [skill.name for skill in skills]
    extracted = _extract_skill_candidates(candidate.parsed_resume or "")
    combined = []
    seen = set()
    for name in skill_names + extracted:
        key = name.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        combined.append(name)

    matched = _match_skills(candidate.parsed_resume or "", combined)
    if matched:
        avg_weighted = sum(item.weighted_score for item in matched) / len(matched)
        score = min(10.0, round(avg_weighted * 2 + len(matched) * 0.5, 2))
        summary = f"Matched {len(matched)} skills. Top: " + ", ".join(
            [item.skill for item in matched[:5]]
        )
    else:
        score = 0.0
        summary = "No skills matched from the resume."

    payload = schemas.CandidateRecommendationBase(
        candidate_id=candidate_id,
        score=score,
        summary=summary,
        recommended_by="system",
    )
    approval = maybe_create_manager_approval(
        user,
        db,
        action="create",
        resource_type="candidate_recommendation",
        payload=payload.model_dump(),
    )
    if approval:
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content=schemas.ApprovalRequestOut.model_validate(approval).model_dump(),
        )
    return crud.create_item(db, models.CandidateRecommendation, payload.model_dump())
