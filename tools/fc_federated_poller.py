"""Read-only federated poller planning. No dispatch or lease mutation."""
from fc_work_lease import validate_work, validate_lease, work_id
from fc_federated_identity import FLEET


def plan_federated_work(work, *, lease, loads, eligible_workers,
                        authority_verified=False):
    """Return a proposal only; absence must be proved at CAS acquisition.

    Loads are authenticated outstanding-work counts, not runner capacity.
    Existing leases always take precedence over load balancing.
    """
    if authority_verified is not True:
        return ("HOLD_AUTHORITY", None)
    try:
        work = validate_work(work)
        if lease is not None:
            current = validate_lease(lease, work)
            return ("EXISTING_"+current["state"], current["worker"])
        if (type(eligible_workers) not in (list, tuple)
                or not eligible_workers
                or any(type(w) is not str or w not in FLEET for w in eligible_workers)
                or len(set(eligible_workers)) != len(eligible_workers)):
            raise ValueError("POLLER_ELIGIBILITY")
        if type(loads) is not dict or set(loads) != set(eligible_workers):
            raise ValueError("POLLER_LOAD_COVERAGE")
        if any(type(n) is not int or n < 0 for n in loads.values()):
            raise ValueError("POLLER_LOAD")
        worker = min(eligible_workers, key=lambda w: (loads[w], FLEET.index(w)))
        return ("PROPOSE_CLAIM", worker)
    except (ValueError, TypeError, KeyError):
        return ("HOLD_PLAN_UNVERIFIED", None)


def federated_shadow_plan(work, *, lease, loads, eligible_workers,
                          authority_verified=False):
    """Diagnostic output only. Never consumed as a dispatch authorization."""
    status, worker = plan_federated_work(work, lease=lease, loads=loads,
        eligible_workers=eligible_workers, authority_verified=authority_verified)
    return dict(mode="SHADOW", status=status, worker=worker,
                dispatch_authorized=False)
