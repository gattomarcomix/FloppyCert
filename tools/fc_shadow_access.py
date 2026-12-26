"""Dedicated read-only shadow access; never fall back to dispatch credentials."""
from fc_dispatch_transport import workflow_page_reader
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
