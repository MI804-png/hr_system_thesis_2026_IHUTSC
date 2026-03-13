import argparse
from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook
from pydantic import ValidationError

from . import models, schemas
from .db import SessionLocal


ALLOWED_FIELDS = {"first_name", "last_name", "email", "job_posting_id", "stage", "resume_url", "parsed_resume"}
REQUIRED_FIELDS = {"first_name", "last_name", "email"}


def normalize_header(value: object) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    return text.replace(" ", "_").replace("-", "_")


def coerce_int(value: object) -> int | None:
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


def parse_excel(path: Path):
    workbook = load_workbook(filename=path, data_only=True)
    sheet = workbook.active
    rows = list(sheet.iter_rows(values_only=True))
    if not rows:
        raise ValueError("No rows found in Excel file.")

    headers = [normalize_header(value) for value in rows[0]]
    header_fields = {h for h in headers if h}
    missing = REQUIRED_FIELDS - header_fields
    if missing:
        missing_text = ", ".join(sorted(missing))
        raise ValueError(f"Missing required columns: {missing_text}.")

    field_map = {idx: field for idx, field in enumerate(headers) if field in ALLOWED_FIELDS}
    for row_index, row in enumerate(rows[1:], start=2):
        raw = {}
        for idx, field in field_map.items():
            value = row[idx] if idx < len(row) else None
            if field == "job_posting_id":
                raw[field] = coerce_int(value)
            elif field in {"first_name", "last_name", "email", "stage", "resume_url", "parsed_resume"}:
                raw[field] = str(value).strip() if value is not None else None

        raw = {k: v for k, v in raw.items() if v not in (None, "")}
        if not raw:
            continue

        yield row_index, raw


def run_import(path: Path):
    created = 0
    failed = 0
    errors = []

    db = SessionLocal()
    try:
        for row_index, raw in parse_excel(path):
            try:
                payload = schemas.CandidateBase(**raw)
            except ValidationError as exc:
                failed += 1
                message = exc.errors()[0].get("msg", "Invalid row")
                errors.append(f"Row {row_index}: {message}")
                continue

            candidate = models.Candidate(**payload.model_dump())
            db.add(candidate)
            created += 1

        if created:
            db.commit()
    finally:
        db.close()

    return created, failed, errors


def main():
    parser = argparse.ArgumentParser(description="Import candidates from an Excel file.")
    parser.add_argument("--file", required=True, help="Path to .xlsx file")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        raise SystemExit(f"File not found: {path}")
    if path.suffix.lower() != ".xlsx":
        raise SystemExit("Please provide an .xlsx file.")

    created, failed, errors = run_import(path)
    print(f"Created: {created}")
    print(f"Failed: {failed}")
    if errors:
        print("Errors:")
        for error in errors:
            print(f"- {error}")


if __name__ == "__main__":
    main()
