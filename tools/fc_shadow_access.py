"""Dedicated read-only shadow access; never fall back to dispatch credentials."""
from fc_dispatch_transport import active_workflow_page_reader as workflow_page_reader
from fc_federated_load import read_fleet_loads, fresh_loads

TOKEN_ENV = "FCE_FLEET_READ_TOKEN"


def observe_authenticated_loads(env, *, clock):
    """Require a dedicated credential and successful reads of the entire fleet.

    Deployment must provision Actions:read and Contents:read only.
    Successful GETs prove access, not absence of write permissions.
    """
    token = env.get(TOKEN_ENV)
    if type(token) is not str or not token or any(ord(c)<33 or ord(c)>126 for c in token):
        return ("HOLD_FLEET_CREDENTIAL", None)
    for name in ("GITHUB_TOKEN", "FLOPPYC_REPO_TOKEN", "FCE_HUB_READ_TOKEN"):
        if token == env.get(name):
            return ("HOLD_FLEET_CREDENTIAL_REUSE", None)
    try:
        reader = workflow_page_reader(token)
        snapshot = read_fleet_loads(read_page=reader, clock=clock,
                                    authority_verified=True)
        fresh_loads(snapshot, now=clock())
        return ("OBSERVED", snapshot)
    except Exception:
        # Never include transport errors or credential material in diagnostics.
        return ("HOLD_FLEET_ACCESS_UNVERIFIED", None)


def shadow_turn(env, *, clock, enabled=False):
    """Build a turn-local diagnostic callback; at most one fleet observation.

    Lease identity and eligible workers must be independently authenticated
    by the caller. A stale snapshot is never refreshed within this turn.
    """
    from fc_federated_poller import shadow_dispatch_comparison
    observed = None

    def compare(work, *, static_worker, lease, eligible_workers,
                authority_verified=False):
        nonlocal observed
        if enabled is not True:
            return None
        if authority_verified is not True:
            return dict(mode="SHADOW", status="HOLD_AUTHORITY",
                        proposed_worker=None, dispatch_authorized=False)
        if lease is None:
            if observed is None:
                observed = observe_authenticated_loads(env, clock=clock)
            status, snapshot = observed
            if status != "OBSERVED":
                return dict(mode="SHADOW", status=status,
                            proposed_worker=None, dispatch_authorized=False)
        else:
            snapshot = None
        return shadow_dispatch_comparison(work, static_worker=static_worker,
            lease=lease, snapshot=snapshot, eligible_workers=eligible_workers,
            clock=clock, enabled=True, authority_verified=True)
    return compare
