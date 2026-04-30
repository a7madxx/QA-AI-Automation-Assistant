from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class ArtifactStore:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve(self, relative_path: str) -> Path:
        candidate = (self.root / relative_path).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise ValueError(f"Artifact path escapes run directory: {relative_path}")
        return candidate

    def write_json(self, relative_path: str, data: dict[str, Any]) -> Path:
        path = self._resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")
        return path

    def read_json(self, relative_path: str) -> dict[str, Any]:
        path = self._resolve(relative_path)
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def append_jsonl(self, relative_path: str, event: dict[str, Any]) -> Path:
        path = self._resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False))
            file.write("\n")
        return path

    def write_text(self, relative_path: str, content: str) -> Path:
        path = self._resolve(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def exists(self, relative_path: str) -> bool:
        return self._resolve(relative_path).exists()

    def list_files(self, base_path: str = "artifacts") -> list[dict[str, Any]]:
        base = self._resolve(base_path)
        if not base.exists():
            return []

        files: list[dict[str, Any]] = []
        for path in sorted(item for item in base.rglob("*") if item.is_file()):
            stat = path.stat()
            files.append(
                {
                    "path": path.relative_to(self.root).as_posix(),
                    "sizeBytes": stat.st_size,
                    "modifiedAt": stat.st_mtime,
                }
            )
        return files

