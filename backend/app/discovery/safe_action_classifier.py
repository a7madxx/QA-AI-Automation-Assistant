from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyDecision:
    decision: str
    reason: str


_DEFAULT_BLOCKED_PATTERNS = (
    "delete",
    "remove",
    "logout",
    "publish",
    "approve",
    "disable",
    "revoke",
    "permanent",
    "final",
)

_MUTATING_PATTERNS = (
    "add",
    "assign",
    "create",
    "edit",
    "import",
    "invite",
    "new",
    "save",
    "send",
    "submit",
    "update",
    "upload",
    "إضافة",
    "ارسال",
    "إرسال",
    "تعديل",
    "حفظ",
    "رفع",
    "انشاء",
    "إنشاء",
)

_SAFE_BUTTON_PATTERNS = (
    "back",
    "details",
    "download",
    "export",
    "filter",
    "next",
    "open",
    "previous",
    "refresh",
    "search",
    "sort",
    "view",
    "عرض",
    "بحث",
    "تصفية",
    "تنزيل",
    "رجوع",
)

_AUTH_PATTERNS = (
    "login",
    "log in",
    "sign in",
    "signin",
    "دخول",
)


class SafeActionClassifier:
    def __init__(
        self,
        *,
        safe_mode: bool,
        blocked_patterns: list[str],
        conditional_rules: list[dict],
    ) -> None:
        self.safe_mode = safe_mode
        self.blocked_patterns = [pattern.lower() for pattern in blocked_patterns]
        self.conditional_rules = conditional_rules

    def classify(
        self,
        label: str,
        context: str = "",
        *,
        element_type: str | None = None,
        local_context: str | None = None,
    ) -> SafetyDecision:
        """Classify one candidate action.

        ``local_context`` is the preferred way to supply surrounding text.
        The legacy ``context`` parameter is accepted for backward compatibility
        but must not be combined with ``local_context`` — doing so raises
        ``ValueError`` to prevent silent priority confusion.

        Conditional allow rules intentionally use only the element-local context.
        Passing a full page snapshot as context must not allow a nearby unsafe
        action just because unrelated page text contains the allow pattern.
        """
        if context and local_context is not None:
            raise ValueError(
                "Provide either 'context' or 'local_context', not both. "
                "'local_context' is preferred; 'context' is deprecated."
            )

        label_text = label.strip()
        if not label_text:
            return SafetyDecision("unknown", "Empty action label.")

        surrounding = local_context if local_context is not None else context
        local_text = f"{label_text} {surrounding}".lower()
        label_lower = label_text.lower()

        for rule in self.conditional_rules:
            action_pattern = str(rule.get("actionTextPattern", "")).lower()
            allow_pattern = str(rule.get("allowWhenTextPattern", "")).lower()
            if action_pattern and _contains_pattern(local_text, action_pattern):
                if allow_pattern and _contains_pattern(local_text, allow_pattern):
                    return SafetyDecision("allowed", str(rule.get("description", "Conditional allow")))
                return SafetyDecision(
                    "blocked",
                    f"Action '{action_pattern}' is allowed only when '{allow_pattern}' is present.",
                )

        for pattern in [*self.blocked_patterns, *_DEFAULT_BLOCKED_PATTERNS]:
            if pattern and _contains_pattern(local_text, pattern):
                return SafetyDecision("blocked", f"Blocked by policy pattern: {pattern}")

        if _contains_any(label_lower, _AUTH_PATTERNS):
            return SafetyDecision("allowed", "Authentication action allowed.")

        if _contains_any(label_lower, _MUTATING_PATTERNS):
            if self.safe_mode:
                return SafetyDecision(
                    "requires_confirmation",
                    "Potentially state-changing action requires confirmation in safe mode.",
                )
            return SafetyDecision("allowed", "State-changing action allowed because safe mode is off.")

        if not self.safe_mode:
            return SafetyDecision("allowed", "Allowed because safe mode is off.")

        if element_type in {"link", "menuitem", "tab", "treeitem"}:
            return SafetyDecision("allowed", "Read/navigation element allowed by safe discovery policy.")

        if _contains_any(label_lower, _SAFE_BUTTON_PATTERNS):
            return SafetyDecision("allowed", "Known read-only button allowed by safe discovery policy.")

        return SafetyDecision("unknown", "Unknown action blocked in safe mode.")


def _contains_any(text: str, patterns: tuple[str, ...]) -> bool:
    return any(_contains_pattern(text, pattern) for pattern in patterns)


def _contains_pattern(text: str, pattern: str) -> bool:
    if not pattern:
        return False
    if pattern.isascii():
        escaped = re.escape(pattern.lower())
        return re.search(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", text) is not None
    return pattern.lower() in text
