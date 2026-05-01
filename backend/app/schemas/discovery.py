from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class DiscoveryActionEvent(BaseModel):
    timestamp: str
    runId: str
    roleId: str
    fromStateId: str | None = None
    actionType: str
    targetLabel: str
    targetRole: str | None = None
    targetRef: str | None = None
    result: str
    toStateId: str | None = None
    url: str | None = None
    safetyDecision: str
    message: str | None = None


class DOMObservation(BaseModel):
    stateId: str
    url: str
    roleId: str
    pageTitle: str | None = None
    headings: list[str] = Field(default_factory=list)
    visibleActions: list[dict[str, str]] = Field(default_factory=list)
    forms: list[dict[str, object]] = Field(default_factory=list)
    tables: list[dict[str, object]] = Field(default_factory=list)
    tabs: list[dict[str, str]] = Field(default_factory=list)
    modals: list[dict[str, str]] = Field(default_factory=list)
    navigationRegions: list[str] = Field(default_factory=list)
    classificationHints: list[str] = Field(default_factory=list)
    rawSnapshotPath: str | None = None


class DOMObservationsArtifact(BaseModel):
    schemaVersion: str = "1.0.0"
    artifactType: str = "dom-observations"
    runId: str | None = None
    generatedAt: str | None = None
    producer: str | None = None
    source: list[str] = Field(default_factory=list)
    observations: list[DOMObservation] = Field(default_factory=list)


class SnapshotIndexItem(BaseModel):
    stateId: str
    url: str | None = None
    pageTitle: str | None = None
    path: str
    depth: int = 0
    phase: str = "discovery"
    activeTab: str | None = None
    modal: str | None = None
    summary: str | None = None


class SnapshotIndexArtifact(BaseModel):
    schemaVersion: str = "1.0.0"
    artifactType: str = "snapshot-index"
    runId: str | None = None
    generatedAt: str | None = None
    producer: str | None = None
    source: list[str] = Field(default_factory=list)
    snapshots: list[SnapshotIndexItem] = Field(default_factory=list)


class DiscoveryProgress(BaseModel):
    runId: str
    status: str
    currentUrl: str | None = None
    discoveredPages: int = 0
    discoveredLocators: int = 0
    blockedActions: int = 0
    currentAction: str | None = None
    latestSnapshotSummary: str | None = None
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    artifacts: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
