from __future__ import annotations

import os
from typing import Any

from mcp import ClientSession

from app.core.config import AppSettings
from app.core.ids import utc_timestamp
from app.core.run_context import RunContext
from app.discovery.navigator import DeepNavigator
from app.discovery.safe_action_classifier import SafeActionClassifier
from app.discovery.snapshot_parser import (
    extract_snapshot_text,
    parse_active_tab,
    parse_modals,
    parse_refs,
    parse_title,
    parse_url,
    redact_snapshot_text,
)
from app.discovery.state_tracker import StateTracker
from app.providers.mcp.playwright_mcp_client import PlaywrightMCPClient
from app.schemas.discovery import (
    DOMObservationsArtifact,
    DiscoveryActionEvent,
    DiscoveryProgress,
    SnapshotIndexArtifact,
)
from app.schemas.run import WorkerResult
from app.schemas.stage import StageStatus
from app.services.mcp_service import MCPService
from app.workers.base import BaseWorker


class RuntimeDiscoveryWorker(BaseWorker):
    stage_id = "discover-app"

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    async def run(self, context: RunContext) -> WorkerResult:
        system = context.options.get("targetSystem", {})
        policy = system.get("discoveryPolicy", {})
        roles = [role for role in system.get("roles", []) if role.get("enabled", True)]
        if not roles:
            self._write_progress(
                context,
                status="failed",
                current_action="role configuration failed",
                errors=["No enabled roles are configured for discovery."],
            )
            return WorkerResult(
                status=StageStatus.failed,
                errors=["No enabled roles are configured for discovery."],
            )

        role = roles[0]
        role_id = role.get("roleId", "default")
        username = self._secret(role.get("usernameEnv"))
        password = self._secret(role.get("passwordEnv"))
        if not username or not password:
            self._write_progress(
                context,
                status="failed",
                current_action="credentials missing",
                errors=[f"Missing credentials for role {role_id}."],
            )
            return WorkerResult(
                status=StageStatus.failed,
                errors=[f"Missing credentials for role {role_id}."],
            )

        mcp_client_config = MCPService(self.settings).active_client()
        if mcp_client_config is None:
            self._write_progress(
                context,
                status="failed",
                current_action="mcp configuration missing",
                errors=["No active MCP client is configured."],
            )
            return WorkerResult(
                status=StageStatus.failed,
                errors=["No active MCP client is configured."],
            )

        context.log.event(
            "info",
            "Starting runtime discovery",
            {"systemId": system.get("id"), "roleId": role_id},
        )
        self._write_progress(
            context,
            status="running",
            current_action="starting runtime discovery",
        )
        self._write_input_snapshots(context, system, policy, role)

        classifier = SafeActionClassifier(
            safe_mode=bool(policy.get("safeMode", True)),
            blocked_patterns=list(policy.get("blockedTextPatterns", [])),
            conditional_rules=list(policy.get("conditionalRules", [])),
        )

        try:
            result = await PlaywrightMCPClient(
                mcp_client_config, self.settings.project_root
            ).run_with_session(
                lambda session: self._discover_with_session(
                    session=session,
                    context=context,
                    system=system,
                    policy=policy,
                    role=role,
                    username=username,
                    password=password,
                    secrets=[username, password],
                    classifier=classifier,
                )
            )
        except Exception as exc:
            self._write_progress(
                context,
                status="failed",
                current_action="runtime discovery failed",
                errors=[str(exc)],
            )
            return WorkerResult(
                status=StageStatus.failed,
                errors=[str(exc)],
            )

        artifacts = [
            "artifacts/discovery/exploration.policy.json",
            "artifacts/discovery/exploration.events.jsonl",
            "artifacts/discovery/snapshot.index.json",
            "artifacts/discovery/dom.observations.json",
            "artifacts/discovery/discovery.progress.json",
            "artifacts/discovery/exploration.summary.json",
        ]
        self._write_progress(
            context,
            status="completed",
            current_url=result["currentUrl"],
            discovered_pages=len(result["observations"]),
            discovered_locators=result["discoveredLocators"],
            blocked_actions=result["blockedActions"],
            current_action="completed",
            latest_snapshot_summary=result["latestSnapshotSummary"],
            warnings=result["warnings"],
            artifacts=artifacts,
        )
        context.log.event(
            "info",
            "Runtime discovery completed",
            {
                "observations": len(result["observations"]),
                "events": result["eventCount"],
                "blockedActions": result["blockedActions"],
                "statesDiscovered": result["statesDiscovered"],
                "maxDepthReached": result["maxDepthReached"],
            },
        )
        return WorkerResult(
            status=StageStatus.completed,
            artifacts=artifacts,
            warnings=result["warnings"],
        )

    async def _discover_with_session(
        self,
        *,
        session: ClientSession,
        context: RunContext,
        system: dict[str, Any],
        policy: dict[str, Any],
        role: dict[str, Any],
        username: str,
        password: str,
        secrets: list[str],
        classifier: SafeActionClassifier,
    ) -> dict[str, Any]:
        role_id = role.get("roleId", "default")
        base_url = system.get("baseUrl", "")
        seed_paths = policy.get("seedPaths") or ["/"]
        max_depth = int(policy.get("maxDepth", 4))
        max_actions = int(policy.get("maxActionsPerPage", 30))
        max_visits = int(policy.get("maxVisitsPerState", 2))

        # ── Phase 1: Login ──────────────────────────────────────────
        event_count = 0
        blocked_actions = 0
        warnings: list[str] = []
        snapshot_index: list[dict[str, Any]] = []

        start_url = self._join_url(base_url, seed_paths[0])
        await session.call_tool("browser_navigate", {"url": start_url})
        await session.call_tool("browser_wait_for", {"time": 5})

        # Capture the login page
        login_snapshot = await self._capture_raw_snapshot(session, secrets)
        login_url = parse_url(login_snapshot)

        event_count += self._log_event(
            context,
            DiscoveryActionEvent(
                timestamp=utc_timestamp(),
                runId=context.run_id,
                roleId=role_id,
                actionType="navigate",
                targetLabel=start_url,
                result="success",
                toStateId="STATE-LOGIN",
                url=login_url,
                safetyDecision="allowed",
            ),
        )

        # Save the login page snapshot
        context.store.write_text(
            "artifacts/discovery/snapshots/state-login.snapshot.md",
            login_snapshot,
        )
        self._append_snapshot_index(
            snapshot_index,
            state_id="STATE-LOGIN",
            path="artifacts/discovery/snapshots/state-login.snapshot.md",
            snapshot_text=login_snapshot,
            depth=0,
            phase="login",
        )
        self._write_progress(
            context,
            status="running",
            current_url=login_url,
            current_action="login snapshot captured",
            latest_snapshot_summary=parse_title(login_snapshot) or login_url,
        )

        # Attempt login
        refs = parse_refs(login_snapshot)
        login_success = False

        if len(refs.textboxes) < 2:
            warnings.append(
                "Login form textboxes were not detected; "
                "will attempt deep navigation from current page."
            )
            self._write_progress(
                context,
                status="running",
                current_url=login_url,
                current_action="login form not detected",
                latest_snapshot_summary=parse_title(login_snapshot) or login_url,
                warnings=warnings,
            )
        else:
            event_count += await self._login(
                session=session,
                context=context,
                role_id=role_id,
                refs=refs,
                username=username,
                password=password,
                classifier=classifier,
            )

            # Wait for navigation after login
            await session.call_tool("browser_wait_for", {"time": 6})

            # Capture post-login page
            post_login_snapshot = await self._capture_raw_snapshot(session, secrets)
            post_login_url = parse_url(post_login_snapshot)

            # Check if login succeeded by comparing URLs
            if self._is_auth_page(post_login_url, post_login_snapshot):
                warnings.append(
                    "Login may not have completed; still on sign-in route "
                    "after submit. Will attempt deep navigation anyway."
                )
            else:
                login_success = True
                context.log.event(
                    "info",
                    "Login succeeded",
                    {"postLoginUrl": post_login_url},
                )

            context.store.write_text(
                "artifacts/discovery/snapshots/state-after-login.snapshot.md",
                post_login_snapshot,
            )
            self._append_snapshot_index(
                snapshot_index,
                state_id="STATE-AFTER-LOGIN",
                path="artifacts/discovery/snapshots/state-after-login.snapshot.md",
                snapshot_text=post_login_snapshot,
                depth=0,
                phase="post-login",
            )

            event_count += self._log_event(
                context,
                DiscoveryActionEvent(
                    timestamp=utc_timestamp(),
                    runId=context.run_id,
                    roleId=role_id,
                    fromStateId="STATE-LOGIN",
                    actionType="navigate",
                    targetLabel="post-login",
                    result="success" if login_success else "partial",
                    toStateId="STATE-AFTER-LOGIN",
                    url=post_login_url,
                    safetyDecision="allowed",
                ),
            )
            self._write_progress(
                context,
                status="running",
                current_url=post_login_url,
                current_action="post-login snapshot captured",
                latest_snapshot_summary=parse_title(post_login_snapshot) or post_login_url,
                warnings=warnings,
            )

        # ── Phase 2: Deep Navigation ────────────────────────────────
        tracker = StateTracker(
            max_depth=max_depth,
            max_visits_per_state=max_visits,
            max_total_states=80,
            max_total_actions=max_actions * max_depth,
        )

        navigator = DeepNavigator(
            session=session,
            context=context,
            role_id=role_id,
            classifier=classifier,
            tracker=tracker,
            secrets=secrets,
            max_actions_per_page=max_actions,
            progress_callback=lambda payload: self._write_progress_payload(context, payload),
        )

        context.log.event(
            "info",
            "Starting deep navigation",
            {
                "maxDepth": max_depth,
                "maxActionsPerPage": max_actions,
                "maxVisitsPerState": max_visits,
            },
        )

        # Explore from the current page (post-login or wherever we are)
        await navigator.explore_from_current_page(depth=0)

        # If we have additional seed paths beyond the first, visit those too
        for extra_seed in seed_paths[1:]:
            should_stop, reason = tracker.should_stop()
            if should_stop:
                warnings.append(f"Skipping seed path {extra_seed}: {reason}")
                break

            seed_url = self._join_url(base_url, extra_seed)
            context.log.event(
                "info",
                f"Navigating to seed path: {extra_seed}",
                {"url": seed_url},
            )
            self._write_progress(
                context,
                status="running",
                current_url=seed_url,
                current_action=f"navigating seed {extra_seed}",
                warnings=warnings,
            )
            try:
                await session.call_tool(
                    "browser_navigate", {"url": seed_url}
                )
                await session.call_tool("browser_wait_for", {"time": 3})
                await navigator.explore_from_current_page(depth=0)
            except Exception as exc:
                warnings.append(f"Failed to explore seed {extra_seed}: {exc}")

        # Merge navigator results
        all_observations = navigator.observations
        all_snapshots = snapshot_index + navigator.snapshots
        event_count += navigator.event_count
        blocked_actions += navigator.blocked_actions
        warnings.extend(navigator.warnings)

        # ── Phase 3: Write Artifacts ────────────────────────────────
        generated_at = utc_timestamp()
        context.store.write_json(
            "artifacts/discovery/snapshot.index.json",
            SnapshotIndexArtifact(
                runId=context.run_id,
                generatedAt=generated_at,
                producer=self.stage_id,
                source=["artifacts/discovery/snapshots"],
                snapshots=all_snapshots,
            ).model_dump(),
        )
        context.store.write_json(
            "artifacts/discovery/dom.observations.json",
            DOMObservationsArtifact(
                runId=context.run_id,
                generatedAt=generated_at,
                producer=self.stage_id,
                source=["artifacts/discovery/snapshot.index.json"],
                observations=[obs.model_dump() for obs in all_observations],
            ).model_dump(),
        )

        tracker_summary = tracker.summary()
        discovered_locators = self._count_locators(all_observations)
        if all_observations:
            latest_summary = all_observations[-1].pageTitle or all_observations[-1].url
        else:
            latest_summary = parse_title(login_snapshot) or login_url
        context.store.write_json(
            "artifacts/discovery/exploration.summary.json",
            {
                "schemaVersion": "1.0.0",
                "artifactType": "exploration-summary",
                "runId": context.run_id,
                "generatedAt": generated_at,
                "producer": self.stage_id,
                "loginSuccess": login_success,
                "deepNavigation": tracker_summary,
                "totalObservations": len(all_observations),
                "totalEvents": event_count,
                "totalBlockedActions": blocked_actions,
                "warnings": warnings,
            },
        )

        return {
            "observations": all_observations,
            "eventCount": event_count,
            "blockedActions": blocked_actions,
            "warnings": warnings,
            "statesDiscovered": tracker_summary["discoveredStates"],
            "maxDepthReached": tracker_summary["maxDepthReached"],
            "currentUrl": all_observations[-1].url if all_observations else login_url,
            "discoveredLocators": discovered_locators,
            "latestSnapshotSummary": latest_summary,
        }

    async def _login(
        self,
        *,
        session: ClientSession,
        context: RunContext,
        role_id: str,
        refs,
        username: str,
        password: str,
        classifier: SafeActionClassifier,
    ) -> int:
        event_count = 0
        email_ref = refs.textboxes[0][1]
        password_ref = refs.textboxes[1][1]
        submit = self._find_login_button(refs.buttons)
        await session.call_tool(
            "browser_fill_form",
            {
                "fields": [
                    {
                        "target": email_ref,
                        "name": "email",
                        "type": "textbox",
                        "value": username,
                    },
                    {
                        "target": password_ref,
                        "name": "password",
                        "type": "textbox",
                        "value": password,
                    },
                ]
            },
        )
        event_count += self._log_event(
            context,
            DiscoveryActionEvent(
                timestamp=utc_timestamp(),
                runId=context.run_id,
                roleId=role_id,
                fromStateId="STATE-LOGIN",
                actionType="fill_form",
                targetLabel="admin credentials",
                result="success",
                safetyDecision="allowed",
            ),
        )

        if submit is None:
            return event_count

        label, ref = submit
        decision = classifier.classify(label, element_type="button", local_context=label)
        if decision.decision != "allowed":
            return event_count + self._log_event(
                context,
                DiscoveryActionEvent(
                    timestamp=utc_timestamp(),
                    runId=context.run_id,
                    roleId=role_id,
                    fromStateId="STATE-LOGIN",
                    actionType="click",
                    targetLabel=label,
                    targetRole="button",
                    targetRef=ref,
                    result="blocked",
                    safetyDecision=decision.decision,
                    message=decision.reason,
                ),
            )

        await session.call_tool("browser_click", {"target": ref, "element": label})
        return event_count + self._log_event(
            context,
            DiscoveryActionEvent(
                timestamp=utc_timestamp(),
                runId=context.run_id,
                roleId=role_id,
                fromStateId="STATE-LOGIN",
                actionType="click",
                targetLabel=label,
                targetRole="button",
                targetRef=ref,
                result="success",
                safetyDecision="allowed",
            ),
        )

    async def _capture_raw_snapshot(
        self,
        session: ClientSession,
        secrets: list[str],
    ) -> str:
        """Capture and redact a raw MCP snapshot."""
        result = await session.call_tool("browser_snapshot", {})
        return redact_snapshot_text(extract_snapshot_text(result), secrets)

    def _write_input_snapshots(
        self,
        context: RunContext,
        system: dict[str, Any],
        policy: dict[str, Any],
        role: dict[str, Any],
    ) -> None:
        context.store.write_json("artifacts/discovery/exploration.policy.json", policy)
        context.store.write_json(
            "artifacts/config/project.config.snapshot.json",
            {
                "schemaVersion": "1.0.0",
                "systemId": system.get("id"),
                "projectName": system.get("name"),
                "environment": system.get("environment"),
                "baseUrl": system.get("baseUrl"),
                "generatedTestsPath": system.get("generatedTestsPath"),
                "runsPath": system.get("runsPath"),
            },
        )
        context.store.write_json(
            "artifacts/config/roles.auth.snapshot.json",
            {
                "schemaVersion": "1.0.0",
                "roles": [
                    {
                        "roleId": role.get("roleId"),
                        "displayName": role.get("displayName"),
                        "homePath": role.get("homePath"),
                        "storageStatePath": role.get("storageStatePath"),
                        "enabled": role.get("enabled", True),
                    }
                ],
            },
        )

    def _log_event(self, context: RunContext, event: DiscoveryActionEvent) -> int:
        context.store.append_jsonl(
            "artifacts/discovery/exploration.events.jsonl",
            event.model_dump(),
        )
        return 1

    def _append_snapshot_index(
        self,
        snapshots: list[dict[str, Any]],
        *,
        state_id: str,
        path: str,
        snapshot_text: str,
        depth: int,
        phase: str,
    ) -> None:
        modals = parse_modals(snapshot_text)
        snapshots.append(
            {
                "stateId": state_id,
                "url": parse_url(snapshot_text),
                "pageTitle": parse_title(snapshot_text),
                "path": path,
                "depth": depth,
                "phase": phase,
                "activeTab": parse_active_tab(snapshot_text),
                "modal": modals[0]["label"] if modals else None,
                "summary": snapshot_text[:4000],
            }
        )

    def _write_progress_payload(
        self,
        context: RunContext,
        payload: dict[str, Any],
    ) -> None:
        self._write_progress(
            context,
            status=str(payload.get("status", "running")),
            current_url=payload.get("currentUrl"),
            discovered_pages=int(payload.get("discoveredPages", 0)),
            discovered_locators=int(payload.get("discoveredLocators", 0)),
            blocked_actions=int(payload.get("blockedActions", 0)),
            current_action=payload.get("currentAction"),
            latest_snapshot_summary=payload.get("latestSnapshotSummary"),
            warnings=list(payload.get("warnings", [])),
            errors=list(payload.get("errors", [])),
            artifacts=list(payload.get("artifacts", [])),
            metadata=dict(payload.get("metadata", {})),
        )

    def _write_progress(
        self,
        context: RunContext,
        *,
        status: str,
        current_url: str | None = None,
        discovered_pages: int = 0,
        discovered_locators: int = 0,
        blocked_actions: int = 0,
        current_action: str | None = None,
        latest_snapshot_summary: str | None = None,
        warnings: list[str] | None = None,
        errors: list[str] | None = None,
        artifacts: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        context.store.write_json(
            "artifacts/discovery/discovery.progress.json",
            DiscoveryProgress(
                runId=context.run_id,
                status=status,
                currentUrl=current_url,
                discoveredPages=discovered_pages,
                discoveredLocators=discovered_locators,
                blockedActions=blocked_actions,
                currentAction=current_action,
                latestSnapshotSummary=latest_snapshot_summary,
                warnings=warnings or [],
                errors=errors or [],
                artifacts=artifacts or [],
                metadata=metadata or {},
            ).model_dump(),
        )

    def _count_locators(self, observations: list[Any]) -> int:
        return sum(
            len(obs.visibleActions)
            + sum(len(form.get("fields", [])) for form in obs.forms)
            for obs in observations
        )

    def _secret(self, env_name: str | None) -> str | None:
        if not env_name:
            return None
        return os.getenv(env_name)

    def _join_url(self, base_url: str, path: str) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        return base_url.rstrip("/") + "/" + path.lstrip("/")

    def _find_login_button(
        self, buttons: list[tuple[str, str]]
    ) -> tuple[str, str] | None:
        for label, ref in buttons:
            lowered = label.lower()
            if "login" in lowered or "sign in" in lowered or "دخول" in label:
                return (label, ref)
        return buttons[0] if buttons else None

    def _is_auth_page(self, url: str, snapshot_text: str) -> bool:
        """Check if we're still on an authentication page."""
        lowered = url.lower()
        if any(
            pattern in lowered
            for pattern in ["auth/sign-in", "login", "sign-in", "signin"]
        ):
            return True
        # Also check snapshot content for login form indicators
        snap_lower = snapshot_text.lower()
        return "sign-in" in snap_lower and "password" in snap_lower
