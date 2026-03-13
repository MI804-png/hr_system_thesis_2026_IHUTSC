from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from threading import Thread
import shutil
import time

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.engine.url import make_url

from ..db import DATABASE_URL
from .deps import get_current_user, require_permission

router = APIRouter(
    prefix="/backup",
    tags=["Backup"],
    dependencies=[Depends(require_permission("backup.view"))],
)

_backup_dir = Path("storage/backups")
_last_backup_at: datetime | None = None
_last_backup_file: Path | None = None
_scheduler_started = False


def _get_sqlite_path() -> Path | None:
    url = make_url(DATABASE_URL)
    if not url.drivername.startswith("sqlite"):
        return None
    if not url.database or url.database == ":memory:":
        return None
    return Path(url.database).resolve()


def _create_backup_file() -> Path:
    db_path = _get_sqlite_path()
    if not db_path or not db_path.exists():
        raise HTTPException(status_code=400, detail="Backup is only supported for SQLite databases.")

    _backup_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y-%m-%d")
    target = _backup_dir / f"backup_{timestamp}.db"
    shutil.copy2(db_path, target)

    global _last_backup_at, _last_backup_file
    _last_backup_at = datetime.utcnow()
    _last_backup_file = target
    return target


def _scheduler_loop() -> None:
    while True:
        try:
            _create_backup_file()
        except Exception:
            pass
        time.sleep(24 * 60 * 60)


def start_backup_scheduler() -> None:
    global _scheduler_started
    if _scheduler_started:
        return
    _scheduler_started = True
    thread = Thread(target=_scheduler_loop, daemon=True)
    thread.start()


@router.get("/status")
def backup_status(user=Depends(get_current_user)):
    return {
        "last_backup_at": _last_backup_at.isoformat() if _last_backup_at else None,
        "last_backup_file": str(_last_backup_file) if _last_backup_file else None,
        "supports_backup": _get_sqlite_path() is not None,
    }


@router.post("/run", dependencies=[Depends(require_permission("backup.edit"))])
def run_backup(user=Depends(get_current_user)):
    target = _create_backup_file()
    return {
        "status": "created",
        "filename": target.name,
        "created_at": _last_backup_at.isoformat() if _last_backup_at else None,
    }


@router.get("/latest")
def download_latest_backup(user=Depends(get_current_user)):
    if _last_backup_file and _last_backup_file.exists():
        return FileResponse(_last_backup_file, filename=_last_backup_file.name)

    target = _create_backup_file()
    return FileResponse(target, filename=target.name)
