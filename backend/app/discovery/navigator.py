"""Deep navigation crawler for runtime discovery.

After login, this module drives guided exploration through the app by:
1. Capturing a snapshot on every new page
2. Extracting navigable elements (links, tabs, menuitems, buttons)
3. Safety-classifying each action before clicking
4. Tracking visited states to avoid loops
5. Respecting depth, action, and state budgets
6. Performing guided exploration (nav → tabs → content links → buttons)
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any

from mcp import ClientSession

from app.core.ids import utc_timestamp
from app.core.run_context import RunContext
from app.discovery.safe_action_classifier import SafeActionClassifier
from app.discovery.snapshot_parser import (
    HEADING_RE,
    extract_snapshot_text,
    local_context_for_ref,
    observation_from_snapshot,
    parse_active_tab,
    parse_modals,
    parse_refs,
    parse_title,
    parse_url,
    redact_snapshot_text,
)
from app.discovery.state_tracker import StateTracker, compute_state_key
from app.schemas.discovery import DOMObservation, DiscoveryActionEvent


# Labels that usually don't lead to new pages
_SKIP_LABELS = frozenset({
    "close", "cancel", "×", "x", "dismiss",
    "تذكرني", "remember me",
    "en", "ar", "عربي", "english",
})

# Wait time after navigation (ms concept, but used as seconds in asyncio)
_NAV_WAIT_SECONDS = 3
_SHORT_WAIT_SECONDS = 2


class DeepNavigator:
    """Guided deep exploration engine using Playwright MCP."""

    def __init__(
        self,
        *,
        session: ClientSession,
        context: RunContext,
        role_id: str,
        classifier: SafeActionClassifier,
        tracker: StateTracker,
        secrets: list[str],
        max_actions_per_page: int = 30,
        progress_callback: Callable[[dict[str, Any]], None] | None = None,
    ) -> None:
        self.session = session
        self.context = context
        self.role_id = role_id
        self.classifier = classifier
        self.tracker = tracker
        self.secrets = secrets
        self.max_actions_per_page = max_actions_per_page
        self.progress_callback = progress_callback

        # Accumulated results
        self.observations: list[DOMObservation] = []
        self.snapshots: list[dict[str, Any]] = []
        self.warnings: list[str] = []
        self.event_count: int = 0
        self.blocked_actions: int = 0

    async def explore_from_current_page(self, depth: int = 0) -> None:
        """Capture the current page and recursively explore navigable elements."""
        # Check global stop
        should_stop, reason = self.tracker.should_stop()
        if should_stop:
            self.warnings.append(f"Discovery stopped: {reason}")
            return

        # Capture current page
        snapshot_text = await self._capture_current_page(depth)
        if snapshot_text is None:
            return

        url = parse_url(snapshot_text)
        headings = HEADING_RE.findall(snapshot_text)
        active_tab = parse_active_tab(snapshot_text)
        modals = parse_modals(snapshot_text)
        modal_label = modals[0]["label"] if modals else None
        state_id = compute_state_key(
            url=url,
            headings=headings,
            role_id=self.role_id,
            active_tab=active_tab,
            modal=modal_label,
        )

        # Check if we should visit this state
        allowed, visit_reason = self.tracker.should_visit(state_id, depth)
        if not allowed:
            self.context.log.event(
                "debug",
                f"Skipping state: {visit_reason}",
                {"stateId": state_id, "url": url, "depth": depth},
            )
            return

        # Register state and store observation
        refs = parse_refs(snapshot_text)
        state = self.tracker.register_state(
            state_id, url, depth,
            navigable_count=len(refs.navigable_elements),
        )
        state.snapshot_path = f"artifacts/discovery/snapshots/{state_id.lower()}.snapshot.md"

        observation = observation_from_snapshot(
            state_id=state_id,
            role_id=self.role_id,
            snapshot_text=snapshot_text,
            raw_snapshot_path=state.snapshot_path,
        )
        self.observations.append(observation)
        self.snapshots.append({
            "stateId": state_id,
            "url": url,
            "pageTitle": observation.pageTitle,
            "path": state.snapshot_path,
            "depth": depth,
            "phase": "discovery",
            "activeTab": active_tab,
            "modal": modal_label,
            "summary": snapshot_text[:4000],
        })

        self.context.log.event(
            "info",
            f"Discovered page: {observation.pageTitle or url}",
            {
                "stateId": state_id,
                "url": url,
                "depth": depth,
                "links": len(refs.links),
                "buttons": len(refs.buttons),
                "tabs": len(refs.tabs),
            },
        )

        # Save the raw snapshot text
        self.context.store.write_text(state.snapshot_path, snapshot_text)
        self._emit_progress(
            status="running",
            current_url=url,
            current_action=f"captured {observation.pageTitle or url}",
            latest_snapshot_summary=observation.pageTitle or url,
        )

        self.tracker.push_navigation(state_id)

        # Explore navigable elements from this page
        await self._explore_elements(
            state_id=state_id,
            snapshot_text=snapshot_text,
            refs=refs,
            depth=depth,
            return_url=url,
        )

        self.tracker.pop_navigation()

    async def _explore_elements(
        self,
        *,
        state_id: str,
        snapshot_text: str,
        refs: Any,
        depth: int,
        return_url: str,
    ) -> None:
        """Click navigable elements and explore resulting pages."""
        navigable = refs.navigable_elements
        explored_count = 0

        for label, ref, element_type in navigable:
            if explored_count >= self.max_actions_per_page:
                self.warnings.append(
                    f"Action limit per page ({self.max_actions_per_page}) "
                    f"reached on {state_id}"
                )
                break

            # Check global stop
            should_stop, reason = self.tracker.should_stop()
            if should_stop:
                self.warnings.append(f"Discovery stopped: {reason}")
                return

            # Skip already explored refs in this state
            if self.tracker.is_explored(state_id, ref):
                continue

            # Skip low-value labels
            if label.lower().strip() in _SKIP_LABELS:
                continue

            # Skip very short labels (likely icons)
            if len(label.strip()) <= 1 and element_type != "tab":
                continue

            # Safety classification
            local_context = local_context_for_ref(snapshot_text, ref)
            decision = self.classifier.classify(
                label,
                element_type=element_type,
                local_context=local_context,
            )
            self.tracker.mark_explored(state_id, ref)

            if decision.decision != "allowed":
                self.blocked_actions += 1
                self.event_count += self._log_event(
                    DiscoveryActionEvent(
                        timestamp=utc_timestamp(),
                        runId=self.context.run_id,
                        roleId=self.role_id,
                        fromStateId=state_id,
                        actionType="classify_action",
                        targetLabel=label,
                        targetRole=element_type,
                        targetRef=ref,
                        result="blocked",
                        safetyDecision=decision.decision,
                        message=decision.reason,
                    )
                )
                self._emit_progress(
                    status="running",
                    current_url=return_url,
                    current_action=f"blocked {label}",
                    latest_snapshot_summary=decision.reason,
                )
                continue

            # Attempt to click the element and discover the result
            self._emit_progress(
                status="running",
                current_url=return_url,
                current_action=f"clicking {label}",
                latest_snapshot_summary=parse_title(snapshot_text) or return_url,
            )
            new_state_found = await self._click_and_discover(
                from_state_id=state_id,
                label=label,
                ref=ref,
                element_type=element_type,
                depth=depth,
                return_url=return_url,
            )
            explored_count += 1

            if new_state_found:
                # Re-capture snapshot of current page after returning
                # (the DOM may have changed)
                await asyncio.sleep(_SHORT_WAIT_SECONDS)

    async def _click_and_discover(
        self,
        *,
        from_state_id: str,
        label: str,
        ref: str,
        element_type: str,
        depth: int,
        return_url: str,
    ) -> bool:
        """Click an element, discover the resulting page, then navigate back.

        Returns True if a new state was discovered.
        """
        self.tracker.increment_action()

        try:
            await self.session.call_tool(
                "browser_click", {"target": ref, "element": label}
            )
            await asyncio.sleep(_NAV_WAIT_SECONDS)
        except Exception as exc:
            self.event_count += self._log_event(
                DiscoveryActionEvent(
                    timestamp=utc_timestamp(),
                    runId=self.context.run_id,
                    roleId=self.role_id,
                    fromStateId=from_state_id,
                    actionType=f"click_{element_type}",
                    targetLabel=label,
                    targetRole=element_type,
                    targetRef=ref,
                    result="error",
                    safetyDecision="allowed",
                    message=f"Click failed: {exc}",
                )
            )
            return False

        # Capture new page state
        try:
            result = await self.session.call_tool("browser_snapshot", {})
            new_snapshot = redact_snapshot_text(
                extract_snapshot_text(result), self.secrets
            )
        except Exception as exc:
            self.warnings.append(f"Snapshot failed after clicking {label}: {exc}")
            await self._navigate_back(return_url)
            return False

        new_url = parse_url(new_snapshot)
        new_headings = HEADING_RE.findall(new_snapshot)
        active_tab = parse_active_tab(new_snapshot)
        modals = parse_modals(new_snapshot)
        modal_label = modals[0]["label"] if modals else None
        new_state_id = compute_state_key(
            url=new_url,
            headings=new_headings,
            role_id=self.role_id,
            active_tab=active_tab,
            modal=modal_label,
        )

        # Log the navigation event
        self.event_count += self._log_event(
            DiscoveryActionEvent(
                timestamp=utc_timestamp(),
                runId=self.context.run_id,
                roleId=self.role_id,
                fromStateId=from_state_id,
                actionType=f"click_{element_type}",
                targetLabel=label,
                targetRole=element_type,
                targetRef=ref,
                result="success",
                toStateId=new_state_id,
                url=new_url,
                safetyDecision="allowed",
            )
        )

        # Check if this is actually a new page or just the same state
        is_same_state = new_state_id == from_state_id
        if is_same_state:
            # Might be a modal, dropdown, or in-page action — not a new page
            return False

        # Check depth and visit limits before recursing
        allowed, reason = self.tracker.should_visit(new_state_id, depth + 1)
        if allowed:
            # Recursively explore the new page
            await self.explore_from_current_page(depth + 1)
        else:
            self.context.log.event(
                "debug",
                f"Not exploring deeper: {reason}",
                {"stateId": new_state_id, "depth": depth + 1},
            )

        # Navigate back to the page we came from
        await self._navigate_back(return_url)
        return True

    async def _navigate_back(self, url: str) -> None:
        """Navigate back to a known URL after exploring a child page."""
        try:
            await self.session.call_tool("browser_navigate", {"url": url})
            await asyncio.sleep(_SHORT_WAIT_SECONDS)
        except Exception:
            self.warnings.append(f"Failed to navigate back to {url}")

    async def _capture_current_page(self, depth: int) -> str | None:
        """Capture a snapshot of the current page. Returns None on failure."""
        try:
            result = await self.session.call_tool("browser_snapshot", {})
            return redact_snapshot_text(
                extract_snapshot_text(result), self.secrets
            )
        except Exception as exc:
            self.warnings.append(f"Snapshot capture failed at depth {depth}: {exc}")
            return None

    def _log_event(self, event: DiscoveryActionEvent) -> int:
        self.context.store.append_jsonl(
            "artifacts/discovery/exploration.events.jsonl",
            event.model_dump(),
        )
        return 1

    def _emit_progress(
        self,
        *,
        status: str,
        current_url: str | None,
        current_action: str,
        latest_snapshot_summary: str | None = None,
    ) -> None:
        if self.progress_callback is None:
            return
        self.progress_callback(
            {
                "runId": self.context.run_id,
                "status": status,
                "currentUrl": current_url,
                "discoveredPages": len(self.observations),
                "discoveredLocators": self._locator_count(),
                "blockedActions": self.blocked_actions,
                "currentAction": current_action,
                "latestSnapshotSummary": latest_snapshot_summary,
                "warnings": list(self.warnings),
            }
        )

    def _locator_count(self) -> int:
        return sum(
            len(obs.visibleActions)
            + sum(len(form.get("fields", [])) for form in obs.forms)
            for obs in self.observations
        )
