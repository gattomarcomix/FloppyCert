"""Pure work identity and lease validation; no dispatch or clock access."""
import hashlib
import json
from fc_remote_cas import SHA
from fc_federated_identity import is_federated_worker

SOURCE = "gattomarcomix/FloppyC"
GATES = ("R3", "SAN", "PERF")
STATES = ("CLAIMED", "DISPATCH_UNKNOWN", "RUN_BOUND", "TERMINAL")


def validate_work(work):
    if type(work) is not dict or set(work) != {
            "schema_version", "source", "source_sha", "gate", "config_digest"}:
        raise ValueError("INVALID_WORK_SCHEMA")
    if type(work["schema_version"]) is not int or work["schema_version"] != 1:
        raise ValueError("INVALID_WORK_VERSION")
    if type(work["source"]) is not str or work["source"] != SOURCE:
        raise ValueError("INVALID_WORK_SOURCE")
    if type(work["source_sha"]) is not str or not SHA.fullmatch(work["source_sha"]):
        raise ValueError("INVALID_WORK_SHA")
    if type(work["gate"]) is not str or work["gate"] not in GATES:
        raise ValueError("INVALID_WORK_GATE")
    digest = work["config_digest"]
    if (type(digest) is not str or len(digest) != 64
            or any(c not in "0123456789abcdef" for c in digest)):
        raise ValueError("INVALID_WORK_CONFIG")
    return dict(work)


def work_id(work):
    raw = json.dumps(validate_work(work), sort_keys=True,
                     separators=(",", ":")).encode("ascii")
    return hashlib.sha256(b"FCE-WORK-V1\x00" + raw).hexdigest()


def validate_lease(lease, work):
    if type(lease) is not dict or set(lease) != {
            "schema_version", "work_id", "worker", "epoch", "attempt",
            "expires_at", "state", "run_id"}:
        raise ValueError("INVALID_LEASE_SCHEMA")
    if type(lease["schema_version"]) is not int or lease["schema_version"] != 1:
        raise ValueError("INVALID_LEASE_VERSION")
    if type(lease["work_id"]) is not str or lease["work_id"] != work_id(work):
        raise ValueError("INVALID_LEASE_WORK")
    if not is_federated_worker(lease["worker"]):
        raise ValueError("INVALID_LEASE_WORKER")
    for key in ("epoch", "attempt", "expires_at"):
        if type(lease[key]) is not int or lease[key] < 1:
            raise ValueError("INVALID_LEASE_COUNTER")
    state = lease["state"]
    if type(state) is not str or state not in STATES:
        raise ValueError("INVALID_LEASE_STATE")
    run = lease["run_id"]
    if state in ("RUN_BOUND", "TERMINAL"):
        if type(run) is not int or run < 1:
            raise ValueError("INVALID_LEASE_RUN")
    elif run is not None:
        raise ValueError("INVALID_LEASE_RUN")
    return dict(lease)
