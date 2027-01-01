"""Candidate FC009 receipt index; no production wiring."""
import re

TITLE = re.compile(r"(R3|SAN|PERF) SHA ([0-9a-f]{40})")


def index_receipts(runs):
    """Build an exact-title index from a complete authoritative scan."""
    result = {}
    seen = set()
    for run in runs:
        match = TITLE.fullmatch(run.get("display_title", ""))
        if not match:
            continue
        identity = run.get("id")
        if type(identity) is not int or identity in seen:
            raise ValueError("FC009_INVALID_RECEIPT_IDENTITY")
        seen.add(identity)
        result.setdefault(match.group(0), []).append(dict(run))
    return result


def reconcile_snapshot(previous, current, *, complete=False):
    """Never infer absence or unchanged status from a partial scan."""
    if not complete:
        raise ValueError("FC009_INCOMPLETE_RECEIPT_SNAPSHOT")
    fresh = index_receipts(current)
    return fresh


def exact_receipts(index, label, sha):
    title = label + " SHA " + sha
    if not TITLE.fullmatch(title):
        raise ValueError("FC009_INVALID_GATE_IDENTITY")
    return [dict(run) for run in index.get(title, [])]


def candidate_refresh_plan(index):
    """All known runs remain mutable (rerun, deletion, title change).
    A future incremental source must cover these changes before activation.
    """
    return sorted({run["id"] for runs in index.values() for run in runs})


def apply_changes(index, changes, cursor, *, complete=False):
    """Apply a contiguous, authoritative change batch for one workflow.
    The caller must prove completeness; GitHub list pagination alone cannot.
    """
    if not complete or type(cursor) is not int or cursor < 0:
        raise ValueError("FC009_UNPROVEN_CHANGE_BATCH")
    rows = {run["id"]: dict(run) for runs in index.values() for run in runs}
    for change in changes:
        if change.get("sequence") != cursor + 1:
            raise ValueError("FC009_CHANGE_GAP")
        identity = change.get("id")
        if type(identity) is not int:
            raise ValueError("FC009_INVALID_RECEIPT_IDENTITY")
        action = change.get("action")
        if action == "delete":
            rows.pop(identity, None)
        elif action == "upsert":
            run = change["run"]
            if run.get("id") != identity:
                raise ValueError("FC009_CHANGE_ID_MISMATCH")
            rows[identity] = dict(run)
        else:
            raise ValueError("FC009_INVALID_CHANGE_ACTION")
        cursor += 1
    return index_receipts(rows.values()), cursor


def save_snapshot(path, scope, index, cursor):
    """Atomic local candidate snapshot; no authority implied by storage."""
    import json
    import os
    import tempfile
    from pathlib import Path
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"schema": 1, "scope": scope, "cursor": cursor,
            "runs": [run for runs in index.values() for run in runs]}
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as f:
            tmp = f.name
            json.dump(data, f, sort_keys=True)
        os.replace(tmp, path)
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)


def load_snapshot(path, scope):
    import json
    from pathlib import Path
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if (data.get("schema") != 1 or data.get("scope") != scope
            or type(data.get("cursor")) is not int or data["cursor"] < 0
            or not isinstance(data.get("runs"), list)):
        raise ValueError("FC009_INVALID_SNAPSHOT")
    return index_receipts(data["runs"]), data["cursor"]


def refresh_index(previous, cursor, *, changes=None, authoritative=False, full_scan):
    """Use a proven change stream or recover from a complete authoritative scan.

    R5 source-tip events alone are not a certification receipt change stream.
    The full_scan callback must raise on incomplete acquisition.
    """
    if authoritative and changes is not None:
        try:
            return (*apply_changes(previous, changes, cursor, complete=True), "incremental")
        except (ValueError, KeyError, TypeError, AttributeError):
            pass
    fresh = index_receipts(full_scan())
    # No receipt-stream cursor can be inferred from a GitHub list snapshot.
    return fresh, None, "full_scan"
