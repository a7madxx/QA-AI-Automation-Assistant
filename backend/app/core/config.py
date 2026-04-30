from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppSettings:
    app_name: str
    project_root: Path
    config_dir: Path
    runs_dir: Path
    generated_tests_dir: Path
    systems_config_path: Path
    model_profiles_config_path: Path
    mcp_config_path: Path
    cors_origins: tuple[str, ...]


def _split_origins(raw: str) -> tuple[str, ...]:
    return tuple(origin.strip() for origin in raw.split(",") if origin.strip())


def load_settings() -> AppSettings:
    project_root = Path(
        os.getenv("QA_AI_PROJECT_ROOT", Path(__file__).resolve().parents[3])
    ).resolve()
    load_dotenv(project_root / ".env")
    load_dotenv(project_root / "runs" / ".env", override=False)

    config_dir = (project_root / os.getenv("QA_AI_CONFIG_DIR", "config")).resolve()
    runs_dir = (project_root / os.getenv("QA_AI_RUNS_DIR", "runs")).resolve()
    generated_tests_dir = (
        project_root / os.getenv("QA_AI_GENERATED_TESTS_DIR", "generated-tests")
    ).resolve()
    systems_config_path = config_dir / "systems.json"
    model_profiles_config_path = config_dir / "model.profiles.json"
    mcp_config_path = config_dir / "mcp.json"
    cors_origins = _split_origins(
        os.getenv("QA_AI_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    )

    config_dir.mkdir(parents=True, exist_ok=True)
    runs_dir.mkdir(parents=True, exist_ok=True)
    generated_tests_dir.mkdir(parents=True, exist_ok=True)

    return AppSettings(
        app_name=os.getenv("QA_AI_APP_NAME", "QA AI Platform"),
        project_root=project_root,
        config_dir=config_dir,
        runs_dir=runs_dir,
        generated_tests_dir=generated_tests_dir,
        systems_config_path=systems_config_path,
        model_profiles_config_path=model_profiles_config_path,
        mcp_config_path=mcp_config_path,
        cors_origins=cors_origins,
    )
