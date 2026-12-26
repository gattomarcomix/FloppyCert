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


def shadow_plan_from_snapshot(work, *, lease, snapshot, eligible_workers,
                              clock, authority_verified=False):
    """Use fresh authenticated load observations only for new proposals."""
    from fc_federated_load import fresh_loads
    def hold(status):
        return dict(mode="SHADOW", status=status, worker=None,
                    dispatch_authorized=False)
    if authority_verified is not True:
        return hold("HOLD_AUTHORITY")
    if lease is not None:
        return federated_shadow_plan(work, lease=lease, loads={},
            eligible_workers=eligible_workers, authority_verified=True)
    try:
        loads = fresh_loads(snapshot, now=clock())
        if (type(eligible_workers) not in (list, tuple)
                or not eligible_workers
                or any(type(w) is not str or w not in FLEET for w in eligible_workers)
                or len(set(eligible_workers)) != len(eligible_workers)):
            return hold("HOLD_PLAN_UNVERIFIED")
        return federated_shadow_plan(work, lease=None,
            loads={w: loads[w] for w in eligible_workers},
            eligible_workers=eligible_workers, authority_verified=True)
    except Exception:
        return hold("HOLD_LOAD_UNVERIFIED")


def observe_shadow_plan(work, *, lease, eligible_workers, read_page, clock,
                        authority_verified=False):
    """Read-only orchestration; existing leases require no load scan."""
    from fc_federated_load import read_fleet_loads
    snapshot = None
    if authority_verified is True and lease is None:
        try:
            snapshot = read_fleet_loads(read_page=read_page, clock=clock,
                                       authority_verified=True)
        except Exception:
            return dict(mode="SHADOW", status="HOLD_LOAD_UNVERIFIED",
                        worker=None, dispatch_authorized=False)
    return shadow_plan_from_snapshot(work, lease=lease, snapshot=snapshot,
        eligible_workers=eligible_workers, clock=clock,
        authority_verified=authority_verified)


def shadow_dispatch_comparison(work, *, static_worker, lease, snapshot,
                               eligible_workers, clock, enabled=False,
                               authority_verified=False):
    """Diagnostic hook for existing dispatch sites; never changes routing.

    Disabled by default. No network, writes, or dispatch calls here.
    The caller must not consume proposed_worker as a routing decision.
    """
    if enabled is not True:
        return None
    if type(static_worker) is not str or static_worker not in FLEET:
        return dict(mode="SHADOW", status="HOLD_STATIC_WORKER",
                    proposed_worker=None, dispatch_authorized=False)
    plan = shadow_plan_from_snapshot(work, lease=lease, snapshot=snapshot,
        eligible_workers=eligible_workers, clock=clock,
        authority_verified=authority_verified)
    proposed = plan["worker"]
    return dict(mode="SHADOW", status=plan["status"],
                static_worker=static_worker, proposed_worker=proposed,
                differs=None if proposed is None else proposed != static_worker,
                dispatch_authorized=False)
