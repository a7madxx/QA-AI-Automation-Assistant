from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_timestamp() -> str:
    return utc_now().isoformat().replace("+00:00", "Z")


def generate_run_id(runs_dir: Path) -> str:
    date_part = utc_now().strftime("%Y-%m-%d")
    prefix = f"run-{date_part}-"
    existing = [
        path.name
        for path in runs_dir.rglob(f"{prefix}*")
        if path.is_dir() and path.name[len(prefix) :].isdigit()
    ]
    next_index = len(existing) + 1
    return f"{prefix}{next_index:03d}"
