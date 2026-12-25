#!/usr/bin/env python3
"""FC009: detect certified PLAN baselines and issue a binding realignment order.

The notification is a binding order: the LINE must realign on its next turn.
No merges are performed from this public runner.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

SOURCE = "gattomarcomix/FloppyC"
HUB = "gattomarcomix/FloppyCert"
FLEET = [HUB] + [HUB + "-" + c for c in "ABC"]
DEST = os.getenv("FC_WORKER", HUB)

PLAN_TO_LINES = {
    "A": ["1", "2", "4"],
    "B": ["3", "5", "6"],
    "C": [],
}

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
RUN_RE_R3 = re.compile(r"^R3 SHA ([0-9a-f]{40})$")


def api(method, url, token, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com" + url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FC009-binding",
            **({"Content-Type": "application/json"} if data is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            import io
            with io.TextIOWrapper(resp, encoding="utf-8") as stream:
                return json.load(stream)
    except urllib.error.HTTPError as exc:
        remaining = exc.headers.get("X-RateLimit-Remaining", "unknown")
        reset = exc.headers.get("X-RateLimit-Reset", "unknown")
        retry = exc.headers.get("Retry-After", "unknown")
        raise RuntimeError(f"GitHub API {method} {url}: HTTP {exc.code}; "
                           f"rate_remaining={remaining} rate_reset={reset} retry_after={retry}") from exc


def pages(url, token, limit=None):
    page = 1
    while True:
        sep = "&" if "?" in url else "?"
        result = api("GET", f"{url}{sep}per_page=100&page={page}", token)
        items = result if isinstance(result, list) else result.get("workflow_runs", [])
        yield from items
        if len(items) < 100:
            break
        page += 1


def gate_pass(runs, label, sha):
    """Require exact-SHA, completed PASS receipts; missing/active/failing is not PASS."""
    title = f"{label} SHA {sha}"
    matched = [run for run in runs if run.get("display_title") == title]
    return gate_state(matched, label, sha) == "PASS"


def gate_state(runs, label, sha):
    """Classify exact-SHA receipts independently of gate applicability."""
    if not SHA_RE.fullmatch(sha) or label not in ("R3", "SAN", "PERF"):
        raise ValueError("FC009_INVALID_GATE_IDENTITY")
    matched = [run for run in runs if run.get("display_title") == f"{label} SHA {sha}"]
    if any(run.get("status") == "completed" and run.get("conclusion") == "failure"
           for run in matched):
        return "FAIL"
    if matched and all(run.get("status") == "completed" and run.get("conclusion") == "success"
                       for run in matched):
        return "PASS"
    return "UNKNOWN"


def resolve_qualified_registry(registry, source_token):
    """Resolve canonical qualified entries without silently overwriting conflicts."""
    if registry.get("schema_version") != 1 or not isinstance(registry.get("plans"), dict):
        raise RuntimeError("FC009_INVALID_CANONICAL_REGISTRY")
    qualified = {}
    for entry in registry["plans"].values():
        if entry.get("qualification") != "QUALIFIED":
            continue
        candidate = entry.get("qualified_sha")
        branch = entry.get("branch")
        if not isinstance(branch, str) or not branch.startswith("plan/001-"):
            raise RuntimeError("FC009_INVALID_CANONICAL_BRANCH")
        if branch in qualified:
            raise RuntimeError("FC009_DUPLICATE_CANONICAL_BRANCH")
        if not isinstance(candidate, str) or not re.fullmatch(r"[0-9a-f]{7,40}", candidate):
            raise RuntimeError("FC009_INVALID_CANONICAL_SHA")
        resolved = api("GET", f"/repos/{SOURCE}/commits/{candidate}", source_token)["sha"]
        if not SHA_RE.fullmatch(resolved) or not resolved.startswith(candidate):
            raise RuntimeError("FC009_INVALID_CANONICAL_SHA")
        qualified[branch] = resolved
    return qualified


def main():
    if DEST not in FLEET:
        raise RuntimeError("FC009_BLOCKED_UNKNOWN_DESTINATION")
    source_token = os.environ.get("FLOPPYC_REPO_TOKEN", "")
    dest_token = os.environ.get("GITHUB_TOKEN", "")
    if not source_token or not dest_token:
        raise RuntimeError("BLOCKED_AUTH")

    r3_receipts = {}
    for peer in FLEET:
        for run in pages(f"/repos/{peer}/actions/workflows/floppyc-private-pilot.yml/runs", dest_token, 3):
            match = RUN_RE_R3.fullmatch(run.get("display_title", ""))
            if match:
                r3_receipts.setdefault(match.group(1), []).append(run)
    success_shas = {sha for sha, runs in r3_receipts.items()
                    if gate_pass(runs, "R3", sha)}

    print(f"FC009_CERTIFIED_SHAS={len(success_shas)}")

    branches = list(pages(f"/repos/{SOURCE}/branches", source_token, 10))
    plan_baselines = {}
    gate_history = {}

    def gate_runs(peer, gate):
        key = (peer, gate)
        if key not in gate_history:
            gate_history[key] = list(pages(f"/repos/{peer}/actions/workflows/floppyc-{gate.lower()}-gate-experimental.yml/runs", dest_token, 2))
        return gate_history[key]

    import base64
    registry_file = api("GET", f"/repos/{HUB}/contents/registry/qualified_baselines.json", dest_token)
    registry = json.loads(base64.b64decode(registry_file["content"]))
    qualified = resolve_qualified_registry(registry, source_token)

    for b in branches:
        name = b["name"]
        sha = b["commit"]["sha"]
        if not name.startswith("plan/001-"):
            continue
        if not SHA_RE.fullmatch(sha):
            continue
        if name.startswith("plan/001-a") or name.startswith("plan/001-b"):
            group = "A"
        elif name.startswith("plan/001-c") or name.startswith("plan/001-d"):
            group = "C"
        else:
            continue
        if qualified.get(name) != sha:
            continue
        if sha in success_shas:
            # Additional qualification: no SAN/PERF FAIL on this SHA
            # (Domain gates A021/B011 require per-PLAN logic; not enforced here yet)
            san_fail = False
            perf_fail = False
            for peer in FLEET:
                for run in gate_runs(peer, "SAN"):
                    if run.get("display_title") == f"SAN SHA {sha}" and run.get("conclusion") == "failure":
                        san_fail = True
                for run in gate_runs(peer, "PERF"):
                    if run.get("display_title") == f"PERF SHA {sha}" and run.get("conclusion") == "failure":
                        perf_fail = True
            if san_fail or perf_fail:
                print(f"FC009_SKIP_UNQUALIFIED plan={name} sha={sha} san_fail={san_fail} perf_fail={perf_fail}")
                continue
            plan_baselines.setdefault(group, []).append((name, sha))

    notifications = []
    # LINE 1: canonical incremental policy, independent of PLAN B HOLD.
    policy = registry.get("line_alignment_policy", {}).get("1", {})
    incremental = policy.get("mode") == "INCREMENTAL"
    if incremental:
        for key in policy["acquire_when_qualified"]:
            entry = registry["plans"][key]
            if entry.get("qualification") != "QUALIFIED":
                continue
            candidate = entry["qualified_sha"]
            commit = api("GET", f"/repos/{SOURCE}/commits/{candidate}", source_token)
            sha = commit["sha"]
            if not SHA_RE.fullmatch(sha) or not sha.startswith(candidate):
                raise RuntimeError("FC009_INVALID_CANONICAL_SHA")
            if sha not in success_shas:
                print(f"FC009_CANONICAL_R3_NOT_VISIBLE {key} {sha}")
                continue
            failed = any(run.get("display_title") == f"{gate} SHA {sha}" and run.get("conclusion") == "failure" for peer in FLEET for gate in ("SAN", "PERF") for run in gate_runs(peer, gate))
            if failed:
                print(f"FC009_CANONICAL_GATE_FAIL {key} {sha}")
                continue
            notifications.append(f"FC009 BINDING ORDER: LINE 1 acquire canonical PLAN {key} {sha} incrementally; PLAN B HOLD does not block A or CORE after A acquisition. Preserve history, merge, manifest, FC008. Integration promotion requires A+B and all gates.")
    for group, baselines in plan_baselines.items():
        lines = [n for n in PLAN_TO_LINES.get(group, []) if not (incremental and n == "1")]
        for plan_name, plan_sha in baselines:
            print(f"FC009_BASELINE group={group} plan={plan_name} sha={plan_sha}")
            line_list = ", ".join(f"line/{n}-*" for n in lines) if lines else "(none)"
            msg = (
                f"FC009 BINDING ORDER: {plan_name} certified baseline {plan_sha}.\n"
                f"LINE {line_list} MUST realign on its next turn.\n"
                f"Failure to realign before the next productive commit is a protocol violation."
            )
            print(f"FC009_NOTIFY {msg.replace(chr(10), ' | ')}")
            notifications.append(msg)

    if notifications and DEST in FLEET:
        body = "\n\n".join(notifications)
        body += "\n\n---\nFCP v1.19 — hierarchical alignment is mandatory. This notice is a binding order. LINE owner realigns. No automatic merge."
        try:
            api("POST", f"/repos/{DEST}/issues/1/comments", dest_token, {"body": body})
            print(f"FC009_ISSUE_COMMENT_POSTED repo={DEST}")
        except Exception as exc:
            print(f"FC009_ISSUE_COMMENT_FAILED {type(exc).__name__}", file=sys.stderr)
            raise

    print(f"FC009_NOTIFICATIONS={len(notifications)}")
    print("FC009_STATUS=BINDING_ORDER_ISSUED" if notifications and DEST in FLEET else "FC009_STATUS=NO_ORDER")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FC009_FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
