"""Pinned central policy and lease observation for diagnostics only."""
from fc_dispatch_policy import POLICY_PATH
from fc_federated_policy import read_pinned_policy
from fc_federated_identity import HUB, FLEET
from fc_remote_cas import SHA, observe_remote_file
from fc_work_lease import GATES, validate_work, validate_lease, work_id
from fc_blob_identity import git_blob_sha
from fc_dispatch_git_reader import unique_pairs, reject_constant
import json


def read_shadow_authority(work, *, expected_head, read, read_blob,
                          authority_verified=False):
    """Distinguish verified lease absence from unreadable lease evidence.

    The caller must authenticate transport and independently verify actual
    configuration. This function never grants dispatch authority.
    """
    if authority_verified is not True:
        return ("HOLD_AUTHORITY", None)
    try:
        work = validate_work(work)
        if type(expected_head) is not str or not SHA.fullmatch(expected_head):
            raise ValueError("HEAD")
        policy = read_pinned_policy(expected_head, POLICY_PATH, read, read_blob)
        if type(policy) is not dict or set(policy) != {"schema_version", "gates"}:
            raise ValueError("POLICY")
        if type(policy["schema_version"]) is not int or policy["schema_version"] != 1:
            raise ValueError("VERSION")
        gates = policy["gates"]
        if type(gates) is not dict or set(gates) != set(GATES):
            raise ValueError("GATES")
        for entry in gates.values():
            if type(entry) is not dict or set(entry) != {"config_digest", "workers"}:
                raise ValueError("ENTRY")
            digest, workers = entry["config_digest"], entry["workers"]
            if type(digest) is not str or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("DIGEST")
            if type(workers) is not list or any(type(w) is not str or w not in FLEET for w in workers) or len(set(workers))!=len(workers):
                raise ValueError("WORKERS")
        entry = gates[work["gate"]]
        if entry["config_digest"] != work["config_digest"] or not entry["workers"]:
            raise ValueError("CONFIG")
        head, oid = observe_remote_file(HUB, "main",
            "registry/work_leases/"+work_id(work)+".json", read)
        if head != expected_head:
            raise ValueError("DRIFT")
        lease = None
        if oid is not None:
            raw = read_blob(HUB, oid)
            if type(raw) is not bytes or git_blob_sha(raw)!=oid:
                raise ValueError("BLOB")
            lease = validate_lease(json.loads(raw, object_pairs_hook=unique_pairs,
                parse_constant=reject_constant), work)
        ref = read(HUB, "/git/ref/heads/main")
        if ref["ref"]!="refs/heads/main" or ref["object"]["type"]!="commit" or ref["object"]["sha"]!=expected_head:
            raise ValueError("DRIFT")
        return ("OBSERVED", dict(head=expected_head, lease=lease,
            eligible_workers=list(entry["workers"]), dispatch_authorized=False))
    except Exception:
        return ("HOLD_AUTHORITY_UNVERIFIED", None)
