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
