from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.run_context import RunContext
from app.schemas.run import WorkerResult


class BaseWorker(ABC):
    stage_id: str

    @abstractmethod
    async def run(self, context: RunContext) -> WorkerResult:
        pass

