"""Normalize GitHub workflow_run notifications as non-authoritative refresh hints."""
import re

WORKFLOWS = {
    ".github/workflows/floppyc-private-pilot.yml": "R3",
    ".github/workflows/floppyc-san-gate-experimental.yml": "SAN",
    ".github/workflows/floppyc-perf-gate-experimental.yml": "PERF",
}
FLEET = {"gattomarcomix/FloppyCert" + suffix for suffix in ("", "-A", "-B", "-C")}


def normalize(event):
    repo = event["repository"]["full_name"]
    run = event["workflow_run"]
    action = event["action"]
    path = run["path"]
    if repo not in FLEET or path not in WORKFLOWS:
        raise ValueError("FC009_UNEXPECTED_EVENT_SCOPE")
    if action not in ("requested", "in_progress", "completed"):
        raise ValueError("FC009_UNEXPECTED_EVENT_ACTION")
    identity, attempt = run["id"], run["run_attempt"]
    if type(identity) is not int or identity <= 0 or type(attempt) is not int or attempt <= 0:
        raise ValueError("FC009_INVALID_RUN_ID")
    title = run.get("display_title", "")
    match = re.fullmatch(WORKFLOWS[path] + r" SHA ([0-9a-f]{40})", title)
    return {"schema": 1, "repository": repo, "workflow": path,
            "run_id": identity, "attempt": attempt, "action": action,
            "source_sha": match.group(1) if match else None,
            "authoritative": False, "requires_reconciliation": True}
