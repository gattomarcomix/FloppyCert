"""Read-only fleet load snapshots using authenticated workflow pagination."""
from fc_federated_identity import FLEET
from fc_dispatch_evidence import WORKFLOWS

ACTIVE = frozenset(("queued", "in_progress", "requested", "waiting", "pending"))
MAX_AGE = 120


def read_fleet_loads(*, read_page, clock, authority_verified=False):
    """Return a bounded-age observation, not an atomic capacity reservation."""
    if authority_verified is not True:
        raise ValueError("LOAD_AUTHORITY")
    start = clock()
    if type(start) is not int or start < 0:
        raise ValueError("LOAD_CLOCK")

    def scan():
        result = {}
        for worker in FLEET:
            seen = set()
            active = set()
            for workflow in WORKFLOWS.values():
                cursor = None
                cursors = set()
                while True:
                    rows, next_cursor = read_page(worker, workflow, cursor)
                    if type(rows) is not list:
                        raise ValueError("LOAD_ROWS")
                    for row in rows:
                        if type(row) is not dict:
                            raise ValueError("LOAD_ROW")
                        oid = row.get("id")
                        if type(oid) is not int or oid < 1 or oid in seen:
                            raise ValueError("LOAD_RUN_ID")
                        seen.add(oid)
                        if row.get("repository", {}).get("full_name") != worker:
                            raise ValueError("LOAD_REPOSITORY")
                        status = row.get("status")
                        if type(status) is not str or status not in ACTIVE | {"completed"}:
                            raise ValueError("LOAD_STATUS")
                        if status in ACTIVE:
                            active.add((oid, workflow, status))
                    if next_cursor is None:
                        break
                    if type(next_cursor) is not str or not next_cursor or next_cursor in cursors:
                        raise ValueError("LOAD_CURSOR")
                    cursors.add(next_cursor)
                    cursor = next_cursor
            result[worker] = active
        return result

    first = scan()
    second = scan()
    end = clock()
    if type(end) is not int or end < start or end-start > MAX_AGE:
        raise ValueError("LOAD_STALE")
    if first != second:
        raise ValueError("LOAD_DRIFT")
    return dict(observed_from=start, observed_until=end,
                loads={worker: len(second[worker]) for worker in FLEET})


def fresh_loads(snapshot, *, now):
    if type(snapshot) is not dict or set(snapshot) != {"observed_from", "observed_until", "loads"}:
        raise ValueError("LOAD_SNAPSHOT")
    start, end = snapshot["observed_from"], snapshot["observed_until"]
    if any(type(n) is not int for n in (start, end, now)) or not 0 <= start <= end <= now or now-start > MAX_AGE:
        raise ValueError("LOAD_STALE")
    loads = snapshot["loads"]
    if type(loads) is not dict or set(loads) != set(FLEET):
        raise ValueError("LOAD_COVERAGE")
    if any(type(n) is not int or n < 0 for n in loads.values()):
        raise ValueError("LOAD_COUNT")
    return dict(loads)
