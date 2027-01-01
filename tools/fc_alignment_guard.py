#!/usr/bin/env python3
"""Read-only cross-repository infrastructure alignment audit."""
import json
import os
import sys
import urllib.request
from pathlib import Path
from fc_blob_identity import git_blob_sha
from fc_blob_acquisition import decode_verified_blob

ALIGNMENT_RESERVED_PATHS = frozenset({
    "config/alignment_local_floor.json",
    "config/alignment_approvals_generation.json",
    "config/alignment_approvals.json",
})

REPOS = ("FloppyCert", "FloppyCert-A", "FloppyCert-B", "FloppyCert-C")
POLICY = Path(__file__).resolve().parents[1] / "config/alignment_guard.json"


def api(repo, suffix, token):
    headers = {"Accept": "application/vnd.github+json",
               "User-Agent": "FloppyCert-alignment-guard"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(
        "https://api.github.com/repos/gattomarcomix/" + repo + suffix,
        headers=headers)
    from fc_api_budget import observe
    with observe("fc_alignment_guard", req, token) as record:
        with urllib.request.urlopen(req, timeout=30) as response:
            record(response)
            return json.load(response)


def inventory(repo, token, tree_cache=None):
    head = api(repo, "/git/ref/heads/main", token)["object"]["sha"]
    return inventory_at_head(repo, head, token, tree_cache=tree_cache)


def inventory_at_head(repo, head, token, tree_cache=None):
    import re
    if repo not in REPOS or type(head) is not str or not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("ALIGNMENT_INVALID_SNAPSHOT")
    commit = api(repo, "/git/commits/" + head, token)
    if commit.get("sha") != head:
        raise ValueError("ALIGNMENT_INVALID_SNAPSHOT")
    root = commit["tree"]["sha"]
    files = {}
    pending = [("", root)]
    while pending:
        prefix, sha = pending.pop()
        result = (api(repo, "/git/trees/" + sha, token) if tree_cache is None
                  else tree_cache.get(repo, sha, token))
        if result.get("sha") != sha or result.get("truncated") is not False:
            raise ValueError("ALIGNMENT_INCOMPLETE_TREE:" + repo)
        for item in result["tree"]:
            path = prefix + item["path"]
            if item["type"] == "tree":
                if prefix or path in ("tools", "docs", "config", ".github"):
                    pending.append((path + "/", item["sha"]))
            elif item["type"] == "blob":
                files[path] = item["sha"]
    return head, files


def reconciliation_plan(inventories, approved_blobs):
    """Plan repairs from independently approved blob identities; never elect a winner."""
    import re
    if set(inventories) != set(REPOS):
        raise ValueError("ALIGNMENT_INCOMPLETE_INVENTORY")
    plan = []
    for path, expected in sorted(approved_blobs.items()):
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{40}", expected):
            raise ValueError("ALIGNMENT_INVALID_APPROVED_BLOB")
        sources = [repo for repo in REPOS if inventories[repo].get(path) == expected]
        targets = [repo for repo in REPOS if inventories[repo].get(path) != expected]
        if targets:
            plan.append({"path": path, "expected": expected, "sources": sources,
                         "targets": targets, "status": "READY" if sources else "HOLD_NO_APPROVED_SOURCE"})
    return plan


def acquire_approved_blob(path, expected, sources, token, fetch=None):
    """Acquire immutable bytes from any eligible replica, verifying Git blob identity."""
    import re
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{40}", expected):
        raise ValueError("ALIGNMENT_INVALID_APPROVED_BLOB")
    if not isinstance(path, str) or not path or any(p in ("", ".", "..") for p in path.split("/")):
        raise ValueError("ALIGNMENT_INVALID_PATH")
    if not sources or any(repo not in REPOS for repo in sources):
        raise ValueError("ALIGNMENT_INVALID_SOURCES")
    fetch = api if fetch is None else fetch
    for repo in dict.fromkeys(sources):
        try:
            item = fetch(repo, "/git/blobs/" + expected, token)
            return decode_verified_blob(item, expected)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
    raise ValueError("ALIGNMENT_NO_VERIFIED_BLOB")


def acquire_approved_stream(path, expected, size, sources, token, fetch=None):
    """Acquire a verified temporary file from an eligible replica.

    Size and identity must originate from approved metadata. The caller
    owns the returned file. Never fall back to an unbounded JSON read.
    """
    import re
    from fc_blob_acquisition import acquire_github_blob
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{40}", expected):
        raise ValueError("ALIGNMENT_INVALID_APPROVED_BLOB")
    if type(size) is not int or size < 0:
        raise ValueError("ALIGNMENT_INVALID_SIZE")
    if not isinstance(path, str) or not path or any(p in ("", ".", "..") for p in path.split("/")):
        raise ValueError("ALIGNMENT_INVALID_PATH")
    if not sources or any(repo not in REPOS for repo in sources):
        raise ValueError("ALIGNMENT_INVALID_SOURCES")
    fetch = acquire_github_blob if fetch is None else fetch
    for repo in dict.fromkeys(sources):
        try:
            return fetch("gattomarcomix/" + repo, expected, size, token)
        except (OSError, ValueError):
            continue
    raise ValueError("ALIGNMENT_NO_VERIFIED_BLOB")


def apply_verified_blob(repo, path, expected, previous, raw, read_current, compare_and_swap):
    """Apply one approved blob using an injected atomic conditional writer.

    The writer must enforce the observed revision and blob in one operation.
    No unconditional retry or overwrite is permitted.
    """
    import re
    if repo not in REPOS or not isinstance(path, str) or not path.startswith(("config/", "tools/", "docs/", ".github/workflows/")) or any(p in ("", ".", "..") for p in path.split("/")):
        raise ValueError("ALIGNMENT_INVALID_TARGET")
    if not isinstance(raw, bytes) or not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{40}", expected):
        raise ValueError("ALIGNMENT_INVALID_APPROVED_BLOB")
    if git_blob_sha(raw) != expected:
        raise ValueError("ALIGNMENT_BLOB_MISMATCH")
    head, current = read_current(repo, path)
    if current == expected:
        return "ALREADY_ALIGNED"
    if current != previous:
        return "HOLD_CONCURRENT_CHANGE"
    if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("ALIGNMENT_INVALID_HEAD")
    if compare_and_swap(repo, path, head, current, raw) is not True:
        return "HOLD_CONCURRENT_CHANGE"
    _, observed = read_current(repo, path)
    return "ALIGNED" if observed == expected else "HOLD_POSTFLIGHT_DRIFT"


def git_compare_and_swap(repo, path, head, previous, raw, execute):
    """Use GitHub's expectedHeadOid atomic commit contract on explicit main.

    execute is an authenticated GraphQL transport; no force update or retry.
    """
    import base64
    import re
    if repo not in REPOS or not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("ALIGNMENT_INVALID_TARGET")
    if not isinstance(path, str) or not path.startswith(("config/", "tools/", "docs/")) or any(p in ("", ".", "..") for p in path.split("/")):
        raise ValueError("ALIGNMENT_INVALID_PATH")
    if not isinstance(raw, bytes):
        raise ValueError("ALIGNMENT_INVALID_CONTENT")
    from fc_remote_cas import commit_file_cas
    return commit_file_cas("gattomarcomix/" + repo, "main", path, head, raw,
                           "Alignment: reconcile approved " + path, execute) is not None



def reconcile_approved(inventories, approved_blobs, token, read_current, writer, fetch=None):
    """Run one bounded reconciliation pass against independently approved identities."""
    results = []
    for item in reconciliation_plan(inventories, approved_blobs):
        path, expected = item["path"], item["expected"]
        if item["status"] != "READY":
            results.append({"path": path, "status": item["status"]})
            continue
        if not path.startswith(("config/", "tools/", "docs/")):
            results.append({"path": path, "status": "HOLD_UNSUPPORTED_PATH"})
            continue
        try:
            raw = acquire_approved_blob(path, expected, item["sources"], token, fetch)
        except ValueError:
            results.append({"path": path, "status": "HOLD_NO_VERIFIED_BLOB"})
            continue
        for repo in item["targets"]:
            status = apply_verified_blob(repo, path, expected, inventories[repo].get(path),
                                         raw, read_current, writer)
            results.append({"path": path, "repo": repo, "status": status})
    return results


def audit(policy, inventories):
    if (policy["schema_version"] != 1 or policy["branch"] != "main"
            or tuple(policy["repositories"]) != REPOS
            or set(inventories) != set(REPOS)):
        raise ValueError("ALIGNMENT_INVALID_POLICY")
    common = set(policy["common"]) | {"config/alignment_guard.json",
                                      "tools/fc_alignment_guard.py"}
    variants = policy["observed_variants"]
    if common.intersection(variants):
        raise ValueError("ALIGNMENT_OVERLAPPING_POLICY")
    issues = []
    for path in sorted(common):
        values = {repo: inventories[repo].get(path) for repo in REPOS}
        if None in values.values() or len(set(values.values())) != 1:
            issues.append({"path": path, "kind": "COMMON_DRIFT", "actual": values})
    for path, expected in sorted(variants.items()):
        if set(expected) != set(REPOS):
            raise ValueError("ALIGNMENT_INVALID_VARIANT:" + path)
        actual = {repo: inventories[repo].get(path) for repo in REPOS}
        if actual != expected:
            issues.append({"path": path, "kind": "VARIANT_DRIFT",
                           "expected": expected, "actual": actual})
    # Include partial deployments, not only paths present on every node.
    shared = set.union(*(set(inventories[r]) for r in REPOS))
    for path in sorted(shared - common - set(variants)):
        if path.startswith(("tools/", "docs/", "config/", ".github/workflows/")):
            issues.append({"path": path, "kind": "UNCLASSIFIED_SHARED",
                           "actual": {repo: inventories[repo].get(path) for repo in REPOS}})
    return issues


def read_approved_manifest(expected_blob, sources, token, *, authority_verified=False,
                           fetch=None):
    """Acquire an independently authorized immutable approval manifest.

    The expected identity must come from trusted authority evidence, never
    from replica consensus or an unverified current manifest.
    """
    import re
    if authority_verified is not True:
        raise ValueError("ALIGNMENT_APPROVAL_REQUIRED")
    raw = acquire_approved_blob("config/alignment_approvals.json",
                                expected_blob, sources, token, fetch)

    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("ALIGNMENT_DUPLICATE_APPROVAL")
            result[key] = value
        return result

    manifest = json.loads(raw, object_pairs_hook=unique_pairs)
    if (type(manifest) is not dict or set(manifest) != {"schema_version", "blobs"}
            or type(manifest["schema_version"]) is not int
            or manifest["schema_version"] != 1
            or type(manifest["blobs"]) is not dict):
        raise ValueError("ALIGNMENT_INVALID_APPROVAL")
    for path, blob in manifest["blobs"].items():
        if (not path.startswith(("tools/", "config/", "docs/"))
                or any(p in ("", ".", "..") for p in path.split("/"))
                or any(ord(ch) < 32 or ord(ch) == 127 or ch == chr(92) for ch in path)
                or type(blob) is not str or not re.fullmatch(r"[0-9a-f]{40}", blob)
                or blob == "0"*40):
            raise ValueError("ALIGNMENT_INVALID_APPROVAL")
    return dict(manifest["blobs"])


def reconcile_audited(policy, inventories, approved_blobs, token,
                      read_current, writer, fetch=None, *, approval_verified=False):
    """Repair classified common drift only, with independent approval.

    Unknown paths and intentional variants require policy review first.
    The caller must authenticate and pin the approval and policy.
    """
    if approval_verified is not True:
        raise ValueError("ALIGNMENT_APPROVAL_REQUIRED")
    issues = audit(policy, inventories)
    common_drift = {item["path"] for item in issues
                    if item["kind"] == "COMMON_DRIFT"}
    if type(approved_blobs) is not dict:
        raise ValueError("ALIGNMENT_INVALID_APPROVAL")
    common = set(policy["common"]) | {"config/alignment_guard.json",
                                      "tools/fc_alignment_guard.py"}
    if not set(approved_blobs) <= common:
        raise ValueError("ALIGNMENT_UNCLASSIFIED_APPROVAL")
    # Unanimous replicas can still be stale relative to approved authority.
    # Validate every approved identity, including already aligned paths.
    selected = dict(approved_blobs)
    results = [{"path": path, "status": "HOLD_NO_APPROVAL"}
               for path in sorted(common_drift - set(selected))]
    return results + reconcile_approved(inventories, selected, token,
                                        read_current, writer, fetch)


def build_approved_manifest(policy, previous, changes, *, authority_verified=False):
    """Build deterministic manifest bytes from independently approved changes.

    No repository consensus, implicit approval, publication or deletion.
    """
    import re
    if authority_verified is not True:
        raise ValueError("ALIGNMENT_APPROVAL_REQUIRED")
    if type(previous) is not dict or type(changes) is not dict:
        raise ValueError("ALIGNMENT_INVALID_APPROVAL")
    common = set(policy["common"]) | {"config/alignment_guard.json",
                                      "tools/fc_alignment_guard.py"}
    merged = dict(previous)
    merged.update(changes)
    for path, blob in merged.items():
        if (type(path) is not str or path not in common
                or path in policy["observed_variants"]
                or path in ALIGNMENT_RESERVED_PATHS
                or not path.startswith(("tools/", "config/", "docs/"))
                or any(p in ("", ".", "..") for p in path.split("/"))
                or any(ord(ch) < 32 or ord(ch) == 127 or ch == chr(92) for ch in path)
                or type(blob) is not str or not re.fullmatch(r"[0-9a-f]{40}", blob)
                or blob == "0"*40):
            raise ValueError("ALIGNMENT_INVALID_APPROVAL")
    return (json.dumps({"schema_version": 1, "blobs": merged},
                       sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def publish_approved_manifest(repo, policy, previous, changes, previous_blob,
                              read_current, writer, *, authority_verified=False):
    """Publish a locally authorized manifest with exact preimage and CAS.

    Authority authentication and binding of previous to previous_blob are
    required; no unconditional retry or cross-node publication.
    """
    if repo not in REPOS:
        raise ValueError("ALIGNMENT_INVALID_TARGET")
    raw = build_approved_manifest(policy, previous, changes,
                                  authority_verified=authority_verified)
    if previous_blob is None:
        if previous:
            raise ValueError("ALIGNMENT_INVALID_BOOTSTRAP")
    else:
        old = build_approved_manifest(policy, previous, {},
                                      authority_verified=authority_verified)
        if git_blob_sha(old) != previous_blob:
            raise ValueError("ALIGNMENT_MANIFEST_PREIMAGE")
    path = "config/alignment_approvals.json"
    expected = git_blob_sha(raw)
    status = apply_verified_blob(repo, path, expected, previous_blob, raw,
                                 read_current, writer)
    return {"repo": repo, "blob": expected, "status": status}


def reconcile_local_manifest(repo, policy, inventories, expected_blob, token,
                             read_current, writer, fetch=None, *,
                             authority_verified=False):
    """One node-local pass; never write to another federation member."""
    if repo not in REPOS:
        raise ValueError("ALIGNMENT_INVALID_TARGET")
    approved = read_approved_manifest(expected_blob, REPOS, token,
                                      authority_verified=authority_verified,
                                      fetch=fetch)
    audit(policy, inventories)
    common = set(policy["common"]) | {"config/alignment_guard.json",
                                      "tools/fc_alignment_guard.py"}
    if not set(approved) <= common:
        raise ValueError("ALIGNMENT_UNCLASSIFIED_APPROVAL")
    results = []
    for item in reconciliation_plan(inventories, approved):
        if repo not in item["targets"]:
            continue
        path, expected = item["path"], item["expected"]
        status = item["status"]
        if status == "READY":
            try:
                raw = acquire_approved_blob(path, expected, item["sources"],
                                            token, fetch)
            except ValueError:
                status = "HOLD_NO_VERIFIED_BLOB"
            else:
                status = apply_verified_blob(repo, path, expected,
                    inventories[repo].get(path), raw, read_current, writer)
        results.append({"path": path, "repo": repo, "status": status})
    return results


def local_remote_adapters(repo, token, *, checkout_verified=False):
    """Bind the existing remote CAS transport to one authenticated checkout."""
    from fc_remote_cas import observe_remote_file, remote_file_transaction, graphql_execute
    if checkout_verified is not True or repo not in REPOS:
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    if not isinstance(token, str) or not token or any(c.isspace() or ord(c) < 33 or ord(c) > 126 for c in token):
        raise ValueError("ALIGNMENT_INVALID_TOKEN")
    full = "gattomarcomix/" + repo

    def read(repository, suffix):
        if repository != full:
            raise ValueError("ALIGNMENT_NONLOCAL_TARGET")
        return api(repo, suffix, token)

    def read_current(target, path):
        if target != repo:
            raise ValueError("ALIGNMENT_NONLOCAL_TARGET")
        return observe_remote_file(full, "main", path, read)

    def writer(target, path, head, previous, raw):
        if target != repo:
            raise ValueError("ALIGNMENT_NONLOCAL_TARGET")
        if not path.startswith(("tools/", "config/", "docs/")):
            raise ValueError("ALIGNMENT_INVALID_PATH")
        status, _ = remote_file_transaction(full, "main", path, head,
            previous, raw, "Alignment: reconcile approved " + path, read,
            lambda query, variables: graphql_execute(token, query, variables))
        if status in ("COMMITTED", "ALREADY_ALIGNED", "CONTENT_CONVERGED"):
            return True
        if status in ("CONFLICT", "HOLD_PRECONDITION"):
            return False
        raise RuntimeError("ALIGNMENT_" + status)

    return read_current, writer


def verify_scheduled_checkout(environ, git_read):
    """Bind scheduled Actions context to the actual local Git checkout.

    git_read is a trusted local subprocess adapter. Environment values alone
    are not credentials; this is only valid inside the trusted workflow.
    """
    import re
    from fc_federated_identity import resolve_worker
    repository = resolve_worker(environ.get("GITHUB_REPOSITORY"))
    if (repository is None or environ.get("GITHUB_ACTIONS") != "true"
            or environ.get("GITHUB_EVENT_NAME") != "schedule"
            or environ.get("GITHUB_REF") != "refs/heads/main"):
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    head = environ.get("GITHUB_SHA")
    if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}", head):
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    if (git_read("rev-parse", "HEAD") != head
            or git_read("remote", "get-url", "origin") not in
                ("https://github.com/" + repository,
                 "https://github.com/" + repository + ".git")
            or git_read("status", "--porcelain", "--untracked-files=all") != ""):
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    return repository, head


def bootstrap_inventory_candidates(policy, inventories):
    """Report initial candidates, never grant approval from replica agreement."""
    if type(inventories) is not dict or set(inventories) != set(REPOS):
        raise ValueError("ALIGNMENT_INVALID_INVENTORY")
    import re
    common = set(policy["common"]) | {"config/alignment_guard.json",
                                      "tools/fc_alignment_guard.py"}
    candidates, review, excluded = {}, {}, []
    for path in sorted(common):
        if (path in ALIGNMENT_RESERVED_PATHS or path in policy["observed_variants"]
                or not path.startswith(("tools/", "config/", "docs/"))):
            excluded.append(path)
            continue
        observed = {repo: inventories[repo].get(path) for repo in REPOS}
        for oid in observed.values():
            if oid is not None and (type(oid) is not str
                    or not re.fullmatch(r"[0-9a-f]{40}", oid) or oid == "0"*40):
                raise ValueError("ALIGNMENT_INVALID_INVENTORY")
        values = set(observed.values())
        if len(values) == 1 and None not in values:
            candidates[path] = next(iter(values))
        else:
            review[path] = observed
    return {"candidates": candidates, "review": review, "excluded": excluded,
            "approval_verified": False}


def resolve_bootstrap_candidates(policy, inventories, selections, *,
                                 authority_verified=False):
    """Require explicit authority selection for every disputed path."""
    if authority_verified is not True:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    report = bootstrap_inventory_candidates(policy, inventories)
    if type(selections) is not dict or set(selections) != set(report["review"]):
        raise ValueError("ALIGNMENT_INCOMPLETE_SELECTION")
    approved = dict(report["candidates"])
    for path, selection in selections.items():
        if (type(selection) is not dict or set(selection) != {"source", "blob"}
                or selection["source"] not in REPOS
                or selection["blob"] is None
                or report["review"][path][selection["source"]] != selection["blob"]):
            raise ValueError("ALIGNMENT_INVALID_SELECTION")
        approved[path] = selection["blob"]
    # Reuse the canonical publisher's path and identity validation.
    build_approved_manifest(policy, {}, approved, authority_verified=True)
    return approved


def validate_bootstrap_candidate(raw, expected_blob, policy_raw, heads, inventories,
                                 *, authority_verified=False):
    """Validate a pinned proposal against independently acquired snapshots."""
    import re
    if authority_verified is not True:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    if type(raw) is not bytes or git_blob_sha(raw) != expected_blob:
        raise ValueError("ALIGNMENT_CANDIDATE_IDENTITY")
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("ALIGNMENT_DUPLICATE_KEY")
            result[key] = value
        return result
    candidate = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if (type(candidate) is not dict or set(candidate) != {
            "schema_version", "approval_verified", "heads", "policy_blob",
            "candidates", "review", "excluded", "proposed_selections"}
            or type(candidate["schema_version"]) is not int
            or candidate["schema_version"] != 1
            or candidate["approval_verified"] is not False):
        raise ValueError("ALIGNMENT_INVALID_CANDIDATE")
    if (type(heads) is not dict or set(heads) != set(REPOS)
            or any(type(h) is not str or not re.fullmatch(r"[0-9a-f]{40}", h)
                   or h == "0"*40 for h in heads.values())
            or candidate["heads"] != heads):
        raise ValueError("ALIGNMENT_SNAPSHOT_MISMATCH")
    if (type(policy_raw) is not bytes
            or git_blob_sha(policy_raw) != candidate["policy_blob"]
            or inventories.get(REPOS[0], {}).get("config/alignment_guard.json")
                != candidate["policy_blob"]):
        raise ValueError("ALIGNMENT_POLICY_MISMATCH")
    policy = json.loads(policy_raw.decode("utf-8"), object_pairs_hook=unique)
    report = bootstrap_inventory_candidates(policy, inventories)
    for field in ("candidates", "review", "excluded"):
        if candidate[field] != report[field]:
            raise ValueError("ALIGNMENT_INVENTORY_MISMATCH")
    return resolve_bootstrap_candidates(policy, inventories,
        candidate["proposed_selections"], authority_verified=True)


def publish_bootstrap_candidate(authority, expected_head, candidate_blob, token,
                                read, execute, *, authority_verified=False, dry_run=True):
    """Acquire immutable evidence; publication requires explicit dry_run=False."""
    from fc_federated_identity import HUB
    from fc_remote_cas import observe_remote_file
    if authority_verified is not True or authority != HUB:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    candidate_path = "registry/alignment_bootstrap_candidate.json"
    head, observed = observe_remote_file(authority, "main", candidate_path, read)
    if head != expected_head or observed != candidate_blob:
        raise ValueError("ALIGNMENT_CANDIDATE_IDENTITY")
    raw = decode_verified_blob(api(REPOS[0], "/git/blobs/" + candidate_blob, token),
                               candidate_blob)
    proposal = json.loads(raw.decode("utf-8"))
    heads, inventories = {}, {}
    for repo in REPOS:
        heads[repo], inventories[repo] = inventory(repo, token)
    if heads[REPOS[0]] != expected_head:
        raise ValueError("ALIGNMENT_SNAPSHOT_MISMATCH")
    # Publishing the proposal itself advances HUB HEAD. Its pinned inventory
    # must still match exactly; secondary snapshots must remain unchanged.
    pinned = proposal["heads"]
    if any(heads[r] != pinned[r] for r in REPOS[1:]):
        raise ValueError("ALIGNMENT_SNAPSHOT_MISMATCH")
    policy_blob = inventories[REPOS[0]]["config/alignment_guard.json"]
    policy_raw = decode_verified_blob(api(REPOS[0], "/git/blobs/" + policy_blob, token),
                                      policy_blob)
    historical_head, historical = inventory_at_head(REPOS[0], pinned[REPOS[0]], token)
    historical_inventories = {**inventories, REPOS[0]: historical}
    approved = validate_bootstrap_candidate(raw, candidate_blob, policy_raw,
        {**heads, REPOS[0]: historical_head}, historical_inventories,
        authority_verified=True)
    current_report = bootstrap_inventory_candidates(
        json.loads(policy_raw.decode("utf-8")), inventories)
    if any(current_report[field] != proposal[field]
           for field in ("candidates", "review", "excluded")):
        raise ValueError("ALIGNMENT_SNAPSHOT_MISMATCH")
    if dry_run is not False:
        return {"status": "VALIDATED_NO_WRITE", "head": expected_head,
                "candidate_blob": candidate_blob, "approved_count": len(approved),
                "manifest_blob": git_blob_sha(build_approved_manifest(
                    json.loads(policy_raw.decode("utf-8")), {}, approved,
                    authority_verified=True))}
    return bootstrap_manifest_generation(authority, expected_head,
        json.loads(policy_raw.decode("utf-8")), approved, read, execute,
        authority_verified=True)


def bootstrap_manifest_generation(authority, expected_head, policy, approved,
                                  read, execute, *, authority_verified=False):
    """Explicit initial publication; both paths must be absent at pinned HEAD."""
    from fc_federated_identity import HUB
    from fc_generation_record import validate_generation_record
    from fc_remote_cas import remote_files_transaction
    if authority_verified is not True or authority != HUB:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    if type(approved) is not dict or not approved:
        raise ValueError("ALIGNMENT_INVALID_BOOTSTRAP")
    raw = build_approved_manifest(policy, {}, approved, authority_verified=True)
    path = "config/alignment_approvals.json"
    generation_path = "config/alignment_approvals_generation.json"
    record = validate_generation_record({"schema_version": 1,
        "object_id": "alignment-approvals", "generation": 0,
        "blob": git_blob_sha(raw)}, "alignment-approvals")
    generation_raw = (json.dumps(record, sort_keys=True,
                      separators=(",", ":")) + "\n").encode("utf-8")
    return remote_files_transaction(authority, "main", expected_head,
        {path: None, generation_path: None},
        {path: raw, generation_path: generation_raw},
        "Alignment: bootstrap approved manifest generation", read, execute)


def publish_manifest_generation(authority, expected_head, policy, previous,
                                changes, read, read_blob, execute, *,
                                authority_verified=False):
    """Advance an existing verified manifest and generation in one CAS.

    Bootstrap is deliberately excluded. No retry or implicit authority.
    """
    from fc_federated_identity import HUB
    from fc_generation_record import read_pinned_generation
    from fc_remote_cas import remote_files_transaction
    if authority_verified is not True or authority != HUB:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    path = "config/alignment_approvals.json"
    generation_path = "config/alignment_approvals_generation.json"
    result = read_pinned_generation(expected_head, generation_path, path,
                                    "alignment-approvals", read, read_blob)
    if result is None:
        raise ValueError("ALIGNMENT_GENERATION_UNVERIFIED")
    record, record_blob = result
    old = build_approved_manifest(policy, previous, {}, authority_verified=True)
    if git_blob_sha(old) != record["blob"]:
        raise ValueError("ALIGNMENT_MANIFEST_PREIMAGE")
    raw = build_approved_manifest(policy, previous, changes, authority_verified=True)
    if raw == old:
        return ("ALREADY_ALIGNED", None)
    next_record = dict(record, generation=record["generation"] + 1,
                       blob=git_blob_sha(raw))
    generation_raw = (json.dumps(next_record, sort_keys=True,
                      separators=(",", ":")) + "\n").encode("utf-8")
    return remote_files_transaction(authority, "main", expected_head,
        {path: record["blob"], generation_path: record_blob},
        {path: raw, generation_path: generation_raw},
        "Alignment: advance approved manifest generation", read, execute)


def verify_manifest_generation(authority, expected_head, previous, trusted_floor,
                               read, read_blob, *, authority_verified=False):
    """Resolve a pinned manifest version; reject rollback and equivocation.

    The authority and durable floor must be supplied by trusted policy.
    No approval is inferred from replica agreement or a mutable HEAD.
    """
    from fc_generation_record import read_pinned_generation
    from fc_sync_event import classify_synchronization
    from fc_federated_identity import HUB
    if authority_verified is not True or authority != HUB:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    path = "config/alignment_approvals.json"
    result = read_pinned_generation(expected_head,
        "config/alignment_approvals_generation.json", path,
        "alignment-approvals", read, read_blob)
    if result is None:
        raise ValueError("ALIGNMENT_GENERATION_UNVERIFIED")
    record, record_blob = result
    incoming = (record["generation"], record["blob"])
    status, identity = classify_synchronization(authority, path, previous,
                                                incoming, trusted_floor)
    if status in ("ROLLBACK", "CONFLICT"):
        raise ValueError("ALIGNMENT_" + status)
    return {"generation": incoming[0], "blob": incoming[1],
            "record_blob": record_blob, "identity": identity, "status": status}


def read_manifest_floor(repo, read_current, read_blob):
    """Read immutable local floor bytes; absence is not authorization."""
    from fc_generation_record import validate_generation_record
    if repo not in REPOS:
        raise ValueError("ALIGNMENT_INVALID_TARGET")
    head, oid = read_current(repo, "config/alignment_local_floor.json")
    if oid is None:
        return head, None, None
    raw = read_blob(repo, oid)
    if type(raw) is not bytes or git_blob_sha(raw) != oid:
        raise ValueError("ALIGNMENT_FLOOR_UNVERIFIED")
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("ALIGNMENT_DUPLICATE_FLOOR_FIELD")
            result[key] = value
        return result
    record = validate_generation_record(json.loads(raw, object_pairs_hook=unique_pairs),
                                        "alignment-approvals")
    return head, record, oid


def bootstrap_manifest_floor(repo, verified, trusted_floor, read_current, writer,
                             *, authority_verified=False):
    """Explicit local initialization; CAS requires absence, never resets state."""
    from fc_generation_record import validate_generation_record
    from fc_generation import require_minimum_generation
    if authority_verified is not True or repo not in REPOS:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    record = validate_generation_record({"schema_version": 1,
        "object_id": "alignment-approvals", "generation": verified["generation"],
        "blob": verified["blob"]}, "alignment-approvals")
    require_minimum_generation(trusted_floor, 0)
    if record["generation"] < trusted_floor:
        raise ValueError("ALIGNMENT_ROLLBACK")
    raw = (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    return apply_verified_blob(repo, "config/alignment_local_floor.json",
        git_blob_sha(raw), None, raw, read_current, writer)


def persist_manifest_floor(repo, verified, previous, previous_blob,
                           read_current, writer, *, authority_verified=False):
    """Persist the accepted version before repair; never lower a durable floor.

    Caller must authenticate the version and read previous at a pinned head.
    Missing state requires separately authorized bootstrap.
    """
    from fc_generation_record import validate_generation_record, compare_generation_records
    if authority_verified is not True or repo not in REPOS:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    object_id = "alignment-approvals"
    old = validate_generation_record(previous, object_id)
    new = validate_generation_record({"schema_version": 1, "object_id": object_id,
        "generation": verified["generation"], "blob": verified["blob"]}, object_id)
    def encode(record):
        return (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    if git_blob_sha(encode(old)) != previous_blob:
        raise ValueError("ALIGNMENT_FLOOR_PREIMAGE")
    status = compare_generation_records(old, new, object_id)
    if status in ("ROLLBACK", "CONFLICT"):
        raise ValueError("ALIGNMENT_" + status)
    raw = encode(new)
    return apply_verified_blob(repo, "config/alignment_local_floor.json",
        git_blob_sha(raw), previous_blob, raw, read_current, writer)


def run_local_alignment(checkout_repository, policy, expected_blob, token, *,
                        checkout_verified=False, authority_verified=False):
    """Bounded operational entry point; no dispatch or cross-node writes.

    Both attestations must originate from the trusted caller, not user input.
    """
    from fc_federated_identity import resolve_worker
    if checkout_verified is not True or authority_verified is not True:
        raise ValueError("ALIGNMENT_ATTESTATION_REQUIRED")
    worker = resolve_worker(checkout_repository)
    if worker is None:
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    repo = worker.split("/", 1)[-1]
    if repo not in REPOS:
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    reader, writer = local_remote_adapters(repo, token, checkout_verified=True)
    snapshots = {node: inventory(node, token) for node in REPOS}
    inventories = {node: snapshot[1] for node, snapshot in snapshots.items()}
    return reconcile_local_manifest(repo, policy, inventories, expected_blob,
        token, reader, writer, authority_verified=True)


def run_generation_alignment(checkout_repository, policy, authority, expected_head,
                             trusted_floor, token, *, checkout_verified=False,
                             authority_verified=False):
    """Ordinary generation-aware cycle; missing floor is HOLD, never bootstrap."""
    from fc_federated_identity import resolve_worker, HUB
    if checkout_verified is not True or authority_verified is not True or authority != HUB:
        raise ValueError("ALIGNMENT_ATTESTATION_REQUIRED")
    worker = resolve_worker(checkout_repository)
    if worker is None:
        raise ValueError("ALIGNMENT_INVALID_CHECKOUT")
    repo = worker.split("/", 1)[-1]
    reader, writer = local_remote_adapters(repo, token, checkout_verified=True)
    def read_blob(node, oid):
        return decode_verified_blob(api(node, "/git/blobs/" + oid, token), oid)
    def authority_read(repository, suffix):
        if repository != HUB:
            raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
        return api(repository.split("/", 1)[-1], suffix, token)
    _, previous, previous_blob = read_manifest_floor(repo, reader, read_blob)
    if previous is None:
        return {"status": "HOLD_FLOOR_MISSING", "repairs": []}
    verified = verify_manifest_generation(authority, expected_head,
        (previous["generation"], previous["blob"]), trusted_floor,
        authority_read, lambda repository, oid: read_blob(repository.split("/", 1)[-1], oid),
        authority_verified=True)
    # Validate the approved manifest before advancing durable state.
    approved = read_approved_manifest(verified["blob"], REPOS, token,
                                      authority_verified=True)
    common = set(policy["common"]) | {"config/alignment_guard.json",
                                      "tools/fc_alignment_guard.py"}
    if (not set(approved) <= common
            or set(approved) & ALIGNMENT_RESERVED_PATHS
            or set(approved) & set(policy["observed_variants"])):
        raise ValueError("ALIGNMENT_UNCLASSIFIED_APPROVAL")
    status = persist_manifest_floor(repo, verified, previous, previous_blob,
                                    reader, writer, authority_verified=True)
    if status not in ("ALIGNED", "ALREADY_ALIGNED"):
        return {"status": status, "repairs": []}
    # A later concurrent generation must not be overwritten by this cycle.
    def fenced_writer(target, path, head, old, raw):
        floor_head, floor = reader(repo, "config/alignment_local_floor.json")
        record = {"schema_version": 1, "object_id": "alignment-approvals",
                  "generation": verified["generation"], "blob": verified["blob"]}
        expected = git_blob_sha((json.dumps(record, sort_keys=True,
                    separators=(",", ":")) + "\n").encode("utf-8"))
        if floor_head != head or floor != expected:
            return False
        return writer(target, path, head, old, raw)
    inventories = {node: inventory(node, token)[1] for node in REPOS}
    repairs = reconcile_local_manifest(repo, policy, inventories, verified["blob"],
        token, reader, fenced_writer, authority_verified=True)
    return {"status": "OBSERVED", "generation": verified["generation"], "repairs": repairs}


def acquire_alignment_registry(repo, authority_head, registry_blob, read, read_blob):
    """Verify pinned registry grants independently of generation existence."""
    import re
    from fc_federated_identity import HUB, resolve_worker
    from fc_remote_cas import observe_remote_file
    if (resolve_worker(repo) != repo or repo not in
            {"gattomarcomix/" + node for node in REPOS}
            or any(type(oid) is not str or not re.fullmatch(r"[0-9a-f]{40}", oid)
                   or oid == "0"*40 for oid in (authority_head, registry_blob))):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    head, oid = observe_remote_file(HUB, "main",
        "registry/authorized_branches.json", read)
    if head != authority_head or oid != registry_blob:
        return None
    raw = read_blob(HUB, oid)
    if type(raw) is not bytes or git_blob_sha(raw) != oid:
        return None
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("ALIGNMENT_DUPLICATE_REGISTRY_KEY")
            result[key] = value
        return result
    registry = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs)
    if type(registry) is not dict or type(registry.get("schema_version")) is not int or registry["schema_version"] != 1:
        return None
    associations = registry.get("associations")
    if type(associations) is not list or any(type(a) is not dict for a in associations):
        return None
    for target in {HUB, repo}:
        matches = [a for a in associations if a.get("actor") == "FLOPPYCERT-ALIGNMENT"
                   and a.get("repository") == target]
        if (len(matches) != 1 or matches[0].get("authorized_branches") != ["main"]
                or matches[0].get("scope") != "FloppyCert alignment code, tests and verified propagation only; no public certification dispatch"):
            return None
    return {"authority": HUB, "head": authority_head}


def acquire_alignment_authority(repo, authority_head, registry_blob, trusted_floor,
                                read, read_blob):
    """Verify registry grants and the existing generation against trusted pins."""
    from fc_federated_identity import HUB
    from fc_generation_record import read_pinned_generation
    if type(trusted_floor) is not int or trusted_floor < 0:
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    if acquire_alignment_registry(repo, authority_head, registry_blob,
                                  read, read_blob) is None:
        return None
    result = read_pinned_generation(authority_head,
        "config/alignment_approvals_generation.json",
        "config/alignment_approvals.json", "alignment-approvals", read, read_blob)
    if result is None or result[0]["generation"] < trusted_floor:
        return None
    return {"authority": HUB, "head": authority_head, "trusted_floor": trusted_floor}


def scheduled_authority_adapter(registry_blob, trusted_floor, token):
    """Bind deployment trust pins to authenticated, revision-pinned acquisition.

    A changing hub head does not require changing the registry trust pin.
    The ordinary cycle additionally enforces its durable local floor.
    """
    from fc_federated_identity import HUB
    from fc_remote_cas import observe_remote_file
    import re
    if (not token or type(registry_blob) is not str
            or not re.fullmatch(r"[0-9a-f]{40}", registry_blob)
            or registry_blob == "0"*40 or type(trusted_floor) is not int
            or trusted_floor < 0):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    def read(repository, suffix):
        if repository != HUB:
            raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
        return api(repository.split("/", 1)[-1], suffix, token)
    def read_blob(repository, oid):
        return decode_verified_blob(read(repository, "/git/blobs/" + oid), oid)
    def authorize(repo, checkout_head):
        head, observed_registry = observe_remote_file(HUB, "main",
            "registry/authorized_branches.json", read)
        if observed_registry != registry_blob:
            return None
        if repo == HUB and checkout_head != head:
            return None
        return acquire_alignment_authority(repo, head, registry_blob,
                                          trusted_floor, read, read_blob)
    return authorize


def scheduled_alignment(environ, git_read, authorize, token):
    """Scheduled entry seam. No write without independently verified authority."""
    from fc_federated_identity import HUB
    repo, head = verify_scheduled_checkout(environ, git_read)
    if not token:
        raise ValueError("ALIGNMENT_TOKEN_REQUIRED")
    approval = authorize(repo, head)
    if approval is None:
        return {"status": "HOLD_AUTHORITY_UNVERIFIED", "repairs": []}
    if (type(approval) is not dict or set(approval) !=
            {"authority", "head", "trusted_floor"} or approval["authority"] != HUB
            or type(approval["trusted_floor"]) is not int
            or approval["trusted_floor"] < 0):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    import re
    if not isinstance(approval["head"], str) or not re.fullmatch(r"[0-9a-f]{40}", approval["head"]):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    return run_generation_alignment(repo, policy, HUB, approval["head"],
        approval["trusted_floor"], token, checkout_verified=True,
        authority_verified=True)


def validate_public_bootstrap(head, registry_blob, candidate_blob):
    """Read-only public alignment validation, independent of Actions.
    
    No credentials, private source acquisition or certification dispatch.
    """
    import re
    from fc_federated_identity import HUB
    if any(type(oid) is not str or not re.fullmatch(r"[0-9a-f]{40}", oid)
           or oid == "0"*40 for oid in (head, registry_blob, candidate_blob)):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    def read(repository, suffix):
        if repository != HUB:
            raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
        return api(REPOS[0], suffix, "")
    def read_blob(repository, oid):
        return decode_verified_blob(read(repository, "/git/blobs/" + oid), oid)
    def deny_write(*args, **kwargs):
        raise RuntimeError("ALIGNMENT_DRY_RUN_WRITE_FORBIDDEN")
    if acquire_alignment_registry(HUB, head, registry_blob, read, read_blob) is None:
        return {"status": "HOLD_AUTHORITY_UNVERIFIED"}
    return publish_bootstrap_candidate(HUB, head, candidate_blob, "",
        read, deny_write, authority_verified=True, dry_run=True)


def scheduled_bootstrap_dry_run(environ, git_read):
    """Validate bootstrap on the authority checkout; never publish."""
    import re
    from fc_federated_identity import HUB
    if environ.get("FC_ALIGNMENT_BOOTSTRAP_VALIDATE") != "true":
        return {"status": "HOLD_DISABLED"}
    repo, head = verify_scheduled_checkout(environ, git_read)
    if repo != HUB:
        raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
    from pathlib import Path
    event_path = environ.get("GITHUB_EVENT_PATH", "")
    if not event_path:
        return {"status": "HOLD_PRIVATE_BOUNDARY"}
    event = json.loads(Path(event_path).read_text(encoding="utf-8"))
    repository = event.get("repository", {})
    if (repository.get("private") is not True
            or repository.get("full_name") != HUB):
        return {"status": "HOLD_PRIVATE_BOUNDARY"}
    token = environ.get("GITHUB_TOKEN", "")
    registry_blob = environ.get("FC_ALIGNMENT_REGISTRY_BLOB", "")
    candidate_blob = environ.get("FC_ALIGNMENT_CANDIDATE_BLOB", "")
    if not token or any(not re.fullmatch(r"[0-9a-f]{40}", oid)
                        or oid == "0"*40 for oid in (registry_blob, candidate_blob)):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    def read(repository, suffix):
        if repository != HUB:
            raise ValueError("ALIGNMENT_AUTHORITY_REQUIRED")
        return api(REPOS[0], suffix, token)
    def read_blob(repository, oid):
        return decode_verified_blob(read(repository, "/git/blobs/" + oid), oid)
    def deny_write(*args, **kwargs):
        raise RuntimeError("ALIGNMENT_DRY_RUN_WRITE_FORBIDDEN")
    if acquire_alignment_registry(repo, head, registry_blob, read, read_blob) is None:
        return {"status": "HOLD_AUTHORITY_UNVERIFIED"}
    return publish_bootstrap_candidate(HUB, head, candidate_blob, token,
        read, deny_write, authority_verified=True, dry_run=True)


def scheduled_cli(environ, git_read):
    """Explicit opt-in from trusted workflow configuration; default HOLD."""
    if environ.get("FC_ALIGNMENT_ENABLED") != "true":
        return {"status": "HOLD_DISABLED", "repairs": []}
    import re
    floor = environ.get("FC_ALIGNMENT_TRUSTED_FLOOR", "")
    if not re.fullmatch(r"[0-9]{1,18}", floor):
        raise ValueError("ALIGNMENT_INVALID_ATTESTATION")
    token = environ.get("GITHUB_TOKEN", "")
    authorize = scheduled_authority_adapter(
        environ.get("FC_ALIGNMENT_REGISTRY_BLOB", ""), int(floor), token)
    return scheduled_alignment(environ, git_read, authorize, token)


def main():
    if sys.argv[1:] in (["--scheduled"], ["--bootstrap-dry-run"]):
        import subprocess
        def git_read(*args):
            return subprocess.check_output(["git", *args], text=True,
                cwd=POLICY.parent.parent, timeout=30).strip()
        if sys.argv[1:] == ["--bootstrap-dry-run"]:
            result = scheduled_bootstrap_dry_run(os.environ, git_read)
            print(json.dumps(result, sort_keys=True))
            return 0 if result["status"] in ("VALIDATED_NO_WRITE", "HOLD_DISABLED") else 1
        result = scheduled_cli(os.environ, git_read)
        print(json.dumps(result, sort_keys=True))
        return 0 if result["status"] in ("OBSERVED", "HOLD_DISABLED") and not any(
            str(repair.get("status", "")).startswith("HOLD")
            for repair in result.get("repairs", [])) else 1
    if sys.argv[1:]:
        raise ValueError("ALIGNMENT_INVALID_ARGUMENTS")
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    token = os.environ.get("GITHUB_TOKEN", "")
    cache_root = os.environ.get("FC_ALIGNMENT_TREE_CACHE", "")
    if cache_root:
        from fc_alignment_tree_cache import PersistentTreeCache
        cache = PersistentTreeCache(api, cache_root)
        snapshots = {repo: inventory(repo, token, tree_cache=cache) for repo in REPOS}
        print("FC_ALIGNMENT_CACHE " + json.dumps({"hits": cache.hits, "misses": cache.misses}))
    else:
        snapshots = {repo: inventory(repo, token) for repo in REPOS}
    issues = audit(policy, {repo: value[1] for repo, value in snapshots.items()})
    print(json.dumps({"status": "DRIFT" if issues else "BASELINE_MATCH",
                      "heads": {repo: value[0] for repo, value in snapshots.items()},
                      "issues": issues,
                      "variant_review_status": policy["variant_status"],
                      "variant_review_count": len(policy["observed_variants"])},
                     indent=2))
    return 1 if issues else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print("ALIGNMENT_ERROR:" + str(exc), file=sys.stderr)
        sys.exit(2)
