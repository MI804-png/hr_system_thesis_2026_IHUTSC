from sqlalchemy import text


MIGRATIONS = {
    "users": {
        "country": "VARCHAR",
    },
    "employees": {
        "probation_end_date": "DATE",
        "probation_status": "VARCHAR",
        "pay_type": "VARCHAR",
        "hourly_rate": "FLOAT",
    },
    "candidates": {
        "parsed_resume": "TEXT",
    },
    "employee_skills": {
        "rating": "INTEGER",
        "assessed_at": "DATE",
        "assessed_by": "VARCHAR",
    },
    "performance_reviews": {
        "goal_progress": "INTEGER",
        "overall_score": "FLOAT",
    },
    "payroll_deductions": {
        "employee_id": "INTEGER",
        "name": "VARCHAR",
        "formula": "VARCHAR",
        "calculated_amount": "FLOAT",
        "notes": "TEXT",
        "created_at": "DATETIME",
    },
    "attendance": {
        "gps_latitude": "FLOAT",
        "gps_longitude": "FLOAT",
        "location_verified": "BOOLEAN",
    },
    "job_postings": {
        "department": "VARCHAR",
        "department_id": "INTEGER",
        "description": "TEXT",
        "location": "VARCHAR",
        "salary_min": "FLOAT",
        "salary_max": "FLOAT",
        "status": "VARCHAR",
        "posted_date": "DATETIME",
        "created_at": "DATETIME",
    },
}


def migrate_db(engine) -> None:
    if engine.dialect.name != "sqlite":
        return

    with engine.connect() as conn:
        for table_name, columns in MIGRATIONS.items():
            result = conn.execute(text(f"PRAGMA table_info({table_name})"))
            existing = {row[1] for row in result.fetchall()}
            if not existing:
                continue
            for column_name, column_type in columns.items():
                if column_name not in existing:
                    conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"))
            if table_name == "employees" and "probation_status" in columns:
                conn.execute(text("UPDATE employees SET probation_status='none' WHERE probation_status IS NULL"))
            if table_name == "employees" and "pay_type" in columns:
                conn.execute(text("UPDATE employees SET pay_type='monthly' WHERE pay_type IS NULL"))
            if table_name == "employees" and "hourly_rate" in columns:
                conn.execute(text("UPDATE employees SET hourly_rate=0 WHERE hourly_rate IS NULL"))
            if table_name == "performance_reviews" and "goal_progress" in columns:
                conn.execute(text("UPDATE performance_reviews SET goal_progress=0 WHERE goal_progress IS NULL"))
            if table_name == "performance_reviews" and "overall_score" in columns:
                conn.execute(text("UPDATE performance_reviews SET overall_score=0 WHERE overall_score IS NULL"))
        conn.commit()
