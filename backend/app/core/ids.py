from __future__ import annotations

import uuid
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_timestamp() -> str:
    return utc_now().isoformat().replace("+00:00", "Z")


def generate_run_id(runs_dir: Path) -> str:
    """Generate a unique run ID using date + short UUID.

    Previous implementation counted existing directories which was
    susceptible to race conditions when two runs started concurrently.
    The UUID suffix guarantees uniqueness without filesystem scanning.
    """
    date_part = utc_now().strftime("%Y-%m-%d")
    short_uuid = uuid.uuid4().hex[:8]
    return f"run-{date_part}-{short_uuid}"
