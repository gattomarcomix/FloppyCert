#!/usr/bin/env python3
"""Automatic fan-out of IHR RECONCILIATION_READY events.

Scans FloppyChat outboxes for new READY manifests and copies them
into the inboxes of the declared recipients. Idempotent.
"""
import json
import os
import urllib.error
import urllib.request

CHAT = "gattomarcomix/FloppyChat"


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
            "User-Agent": "FloppyCert-ihr-fanout",
            **({"Content-Type": "application/json"} if data is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise RuntimeError(f"GitHub API {method} {url}: HTTP {exc.code}") from exc


def list_dir(token, path):
    result = api("GET", f"/repos/{CHAT}/contents/{path}", token)
    if not isinstance(result, list):
        return []
    return [item for item in result if item.get("type") == "file" and item["name"].endswith(".json")]


def file_exists(token, path):
    return api("GET", f"/repos/{CHAT}/contents/{path}", token) is not None


def get_json(token, path):
    item = api("GET", f"/repos/{CHAT}/contents/{path}", token)
    if not item or "content" not in item:
        return None
    import base64
    return json.loads(base64.b64decode(item["content"]))


def put_file(token, path, content, message):
    body = {
        "message": message,
        "content": __import__("base64").b64encode(content.encode("utf-8")).decode("ascii"),
    }
    existing = api("GET", f"/repos/{CHAT}/contents/{path}", token)
    if existing and "sha" in existing:
        body["sha"] = existing["sha"]
    api("PUT", f"/repos/{CHAT}/contents/{path}", token, body)


def fanout(token):
    """Scan outboxes and fan READY events to recipient inboxes. Returns number of copies made."""
    copies = 0
    # Discover outbox directories (outbox/LINE-N or outbox/PLAN-...)
    root = api("GET", f"/repos/{CHAT}/contents/outbox", token)
    if not isinstance(root, list):
        print("IHR_FANOUT no outbox directory")
        return 0

    for entry in root:
        if entry.get("type") != "dir":
            continue
        issuer_dir = entry["path"]
        for item in list_dir(token, issuer_dir):
            path = item["path"]
            try:
                event = get_json(token, path)
            except Exception:
                continue
            if not event or event.get("event") != "RECONCILIATION_READY":
                continue
            recipients = event.get("recipients") or []
            event_id = event.get("id", item["name"])
            for recip in recipients:
                dest = f"inbox/{recip}/{item['name']}"
                if file_exists(token, dest):
                    continue
                # Normalize the copy for the recipient inbox
                copy = dict(event)
                copy["to"] = [recip]
                put_file(
                    token,
                    dest,
                    json.dumps(copy, indent=2) + "\n",
                    f"IHR: fan-out RECONCILIATION_READY {event_id} to {recip}",
                )
                print(f"IHR_FANOUT_COPIED {path} -> {dest}")
                copies += 1
    print(f"IHR_FANOUT_COPIES={copies}")
    return copies


if __name__ == "__main__":
    token = os.environ.get("FLOPPYCHAT_TOKEN") or os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("no token")
    fanout(token)
