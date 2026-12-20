#!/usr/bin/env python3
"""Schedule SHA-pinned FloppyC R3 pilots from public FloppyCert runners.

Only a published SHA is dispatched. A dispatch is not a certification.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SOURCE = "gattomarcomix/FloppyC"
DEST = "gattomarcomix/FloppyCert"
WORKFLOW = "floppyc-private-pilot.yml"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
RUN_RE = re.compile(r"^R3 SHA ([0-9a-f]{40})$")
MAX_NEW = 4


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
            "User-Agent": "FloppyCert-federated-poller",
            **({"Content-Type": "application/json"} if data is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        # Never echo request headers or credentials.
        raise RuntimeError(f"GitHub API {method} {url}: HTTP {exc.code}") from exc


def pages(url, token, limit):
    for page in range(1, limit + 1):
        sep = "&" if "?" in url else "?"
        result = api("GET", f"{url}{sep}per_page=100&page={page}", token)
        if isinstance(result, list):
            items = result
        else:
            items = result.get("workflow_runs", [])
        yield from items
        if len(items) < 100:
            break


def eligible(name):
    return (
        name.startswith("line/")
        or name.startswith("plan/")
        or name in (
            "ci/group-a-core-executors",
            "ci/group-b-platform-native",
            "ci/group-c-abi-ffi",
        )
        or name.startswith("ci/plan002-")
        or name.startswith("ci/fci-")
    )


def priority(name):
    if name.startswith("ci/group-"):
        return (0, name)
    if name.startswith("ci/plan002-") or name.startswith("ci/fci-"):
        return (1, name)
    if name.startswith("line/"):
        return (2, name)
    return (3, name)


def fair_order(branches, run_number):
    """Rotate the bounded dispatch window so later-priority branches progress."""
    ordered = sorted(branches, key=lambda b: priority(b["name"]))
    if not ordered:
        return ordered
    start = (int(run_number) * MAX_NEW) % len(ordered)
    return ordered[start:] + ordered[:start]


def main():
    source_token = os.environ.get("FLOPPYC_REPO_TOKEN", "")
    dest_token = os.environ.get("GITHUB_TOKEN", "")
    if not source_token or not dest_token:
        raise RuntimeError("BLOCKED_AUTH: FLOPPYC_REPO_TOKEN or GITHUB_TOKEN absent")

    branches = [
        b for b in pages(f"/repos/{SOURCE}/branches", source_token, 20)
        if eligible(b["name"])
    ]
    run_number = int(os.environ.get("FLOPPYC_POLL_RUN_NUMBER", "0"))
    branches = fair_order(branches, run_number)
    print(f"FEDERATED_BRANCHES_FOUND={len(branches)}")
    if branches:
        print(f"POLL_ROTATION_START={(run_number * MAX_NEW) % len(branches)}")

    known = set()
    for run in pages(
        f"/repos/{DEST}/actions/workflows/{WORKFLOW}/runs", dest_token, 20
    ):
        match = RUN_RE.fullmatch(run.get("display_title", ""))
        if match:
            known.add(match.group(1))

    dispatched = 0
    for branch in branches:
        name = branch["name"]
        sha = branch["commit"]["sha"]
        if not SHA_RE.fullmatch(sha):
            raise RuntimeError(f"BLOCKED_INVALID_SHA branch={name}")
        if sha in known:
            print(f"ALREADY_REQUESTED branch={name} sha={sha}")
            continue
        if dispatched >= MAX_NEW:
            print("DEFERRED_RATE_LIMIT remaining candidates will be checked next poll")
            break
        api(
            "POST",
            f"/repos/{DEST}/actions/workflows/{WORKFLOW}/dispatches",
            dest_token,
            {"ref": "main", "inputs": {"source_sha": sha}},
        )
        print(f"DISPATCH_ACCEPTED branch={name} sha={sha} gate=R3_ONLY")
        known.add(sha)
        dispatched += 1
        time.sleep(2)

    print(f"NEW_DISPATCHES={dispatched}")
    print("CERTIFICATION_STATUS=NOT_RUN (check individual FloppyCert runs)")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FEDERATED_POLL_FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
