"""Pure dispatch input binding; no network, authority grant or dispatch."""
from fc_work_lease import SOURCE, validate_work, validate_lease
from fc_dispatch_evidence import correlation_title


def validate_dispatch_identity(*, source_sha, gate, config_digest,
                               authorized_config_digest, worker, lease,
                               correlation, authority_verified=False):
    """Validate actual inputs against an independently authenticated lease.

    authorized_config_digest must originate from the pinned fleet policy,
    never from the dispatch request. The caller must authenticate that policy
    and the lease at a coherent hub revision. No title alone proves authority.
    """
    if authority_verified is not True:
        raise ValueError("DISPATCH_IDENTITY_AUTHORITY")
    work = validate_work(dict(schema_version=1, source=SOURCE,
                              source_sha=source_sha, gate=gate,
                              config_digest=config_digest))
    if type(authorized_config_digest) is not str or config_digest != authorized_config_digest:
        raise ValueError("DISPATCH_IDENTITY_CONFIG")
    current = validate_lease(lease, work)
    if type(worker) is not str or worker != current["worker"]:
        raise ValueError("DISPATCH_IDENTITY_WORKER")
    if current["state"] != "DISPATCH_UNKNOWN":
        raise ValueError("DISPATCH_IDENTITY_STATE")
    if type(correlation) is not str or correlation != correlation_title(work, current):
        raise ValueError("DISPATCH_IDENTITY_CORRELATION")
    return work, current
