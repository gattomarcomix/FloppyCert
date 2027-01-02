"""Pure admission for authenticated ordinary LINE/PLAN DEV_TEST manifests."""
import re

def admit(manifest, actor, registry, selectors):
    """Actor must be supplied by authenticated transport, never by the manifest."""
    if not isinstance(manifest, dict) or not re.fullmatch(r"(?:LINE-[0-7]|PLAN-00[12]\.[A-D])", actor):
        raise ValueError("FC011_INGRESS_ACTOR")
    rid = manifest.get("id")
    if (not isinstance(rid, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", rid)
            or manifest.get("request_id", rid) != rid
            or manifest.get("requester") != actor
            or manifest.get("repository") != "gattomarcomix/FloppyC"
            or manifest.get("service") != "DEV_TEST"
            or manifest.get("state") != "PENDING"
            or manifest.get("source_policy", "branch_head") != "branch_head"
            or not isinstance(manifest.get("sha"), str)
            or not re.fullmatch(r"[0-9a-f]{40}", manifest["sha"])
            or manifest.get("test", "") not in selectors
            or manifest.get("test") == "patch_exec_alignment_fixture"
            or "patch_exec" in manifest):
        raise ValueError("FC011_INGRESS_CONTRACT")
    if not any(a["actor"] == actor and a["repository"] == manifest["repository"]
               and manifest.get("branch") in a["authorized_branches"]
               for a in registry["associations"]):
        raise ValueError("FC011_INGRESS_BRANCH")
    allowed = ("id", "request_id", "requester", "repository", "branch", "sha",
               "service", "test", "state", "execution", "source_policy")
    return {k: manifest[k] for k in allowed if k in manifest}

def enqueue(manifest, actor, registry, selectors, read_queue, cas_write):
    """Insert once; CAS conflicts propagate so caller can retry from fresh state."""
    row = admit(manifest, actor, registry, selectors)
    queue, version = read_queue()
    matches = [r for r in queue["requests"] if r["id"] == row["id"]]
    if matches:
        if len(matches) != 1 or any(matches[0].get(k) != v for k, v in row.items()
                                    if k != "state"):
            raise ValueError("FC011_INGRESS_ID_CONFLICT")
        return "ALREADY_PRESENT"
    updated = dict(queue, requests=[*queue["requests"], row])
    cas_write(updated, version)
    return "INSERTED"

def owner_push_actor(pointer, event, env, changed_paths):
    """Authenticate owner delegation for an opaque pointer only; never assert LINE identity."""
    try:
        sender, repo = event["sender"], event["repository"]
        rid = pointer["request_id"]
        digest = pointer["private_manifest_sha256"]
        if (set(pointer) != {"request_id", "private_manifest_sha256", "schema_version"}
                or pointer["schema_version"] != 1
                or not isinstance(rid, str)
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", rid)
                or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
                or sender["login"] != env["GITHUB_ACTOR"] or sender["login"] != "gattomarcomix"
                or sender["id"] != repo["owner"]["id"]
                or repo["full_name"] != env["GITHUB_REPOSITORY"]
                or repo["full_name"] not in {"gattomarcomix/FloppyCert"+s for s in ("", "-A", "-B", "-C")}
                or repo["fork"] is not False or repo["private"] is not False
                or env["GITHUB_EVENT_NAME"] != "push" or env["GITHUB_RUN_ATTEMPT"] != "1"
                or event["ref"] != "refs/heads/main" or event["forced"] is not False
                or event["after"] != env["GITHUB_SHA"] or env["GITHUB_SHA"] != env["GITHUB_WORKFLOW_SHA"]
                or changed_paths != ["registry/fc011-line-requests/"+rid+".json"]):
            raise ValueError("FC011_INGRESS_PUSH")
        return "OWNER_DELEGATED"
    except (KeyError, TypeError):
        raise ValueError("FC011_INGRESS_PUSH") from None


def build_synthetic_receipt(row, run):
    """Build a terminal DEV_TEST receipt only from exact request/run evidence."""
    if (not isinstance(row, dict) or row.get("service") != "DEV_TEST"
            or row.get("state") not in ("PASS", "FAIL", "CANCELLED", "INFRA_FAIL")
            or not re.fullmatch(r"[0-9a-f]{40}", row.get("sha", ""))
            or not isinstance(row.get("id"), str)
            or not isinstance(run, dict) or run.get("head_sha") != row["sha"]
            or run.get("request_id") != row["id"]
            or run.get("status") != "completed"
            or run.get("conclusion") not in ("success", "failure", "cancelled")):
        raise ValueError("FC011_RECEIPT_EVIDENCE")
    expected = {"success": "PASS", "failure": "FAIL", "cancelled": "CANCELLED"}
    state = expected[run["conclusion"]]
    if row["state"] != state:
        raise ValueError("FC011_RECEIPT_STATE")
    return {"request_id": row["id"], "service": "DEV_TEST", "sha": row["sha"],
            "requester": row["requester"], "run_id": run["run_id"],
            "state": state, "test": row["test"], "branch": row["branch"],
            "evidence": [{"run_id": run["run_id"], "head_sha": run["head_sha"],
                          "status": run["status"], "conclusion": run["conclusion"]}]}
