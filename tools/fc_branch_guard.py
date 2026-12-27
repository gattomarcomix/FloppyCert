"""Legacy local lookups for machine consumers only. No chat CLI."""
import json

REGISTRY = "registry/authorized_branches.json"


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)



def authorized(registry, actor, repo, branch):
    reserved = set(registry.get("reserved") or [])
    matches = [
        a for a in registry.get("associations") or []
        if a.get("actor") == actor and a.get("repository") == repo
    ]
    if not matches:
        return False, "NO_ASSOCIATION"

    allowed = set()
    for a in matches:
        allowed.update(a.get("authorized_branches") or [])

    if branch not in allowed:
        return False, "NOT_AUTHORIZED"

    if branch in reserved:
        cert_repos = {
            "gattomarcomix/FloppyCert",
            "gattomarcomix/FloppyCert-A",
            "gattomarcomix/FloppyCert-B",
            "gattomarcomix/FloppyCert-C",
        }

        maintenance_authorized = (
            branch == "main"
            and repo in cert_repos
            and actor in {"LINE-0", "FLOPPYCERT-ALIGNMENT"}
            and any(
                branch in (a.get("authorized_branches") or [])
                and a.get("authority")
                and a.get("scope")
                for a in matches
            )
        )

        if actor != "FloppyCert-poller" and not maintenance_authorized:
            return False, "RESERVED_BRANCH"

    return True, "OK"


if __name__ == "__main__":
    raise SystemExit("Retired CLI. See FCP section 11.")
