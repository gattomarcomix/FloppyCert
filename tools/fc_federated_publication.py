"""Federated authorization adapter; no production activation.

Trusted caller must authenticate worker and policy, bind contract, paths,
generations and grants to expected_head on the authoritative branch.
"""
from fc_federated_authority import authorized_worker
from fc_federated_identity import HUB
from fc_fenced_publication import reconcile_exclusive


def reconcile_federated(contract, binding, previous, candidate,
                        previous_raw, candidate_raw, previous_blob,
                        candidate_blob, *, repository, branch, fence_path,
                        object_path, authenticated_writer, presented,
                        expected_head, message, read, read_blob, execute,
                        policy_verified=False, freshness_verified=False):
    """Reject unauthorized requests before any remote observation or write."""
    if repository != HUB or branch != "main":
        return ("HOLD_AUTHORITY_LOCATION", None)
    if not authorized_worker(contract, binding, authenticated_writer,
                             policy_verified=policy_verified,
                             operation="publish"):
        return ("HOLD_PUBLICATION_AUTHORITY", None)
    return reconcile_exclusive(
        contract, previous, candidate, previous_raw, candidate_raw,
        previous_blob, candidate_blob, repository=repository, branch=branch,
        fence_path=fence_path, object_path=object_path,
        authenticated_writer=authenticated_writer, presented=presented,
        expected_head=expected_head, message=message, read=read,
        read_blob=read_blob, execute=execute, authority_verified=True,
        freshness_verified=freshness_verified)


def transfer_federated(contract, binding, *, repository, branch, fence_path,
                       authenticated_worker, expected_head, expected_fence,
                       new_writer, message, read, read_blob, execute,
                       policy_verified=False):
    """Require transfer authority and recipient publication authority.

    Caller must authenticate policy and bind it and fence_path to expected_head.
    No bootstrap, retry or cross-repository transfer.
    """
    from fc_fenced_publication import transfer_fence
    if repository != HUB or branch != "main":
        return ("HOLD_AUTHORITY_LOCATION", None)
    if not authorized_worker(contract, binding, authenticated_worker,
                             policy_verified=policy_verified,
                             operation="transfer"):
        return ("HOLD_TRANSFER_AUTHORITY", None)
    if not authorized_worker(contract, binding, new_writer,
                             policy_verified=policy_verified,
                             operation="publish"):
        return ("HOLD_RECIPIENT_AUTHORITY", None)
    return transfer_fence(
        repository, branch, fence_path, contract["object_id"], expected_head,
        expected_fence, new_writer, message, read, read_blob, execute,
        transfer_authorized=True)


def reconcile_pinned(previous, candidate, previous_raw, candidate_raw,
                     previous_blob, candidate_blob, *, policy_path,
                     authenticated_writer, presented, expected_head,
                     message, read, read_blob, execute,
                     freshness_verified=False):
    """Acquire grants and protected paths at the same head used by CAS.

    Trusted configuration selects policy_path; trusted transport and worker
    authentication remain required. Generations are not yet persisted here.
    """
    from fc_federated_policy import read_pinned_policy, validate_pinned_policy
    try:
        policy = validate_pinned_policy(
            read_pinned_policy(expected_head, policy_path, read, read_blob),
            policy_path)
    except (ValueError, TypeError, KeyError):
        return ("HOLD_POLICY_UNVERIFIED", None)
    return reconcile_federated(
        policy["contract"], policy["binding"], previous, candidate,
        previous_raw, candidate_raw, previous_blob, candidate_blob,
        repository=HUB, branch="main", fence_path=policy["fence_path"],
        object_path=policy["object_path"],
        authenticated_writer=authenticated_writer, presented=presented,
        expected_head=expected_head, message=message, read=read,
        read_blob=read_blob, execute=execute, policy_verified=True,
        freshness_verified=freshness_verified)


def transfer_pinned(*, policy_path, authenticated_worker, expected_head,
                    expected_fence, new_writer, message, read, read_blob,
                    execute):
    """Acquire transfer and recipient grants at the same head used by CAS.

    Trusted configuration selects policy_path; worker and transport must
    be authenticated independently. No caller-supplied policy attestation.
    """
    from fc_federated_policy import read_pinned_policy, validate_pinned_policy
    try:
        policy = validate_pinned_policy(
            read_pinned_policy(expected_head, policy_path, read, read_blob),
            policy_path)
    except (ValueError, TypeError, KeyError):
        return ("HOLD_POLICY_UNVERIFIED", None)
    return transfer_federated(
        policy["contract"], policy["binding"], repository=HUB, branch="main",
        fence_path=policy["fence_path"], authenticated_worker=authenticated_worker,
        expected_head=expected_head, expected_fence=expected_fence,
        new_writer=new_writer, message=message, read=read, read_blob=read_blob,
        execute=execute, policy_verified=True)
