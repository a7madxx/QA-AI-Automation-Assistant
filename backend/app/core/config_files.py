from __future__ import annotations

import json
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel


ModelT = TypeVar("ModelT", bound=BaseModel)


def read_model(path: Path, model_type: type[ModelT], fallback: dict) -> ModelT:
    if not path.exists():
        return model_type.model_validate(fallback)

    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)
    return model_type.model_validate(payload)


def write_model(path: Path, model: BaseModel) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(model.model_dump(), file, indent=2, ensure_ascii=False)
        file.write("\n")
    return path
