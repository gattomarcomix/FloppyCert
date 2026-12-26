"""Exclusive publication adapter for a single trusted repository branch.

The fence and protected file must reside on the same branch. All ownership
transfers and protected writes must use conditional commits on that branch.
Caller supplies authenticated writer identity and authorized paths.
"""
import json
from fc_writer_fence import fence_matches
from fc_blob_identity import git_blob_sha
from fc_remote_cas import observe_remote_file, remote_file_transaction


def fenced_publish(repository, branch, fence_path, object_path, object_id,
                   authenticated_writer, presented, expected_head,
                   previous_blob, raw, message, read, read_blob, execute):
    """Read fence at a pinned head, then publish only against that same head.

    read_blob(repository, oid) returns authenticated raw Git blob bytes.
    No retry or authority transfer is performed here.
    """
    if fence_path == object_path:
        return ("HOLD_FENCE_PATH", None)
    head, fence_blob = observe_remote_file(repository, branch, fence_path, read)
    if head != expected_head or fence_blob is None:
        return ("HOLD_FENCE_PRECONDITION", None)
    try:
        data = read_blob(repository, fence_blob)
        if not isinstance(data, bytes) or git_blob_sha(data) != fence_blob:
            return ("HOLD_FENCE_IDENTITY", None)
        def unique_pairs(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("FCE_DUPLICATE_FENCE_FIELD")
                result[key] = value
            return result
        current = json.loads(data, object_pairs_hook=unique_pairs)
    except (OSError, RuntimeError, ValueError, TypeError):
        return ("HOLD_FENCE_UNVERIFIED", None)
    if not fence_matches(current, presented, object_id, authenticated_writer):
        return ("HOLD_STALE_FENCE", None)
    return remote_file_transaction(repository, branch, object_path,
                                   expected_head, previous_blob, raw,
                                   message, read, execute)


def transfer_fence(repository, branch, fence_path, object_id, expected_head,
                   expected_fence, new_writer, message, read, read_blob, execute,
                   *, transfer_authorized=False):
    """Advance the existing fence through the same branch CAS as publication.

    Authorization is an external trusted attestation, not a credential.
    Missing state cannot bootstrap an epoch. No retry on uncertain outcomes.
    """
    from fc_writer_fence import validate_fence, next_fence
    if transfer_authorized is not True:
        return ("HOLD_TRANSFER_AUTHORITY", None)
    try:
        expected = validate_fence(expected_fence)
        if expected["object_id"] != object_id:
            return ("HOLD_FENCE_IDENTITY", None)
        proposed = next_fence(expected, new_writer)
        head, oid = observe_remote_file(repository, branch, fence_path, read)
        if head != expected_head or oid is None:
            return ("HOLD_FENCE_PRECONDITION", None)
        raw = read_blob(repository, oid)
        if not isinstance(raw, bytes) or git_blob_sha(raw) != oid:
            return ("HOLD_FENCE_IDENTITY", None)
        def unique_pairs(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError("FCE_DUPLICATE_FENCE_FIELD")
                result[key] = value
            return result
        current = validate_fence(json.loads(raw, object_pairs_hook=unique_pairs))
        if current != expected:
            return ("HOLD_STALE_FENCE", None)
        candidate = (json.dumps(proposed, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")
    except (OSError, RuntimeError, ValueError, TypeError, KeyError):
        return ("HOLD_FENCE_UNVERIFIED", None)
    return remote_file_transaction(repository, branch, fence_path,
                                   expected_head, oid, candidate,
                                   message, read, execute)
