"""Pinned hub evidence for dispatch identity; no policy activation."""
from fc_federated_policy import read_pinned_policy
from fc_federated_identity import HUB, is_federated_worker
from fc_work_lease import GATES, SOURCE, validate_work, work_id
from fc_remote_cas import SHA
from fc_dispatch_identity import validate_dispatch_identity

POLICY_PATH = "registry/fce_dispatch_policy.json"


def read_dispatch_identity(*, expected_head, source_sha, gate, config_digest,
                           worker, correlation, read, read_blob):
    """Read policy and lease at the same expected hub head.

    Readers must be authenticated and repository-scoped. A missing policy
    blocks dispatch. This is identity evidence, not a one-shot dispatch grant.
    """
    if type(expected_head) is not str or not SHA.fullmatch(expected_head):
        raise ValueError("DISPATCH_POLICY_HEAD")
    work = validate_work(dict(schema_version=1, source=SOURCE,
                              source_sha=source_sha, gate=gate,
                              config_digest=config_digest))
    policy = read_pinned_policy(expected_head, POLICY_PATH, read, read_blob)
    if type(policy) is not dict or set(policy) != {"schema_version", "gates"}:
        raise ValueError("DISPATCH_POLICY_SCHEMA")
    if type(policy["schema_version"]) is not int or policy["schema_version"] != 1:
        raise ValueError("DISPATCH_POLICY_VERSION")
    gates = policy["gates"]
    if type(gates) is not dict or set(gates) != set(GATES):
        raise ValueError("DISPATCH_POLICY_GATES")
    for entry in gates.values():
        if type(entry) is not dict or set(entry) != {"config_digest", "workers"}:
            raise ValueError("DISPATCH_POLICY_ENTRY")
        digest = entry["config_digest"]
        if type(digest) is not str or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("DISPATCH_POLICY_CONFIG")
        workers = entry["workers"]
        if type(workers) is not list or not all(is_federated_worker(w) for w in workers) or len(set(workers)) != len(workers):
            raise ValueError("DISPATCH_POLICY_WORKERS")
    entry = gates[gate]
    if not is_federated_worker(worker) or worker not in entry["workers"]:
        raise ValueError("DISPATCH_POLICY_WORKER")
    lease = read_pinned_policy(expected_head,
        "registry/work_leases/" + work_id(work) + ".json", read, read_blob)
    result = validate_dispatch_identity(source_sha=source_sha, gate=gate,
        config_digest=config_digest, authorized_config_digest=entry["config_digest"],
        worker=worker, lease=lease, correlation=correlation, authority_verified=True)
    ref = read(HUB, "/git/ref/heads/main")
    if ref["ref"] != "refs/heads/main" or ref["object"]["type"] != "commit" or ref["object"]["sha"] != expected_head:
        raise ValueError("DISPATCH_POLICY_HEAD_DRIFT")
    return result
