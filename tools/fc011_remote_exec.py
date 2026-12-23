#!/usr/bin/env python3
"""FC011 Public Remote Execution.

Commands:
  submit  --id <id> --actor <chat> --sha <sha> --service DEV_TEST|CERT --test <id> --group A|B|C
  receipt --id <id> --state PASS|FAIL|INFRA_FAIL|CANCELLED|RUNNING --run <run_id> --sha <sha>
  process

process lists pending requests and records a persistent status. CERT reuses the existing
SHA-pinned certification path. DEV_TEST is recorded for the competent worker.
Fail-closed. No request ends without a receipt. No private source is published.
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

def load():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)

def save(data, token, repo):
    body = {"message": "chore: update FC011 request registry", "content": __import__("base64").b64encode((json.dumps(data, indent=2)+"\n").encode()).decode()}
    try:
        existing = api("GET", f"/repos/{repo}/contents/{REGISTRY}", token)
        if existing and "sha" in existing:
            body["sha"] = existing["sha"]
    except Exception:
        pass
    api("PUT", f"/repos/{repo}/contents/{REGISTRY}", token, body)

def submit(args, token):
    if args.service not in SERVICES:
        print(f"FC011_FAIL: service must be one of {sorted(SERVICES)}", file=sys.stderr)
        return 2
    if not args.sha or not args.test:
        print("FC011_FAIL: exact SHA and test id required", file=sys.stderr)
        return 2
    data = load()
    for r in data.get("requests") or []:
        if r.get("id") == args.id:
            print(f"FC011_FAIL: duplicate request id {args.id}", file=sys.stderr)
            return 2
    record = {"id": args.id, "actor": args.actor, "repository": args.repo, "branch": args.branch, "sha": args.sha, "service": args.service, "test": args.test, "group": args.group, "timeout_s": args.timeout, "state": "PENDING", "created_at": now(), "run_id": None, "run_url": None, "exit_code": None, "classification": None}
    data.setdefault("requests", []).append(record)
    data["updated_at"] = now()
    save(data, token, os.getenv("GITHUB_REPOSITORY", "gattomarcomix/FloppyCert"))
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
    found["run_url"] = f"https://github.com/{os.getenv('GITHUB_REPOSITORY','gattomarcomix/FloppyCert')}/actions/runs/{args.run}" if args.run else None
    found["exit_code"] = args.exit_code
    found["classification"] = args.classification
    found["updated_at"] = now()
    data["updated_at"] = now()
    save(data, token, os.getenv("GITHUB_REPOSITORY", "gattomarcomix/FloppyCert"))
    print(json.dumps({"status": args.state, "request": found}, indent=2))
    return 0

def process(args, token):
    data = load()
    pending = [r for r in data.get("requests") or [] if r.get("state") == "PENDING"]
    print(f"FC011_PENDING={len(pending)}")
    for r in pending:
        r["state"] = "RUNNING"
        r["updated_at"] = now()
        r["classification"] = "ACCEPTED"
        print(json.dumps({"event": "FC011_ACCEPTED", "id": r.get("id"), "service": r.get("service"), "sha": r.get("sha"), "group": r.get("group")}))
    data["updated_at"] = now()
    if pending:
        save(data, token, os.getenv("GITHUB_REPOSITORY", "gattomarcomix/FloppyCert"))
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
