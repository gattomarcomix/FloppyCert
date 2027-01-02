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

def owner_push_actor(manifest, event, env, changed_paths):
    """Owner-delegated submission, not proof of independent chat identity."""
    try:
        sender, repo = event["sender"], event["repository"]
        rid = manifest["id"]
        if not (isinstance(rid, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", rid)
                and sender["login"] == env["GITHUB_ACTOR"] == "gattomarcomix"
                and sender["id"] == repo["owner"]["id"]
                and repo["full_name"] == env["GITHUB_REPOSITORY"]
                and repo["full_name"] in {"gattomarcomix/FloppyCert"+s for s in ("", "-A", "-B", "-C")}
                and repo["fork"] is False and repo["private"] is False
                and env["GITHUB_EVENT_NAME"] == "push" and env["GITHUB_RUN_ATTEMPT"] == "1"
                and event["ref"] == "refs/heads/main" and event["forced"] is False
                and event["after"] == env["GITHUB_SHA"] == env["GITHUB_WORKFLOW_SHA"]
                and changed_paths == ["registry/fc011-line-requests/"+rid+".json"]):
            raise ValueError("FC011_INGRESS_PUSH")
        return manifest["requester"]
    except (KeyError, TypeError):
        raise ValueError("FC011_INGRESS_PUSH") from None
