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

