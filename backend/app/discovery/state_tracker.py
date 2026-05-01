"""State tracking for deep navigation discovery.

Maintains a registry of visited states, computes state identity keys,
enforces depth limits, and detects navigation loops.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any


def compute_state_key(
    *,
    url: str,
    headings: list[str],
    role_id: str,
    modal: str | None = None,
    active_tab: str | None = None,
    entity_context: str | None = None,
) -> str:
    """Build a stable state identity from structural signals.

    Per the blueprint (MD 07 §7), a state is identified by:
    route + heading + role + modal + tab + entity context.
    """
    route = _normalise_route(url)
    heading_sig = "|".join(headings[:3]) if headings else ""
    parts = [route, heading_sig, role_id, modal or "", active_tab or "", entity_context or ""]
    raw = "::".join(parts)
    short_hash = hashlib.sha256(raw.encode()).hexdigest()[:12]
    slug = route.replace("/", "-").strip("-") or "root"
    return f"STATE-{slug}-{short_hash}".upper()


def _normalise_route(url: str) -> str:
    """Extract path from URL, strip known language prefix and trailing slash."""
    from urllib.parse import urlparse

    path = urlparse(url).path.rstrip("/")
    parts = path.split("/")
    # Only strip recognised language/locale prefixes, not arbitrary short segments
    _LANGUAGE_CODES = frozenset({
        "ar", "en", "fr", "de", "es", "it", "pt", "ru", "zh", "ja", "ko",
        "tr", "nl", "pl", "sv", "da", "no", "fi", "he", "hi", "th", "vi",
        "en-us", "en-gb", "en-au", "ar-sa", "ar-eg", "fr-fr", "de-de",
        "es-es", "pt-br", "zh-cn", "zh-tw", "ja-jp", "ko-kr",
    })
    if len(parts) > 1 and parts[1].lower() in _LANGUAGE_CODES:
        path = "/" + "/".join(parts[2:])
    return path or "/"


@dataclass
class VisitedState:
    """Record of a page state that was visited during discovery."""
    state_id: str
    url: str
    depth: int
    visit_count: int = 1
    snapshot_path: str | None = None
    navigable_count: int = 0
    explored_refs: set[str] = field(default_factory=set)


class StateTracker:
    """Tracks discovered states and enforces exploration bounds."""

    def __init__(
        self,
        *,
        max_depth: int = 4,
        max_visits_per_state: int = 2,
        max_total_states: int = 100,
        max_total_actions: int = 300,
    ) -> None:
        self.max_depth = max_depth
        self.max_visits_per_state = max_visits_per_state
        self.max_total_states = max_total_states
        self.max_total_actions = max_total_actions

        self._states: dict[str, VisitedState] = {}
        self._action_count: int = 0
        self._navigation_stack: list[str] = []

    @property
    def discovered_state_count(self) -> int:
        return len(self._states)

    @property
    def total_action_count(self) -> int:
        return self._action_count

    @property
    def visited_states(self) -> dict[str, VisitedState]:
        return dict(self._states)

    def register_state(
        self,
        state_id: str,
        url: str,
        depth: int,
        navigable_count: int = 0,
    ) -> VisitedState:
        """Register or update a visited state. Returns the state record."""
        if state_id in self._states:
            self._states[state_id].visit_count += 1
        else:
            self._states[state_id] = VisitedState(
                state_id=state_id,
                url=url,
                depth=depth,
                navigable_count=navigable_count,
            )
        return self._states[state_id]

    def mark_explored(self, state_id: str, ref: str) -> None:
        """Mark a specific element as explored within a state."""
        if state_id in self._states:
            self._states[state_id].explored_refs.add(ref)

    def is_explored(self, state_id: str, ref: str) -> bool:
        """Check if a specific element was already explored."""
        state = self._states.get(state_id)
        return state is not None and ref in state.explored_refs

    def increment_action(self) -> None:
        self._action_count += 1

    def should_visit(self, state_id: str, depth: int) -> tuple[bool, str]:
        """Decide if we should visit/explore a state.

        Returns (allowed, reason).
        """
        if depth > self.max_depth:
            return False, f"Max depth ({self.max_depth}) exceeded"

        if self._action_count >= self.max_total_actions:
            return False, f"Action budget ({self.max_total_actions}) exhausted"

        if len(self._states) >= self.max_total_states:
            if state_id not in self._states:
                return False, f"State budget ({self.max_total_states}) exhausted"

        existing = self._states.get(state_id)
        if existing and existing.visit_count >= self.max_visits_per_state:
            return False, f"State visited max times ({self.max_visits_per_state})"

        return True, "allowed"

    def should_stop(self) -> tuple[bool, str]:
        """Check global stopping conditions."""
        if self._action_count >= self.max_total_actions:
            return True, f"Action budget exhausted ({self._action_count}/{self.max_total_actions})"
        if len(self._states) >= self.max_total_states:
            return True, f"State budget exhausted ({len(self._states)}/{self.max_total_states})"
        return False, ""

    def push_navigation(self, state_id: str) -> None:
        self._navigation_stack.append(state_id)

    def pop_navigation(self) -> str | None:
        return self._navigation_stack.pop() if self._navigation_stack else None

    @property
    def current_depth(self) -> int:
        return len(self._navigation_stack)

    def summary(self) -> dict[str, Any]:
        """Return a summary of exploration progress."""
        return {
            "discoveredStates": len(self._states),
            "totalActions": self._action_count,
            "maxDepthReached": max(
                (s.depth for s in self._states.values()), default=0
            ),
            "statesAtLimit": sum(
                1
                for s in self._states.values()
                if s.visit_count >= self.max_visits_per_state
            ),
        }
