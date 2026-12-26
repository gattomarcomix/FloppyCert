"""Content evidence for reconciliation; never grants publication authority."""
from fc_blob_identity import git_blob_sha
from fc_sync_decision import decide_sync


def decide_verified_content(contract, previous, candidate, previous_raw,
                            candidate_raw, previous_blob, candidate_blob, *,
                            authority_verified=False, freshness_verified=False):
    """Bind content comparison to independently authenticated blob identities.

    Missing or mismatched content fails closed. Exclusive advances remain
    blocked until a publication-bound fencing mechanism exists.
    This initial adapter accepts in-memory bytes, not a streaming source.
    """
    from fc_object_contract import validate_object_contract
    policy = validate_object_contract(contract)
    if not isinstance(previous_raw, bytes) or not isinstance(candidate_raw, bytes):
        return "HOLD"
    if (git_blob_sha(previous_raw) != previous_blob
            or git_blob_sha(candidate_raw) != candidate_blob):
        return "HOLD"
    return decide_sync(policy, previous, candidate,
                       previous_raw == candidate_raw,
                       authority_verified=authority_verified,
                       identity_verified=True,
                       freshness_verified=freshness_verified,
                       prefix_preserved=candidate_raw.startswith(previous_raw),
                       exclusive_writer_verified=False)
