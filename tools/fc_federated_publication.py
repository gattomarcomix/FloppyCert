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
