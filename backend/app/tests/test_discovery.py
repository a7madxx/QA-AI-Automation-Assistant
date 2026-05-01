"""Quick verification of the enhanced discovery modules."""
from app.discovery.snapshot_parser import parse_refs, observation_from_snapshot
from app.discovery.state_tracker import StateTracker, compute_state_key
from app.discovery.safe_action_classifier import SafeActionClassifier

# ── 1. Test enhanced snapshot parser ─────────────────────────────
snapshot = (
    "### Page\n"
    "- Page URL: https://training-lms-fe.nawahtech.com/ar/dashboard\n"
    "- Page Title: Dashboard\n"
    "### Snapshot\n"
    "```yaml\n"
    '- navigation "Main Navigation" [ref=e5]:\n'
    '  - link "Dashboard" [ref=e10]\n'
    '  - link "Courses" [ref=e12]\n'
    '  - link "Users" [ref=e14]\n'
    '  - link "Reports" [ref=e16]\n'
    '  - link "Settings" [ref=e18]\n'
    '- heading "Welcome to Dashboard" [level=1] [ref=e20]\n'
    '- tab "Active Courses" [ref=e30]\n'
    '- tab "Recent Users" [ref=e32]\n'
    '- button "Create Course" [ref=e40]\n'
    '- button "Export" [ref=e42]\n'
    '- button "Delete Selected" [ref=e44]\n'
    '- table "Courses"\n'
    '- menuitem "Profile" [ref=e50]\n'
    '- menuitem "Logout" [ref=e52]\n'
    "```"
)

refs = parse_refs(snapshot)
assert len(refs.links) == 5, f"Expected 5 links, got {len(refs.links)}"
assert len(refs.buttons) == 3, f"Expected 3 buttons, got {len(refs.buttons)}"
assert len(refs.tabs) == 2, f"Expected 2 tabs, got {len(refs.tabs)}"
assert len(refs.menuitems) == 2, f"Expected 2 menuitems, got {len(refs.menuitems)}"

nav = refs.navigable_elements
assert len(nav) == 12, f"Expected 12 navigable, got {len(nav)}"
# Links come first in priority
assert nav[0][2] == "link", f"First should be link, got {nav[0][2]}"
print(f"[PASS] Snapshot parser: {len(refs.links)} links, {len(refs.buttons)} buttons, "
      f"{len(refs.tabs)} tabs, {len(refs.menuitems)} menuitems")

# ── 2. Test observation builder ──────────────────────────────────
obs = observation_from_snapshot(
    state_id="TEST", role_id="admin",
    snapshot_text=snapshot, raw_snapshot_path="test.md",
)
assert obs.url == "https://training-lms-fe.nawahtech.com/ar/dashboard"
assert "Welcome to Dashboard" in obs.headings
assert len(obs.visibleActions) == 10  # 5 links + 3 buttons + 2 menuitems
assert len(obs.tabs) == 2
assert "Main Navigation" in obs.navigationRegions
assert len(obs.tables) == 1
print(f"[PASS] Observation builder: {len(obs.visibleActions)} actions, "
      f"{len(obs.tabs)} tabs, {len(obs.navigationRegions)} nav regions")

# ── 3. Test state key computation ────────────────────────────────
key = compute_state_key(
    url="https://example.com/ar/dashboard",
    headings=["Welcome"],
    role_id="admin",
)
assert key.startswith("STATE-DASHBOARD-")
print(f"[PASS] State key: {key}")

# Language prefix stripping: /ar/ and /en/ should produce same key
key_en = compute_state_key(url="https://x.com/en/tasks", headings=["Tasks"], role_id="admin")
key_ar = compute_state_key(url="https://x.com/ar/tasks", headings=["Tasks"], role_id="admin")
assert key_en == key_ar, f"Lang prefix not stripped: {key_en} != {key_ar}"
print(f"[PASS] Language prefix stripping: EN and AR produce same key")

# ── 4. Test state tracker ────────────────────────────────────────
tracker = StateTracker(max_depth=3, max_visits_per_state=2, max_total_states=5, max_total_actions=10)

allowed, _ = tracker.should_visit("S1", 0)
assert allowed
tracker.register_state("S1", "/page1", 0)

allowed, _ = tracker.should_visit("S1", 0)
assert allowed  # visit_count=1, max=2
tracker.register_state("S1", "/page1", 0)

allowed, reason = tracker.should_visit("S1", 0)
assert not allowed  # visit_count=2, at max
print(f"[PASS] State tracker: max visit enforcement works ({reason})")

allowed, reason = tracker.should_visit("S-NEW", 4)
assert not allowed  # depth 4 > max_depth 3
print(f"[PASS] State tracker: depth limit works ({reason})")

tracker.mark_explored("S1", "e10")
assert tracker.is_explored("S1", "e10")
assert not tracker.is_explored("S1", "e20")
print(f"[PASS] State tracker: explored ref tracking works")

# ── 5. Test safety classifier ────────────────────────────────────
classifier = SafeActionClassifier(
    safe_mode=True,
    blocked_patterns=["logout", "publish"],
    conditional_rules=[{
        "actionTextPattern": "delete",
        "allowWhenTextPattern": "inactive",
        "description": "Allow delete only for inactive items",
    }],
)

assert classifier.classify("Logout").decision == "blocked"
assert classifier.classify("Save").decision == "requires_confirmation"
assert classifier.classify("Delete", "item is inactive").decision == "allowed"
assert classifier.classify("Delete", "active item").decision == "blocked"
print(f"[PASS] Safety classifier: all rules working")

print("\n=== ALL TESTS PASSED ===")
