#!/usr/bin/env python3
"""FC011 Public Remote Execution.

submit  → PENDING in registry
process → does NOT claim RUNNING without a run_id
receipt → terminal state + public outbox update

CERT reuses the existing SHA-pinned FC008 path.
DEV_TEST stays PENDING with classification DISPATCH_REQUIRED until a public runner accepts it.
Fail-closed. No false RUNNING. No private source published.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

REGISTRY = "registry/fc011_requests.json"
STATES = {"PENDING", "RUNNING", "PASS", "FAIL", "INFRA_FAIL", "CANCELLED"}
SERVICES = {"DEV_TEST", "CERT"}

def api(method, url, token, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request("https://api.github.com"+url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json", "Authorization": "Bearer "+token,
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "FloppyCert-FC011",
        **({"Content-Type": "application/json"} if data else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"GitHub API {method} {url}: HTTP {exc.code}") from exc

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def repo():
    return os.getenv("GITHUB_REPOSITORY", "gattomarcomix/FloppyCert")

def load():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)

def save(data, token):
    body = {"message": "chore: update FC011 request registry", "content": __import__("base64").b64encode((json.dumps(data, indent=2)+"\n").encode()).decode()}
    try:
        existing = api("GET", f"/repos/{repo()}/contents/{REGISTRY}", token)
        if existing and "sha" in existing:
            body["sha"] = existing["sha"]
    except Exception:
        pass
    api("PUT", f"/repos/{repo()}/contents/{REGISTRY}", token, body)

def publish_receipt(token, record):
    name = f"outbox/{now().replace(':','').replace('-','')}-FC011-{record.get('id')}.json"
    payload = {
        "event": "FC011_RECEIPT",
        "id": record.get("id"),
        "actor": record.get("actor"),
        "service": record.get("service"),
        "sha": record.get("sha_executed") or record.get("sha"),
        "group": record.get("group"),
        "state": record.get("state"),
        "run_id": record.get("run_id"),
        "run_url": record.get("run_url"),
        "exit_code": record.get("exit_code"),
        "classification": record.get("classification"),
        "timestamp": now(),
    }
    body = {"message": f"fc011: receipt {record.get('id')}", "content": __import__("base64").b64encode((json.dumps(payload, indent=2)+"\n").encode()).decode()}
    try:
        existing = api("GET", f"/repos/{repo()}/contents/{name}", token)
        if existing and "sha" in existing:
            body["sha"] = existing["sha"]
    except Exception:
        pass
    api("PUT", f"/repos/{repo()}/contents/{name}", token, body)
    return name

def submit(args, token):
    if args.service not in SERVICES:
        print(f"FC011_FAIL: service must be one of {sorted(SERVICES)}", file=sys.stderr)
        return 2
    if not args.sha or not args.test:
        print("FC011_FAIL: exact SHA and test id required", file=sys.stderr)
        return 2
    data = load()
    if any(r.get("id") == args.id for r in data.get("requests") or []):
        print(f"FC011_FAIL: duplicate request id {args.id}", file=sys.stderr)
        return 2
    record = {"id": args.id, "actor": args.actor, "repository": args.repo, "branch": args.branch, "sha": args.sha, "service": args.service, "test": args.test, "group": args.group, "timeout_s": args.timeout, "state": "PENDING", "created_at": now(), "run_id": None, "run_url": None, "exit_code": None, "classification": None}
    data.setdefault("requests", []).append(record)
    data["updated_at"] = now()
    save(data, token)
    print(json.dumps({"status": "PENDING", "request": record}, indent=2))
    return 0

def receipt(args, token):
    if args.state not in STATES:
        print(f"FC011_FAIL: state must be one of {sorted(STATES)}", file=sys.stderr)
        return 2
    data = load()
    found = next((r for r in data.get("requests") or [] if r.get("id") == args.id), None)
    if not found:
        print(f"FC011_FAIL: request {args.id} not found", file=sys.stderr)
        return 2
    found["state"] = args.state
    found["sha_executed"] = args.sha or found.get("sha")
    found["run_id"] = args.run
    found["run_url"] = f"https://github.com/{repo()}/actions/runs/{args.run}" if args.run else None
    found["exit_code"] = args.exit_code
    found["classification"] = args.classification
    found["updated_at"] = now()
    data["updated_at"] = now()
    save(data, token)
    path = publish_receipt(token, found)
    print(json.dumps({"status": args.state, "receipt": path, "request": found}, indent=2))
    return 0

def process(args, token):
    """Do not claim RUNNING without a run_id."""
    data = load()
    pending = [r for r in data.get("requests") or [] if r.get("state") == "PENDING"]
    print(f"FC011_PENDING={len(pending)}")
    changed = False
    for r in pending:
        if r.get("service") == "CERT":
            r["classification"] = "USE_FC008"
            r["updated_at"] = now()
            path = publish_receipt(token, r)
            print(json.dumps({"event": "FC011_CERT_USE_FC008", "id": r.get("id"), "sha": r.get("sha"), "receipt": path}))
            changed = True
        else:
            r["classification"] = "DISPATCH_REQUIRED"
            r["updated_at"] = now()
            path = publish_receipt(token, r)
            print(json.dumps({"event": "FC011_DISPATCH_REQUIRED", "id": r.get("id"), "sha": r.get("sha"), "receipt": path}))
            changed = True
        # State stays PENDING until a run_id exists. receipt() is the only path to RUNNING/PASS/FAIL.
    data["updated_at"] = now()
    if changed:
        save(data, token)
    print("FC011_PROCESS_DONE")
    return 0

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["submit", "receipt", "process"])
    parser.add_argument("--id", default="")
    parser.add_argument("--actor", default="")
    parser.add_argument("--repo", default="gattomarcomix/FloppyC")
    parser.add_argument("--branch", default="")
    parser.add_argument("--sha", default="")
    parser.add_argument("--service", default="DEV_TEST")
    parser.add_argument("--test", default="")
    parser.add_argument("--group", default="A")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--state", default="")
    parser.add_argument("--run", default="")
    parser.add_argument("--exit-code", type=int, default=None)
    parser.add_argument("--classification", default="")
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("FC011_FAIL: GITHUB_TOKEN required", file=sys.stderr)
        return 2
    if args.command == "submit":
        if not args.id:
            print("FC011_FAIL: id required", file=sys.stderr)
            return 2
        return submit(args, token)
    if args.command == "receipt":
        if not args.id:
            print("FC011_FAIL: id required", file=sys.stderr)
            return 2
        return receipt(args, token)
    return process(args, token)

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"FC011_FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
