"""Read policy evidence from the exact authoritative Git head.

Transport authentication remains the responsibility of the trusted reader.
No policy is installed or activated by this module.
"""
import json
from fc_federated_identity import HUB
from fc_blob_identity import git_blob_sha
from fc_remote_cas import observe_remote_file


def read_pinned_policy(expected_head, policy_path, read, read_blob):
    """Return parsed policy only when head and raw blob identity match."""
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("FCE_DUPLICATE_POLICY_FIELD")
            result[key] = value
        return result

    try:
        head, oid = observe_remote_file(HUB, "main", policy_path, read)
        if head != expected_head or oid is None:
            return None
        raw = read_blob(HUB, oid)
        if type(raw) is not bytes or git_blob_sha(raw) != oid:
            return None
        policy = json.loads(raw, object_pairs_hook=unique_pairs,
                            parse_constant=_reject_constant)
        return policy if type(policy) is dict else None
    except (ValueError, TypeError, KeyError, OSError, RuntimeError):
        return None


def _reject_constant(value):
    raise ValueError("FCE_INVALID_POLICY_CONSTANT")
