from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.schemas.discovery import DOMObservation


REF_RE = re.compile(r"\[ref=(e\d+)\]")
URL_RE = re.compile(r"- Page URL: (?P<url>.+)")
TITLE_RE = re.compile(r"- Page Title: (?P<title>.+)")
HEADING_RE = re.compile(r'heading "([^"]+)"')
BUTTON_RE = re.compile(r'button "([^"]+)" .*?\[ref=(e\d+)\]')
TEXTBOX_RE = re.compile(r'textbox "([^"]+)" \[ref=(e\d+)\]')
TABLE_RE = re.compile(r'table "([^"]+)"')
LINK_RE = re.compile(r'link "([^"]+)".*?\[ref=(e\d+)\]')
TAB_RE = re.compile(r'tab "([^"]+)".*?\[ref=(e\d+)\]')
ACTIVE_TAB_RE = re.compile(r'tab "([^"]+)".*?(?:selected|aria-selected=true)', re.IGNORECASE)
MENUITEM_RE = re.compile(r'menuitem "([^"]+)".*?\[ref=(e\d+)\]')
TREEITEM_RE = re.compile(r'treeitem "([^"]+)".*?\[ref=(e\d+)\]')
NAV_RE = re.compile(r'navigation "([^"]+)"')
DIALOG_RE = re.compile(r'(?:dialog|alertdialog) "([^"]+)"', re.IGNORECASE)
CURSOR_POINTER_RE = re.compile(r'generic "([^"]+)".*?\[ref=(e\d+)\].*?\[cursor=pointer\]')


@dataclass(frozen=True)
class SnapshotRefs:
    textboxes: list[tuple[str, str]]
    buttons: list[tuple[str, str]]
    links: list[tuple[str, str]] = field(default_factory=list)
    tabs: list[tuple[str, str]] = field(default_factory=list)
    menuitems: list[tuple[str, str]] = field(default_factory=list)
    treeitems: list[tuple[str, str]] = field(default_factory=list)

    @property
    def navigable_elements(self) -> list[tuple[str, str, str]]:
        """Return all elements that might lead to a new page/view.

        Returns (label, ref, element_type) tuples, prioritised in the order:
        links → menuitems → tabs → treeitems → buttons.
        """
        result: list[tuple[str, str, str]] = []
        for label, ref in self.links:
            result.append((label, ref, "link"))
        for label, ref in self.menuitems:
            result.append((label, ref, "menuitem"))
        for label, ref in self.tabs:
            result.append((label, ref, "tab"))
        for label, ref in self.treeitems:
            result.append((label, ref, "treeitem"))
        for label, ref in self.buttons:
            result.append((label, ref, "button"))
        return result


def extract_snapshot_text(result) -> str:
    parts: list[str] = []
    for content in getattr(result, "content", []):
        text = getattr(content, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


def parse_url(snapshot_text: str) -> str:
    match = URL_RE.search(snapshot_text)
    return match.group("url").strip() if match else ""


def parse_title(snapshot_text: str) -> str | None:
    match = TITLE_RE.search(snapshot_text)
    return match.group("title").strip() if match else None


def parse_active_tab(snapshot_text: str) -> str | None:
    match = ACTIVE_TAB_RE.search(snapshot_text)
    if match:
        return match.group(1).strip()
    return None


def parse_modals(snapshot_text: str) -> list[dict[str, str]]:
    return [{"label": label.strip(), "role": "dialog"} for label in DIALOG_RE.findall(snapshot_text)]


def local_context_for_ref(snapshot_text: str, ref: str, *, window: int = 2) -> str:
    lines = snapshot_text.splitlines()
    needle = f"[ref={ref}]"
    for index, line in enumerate(lines):
        if needle not in line:
            continue
        start = max(0, index - window)
        end = min(len(lines), index + window + 1)
        return "\n".join(part.strip() for part in lines[start:end] if part.strip())
    return ""


def parse_refs(snapshot_text: str) -> SnapshotRefs:
    return SnapshotRefs(
        textboxes=[(name, ref) for name, ref in TEXTBOX_RE.findall(snapshot_text)],
        buttons=[(name, ref) for name, ref in BUTTON_RE.findall(snapshot_text)],
        links=[(name, ref) for name, ref in LINK_RE.findall(snapshot_text)],
        tabs=[(name, ref) for name, ref in TAB_RE.findall(snapshot_text)],
        menuitems=[(name, ref) for name, ref in MENUITEM_RE.findall(snapshot_text)],
        treeitems=[(name, ref) for name, ref in TREEITEM_RE.findall(snapshot_text)],
    )


def observation_from_snapshot(
    *,
    state_id: str,
    role_id: str,
    snapshot_text: str,
    raw_snapshot_path: str,
) -> DOMObservation:
    """Parse a raw MCP snapshot into a validated DOMObservation model.

    Returns a Pydantic model so schema validation happens at creation time.
    Call .model_dump() when you need a plain dict for JSON serialization.
    """
    refs = parse_refs(snapshot_text)
    headings = HEADING_RE.findall(snapshot_text)
    nav_names = NAV_RE.findall(snapshot_text)

    visible_actions: list[dict[str, str]] = []
    for label, ref in refs.buttons:
        visible_actions.append({
            "label": label,
            "role": "button",
            "candidateLocator": f"page.getByRole('button', {{ name: {label!r} }})",
            "ref": ref,
        })
    for label, ref in refs.links:
        visible_actions.append({
            "label": label,
            "role": "link",
            "candidateLocator": f"page.getByRole('link', {{ name: {label!r} }})",
            "ref": ref,
        })
    for label, ref in refs.menuitems:
        visible_actions.append({
            "label": label,
            "role": "menuitem",
            "candidateLocator": f"page.getByRole('menuitem', {{ name: {label!r} }})",
            "ref": ref,
        })

    forms = []
    if refs.textboxes:
        forms.append(
            {
                "name": "Detected form",
                "fields": [
                    {
                        "label": label,
                        "role": "textbox",
                        "candidateLocator": f"page.getByRole('textbox', {{ name: {label!r} }})",
                        "ref": ref,
                    }
                    for label, ref in refs.textboxes
                ],
            }
        )

    tabs = [
        {"label": label, "ref": ref}
        for label, ref in refs.tabs
    ]

    return DOMObservation(
        stateId=state_id,
        url=parse_url(snapshot_text),
        roleId=role_id,
        pageTitle=parse_title(snapshot_text),
        headings=headings,
        visibleActions=visible_actions,
        forms=forms,
        tables=[{"name": name, "columns": []} for name in TABLE_RE.findall(snapshot_text)],
        tabs=tabs,
        modals=parse_modals(snapshot_text),
        navigationRegions=nav_names,
        classificationHints=classify_snapshot(snapshot_text),
        rawSnapshotPath=raw_snapshot_path,
    )


def classify_snapshot(snapshot_text: str) -> list[str]:
    lowered = snapshot_text.lower()
    hints: list[str] = []
    if "auth/sign-in" in lowered or "login" in lowered or "sign-in" in lowered:
        hints.append("auth")
    if "textbox" in lowered:
        hints.append("form")
    if "table" in lowered:
        hints.append("data-table")
    if "tab" in lowered:
        hints.append("tabs")
    if "dialog" in lowered or "alertdialog" in lowered:
        hints.append("modal")
    if "button" in lowered:
        hints.append("visible-actions")
    if not hints:
        hints.append("unknown")
    return hints


def redact_snapshot_text(snapshot_text: str, secrets: list[str]) -> str:
    redacted = snapshot_text
    for secret in secrets:
        if secret:
            redacted = redacted.replace(secret, "[REDACTED]")
    return redacted
