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
