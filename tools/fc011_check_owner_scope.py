"""Offline preflight for a pending Hub request. Never activates or dispatches."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from fc011_approval_provider import deployment_approval_lookup, permits_patch
from fc011_prepare_scope import scope_for


def check(root, env, rid, now):
    entry = deployment_approval_lookup(root, env)(rid)
    if not entry or entry.get('authority') != 'OWNER_PIN':
        raise ValueError('owner_entry_missing')
    if type(entry.get('schema_version')) is not int or entry['schema_version'] != 1:
        raise ValueError('owner_schema')
    expiry = datetime.strptime(entry['expires_at'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    if now >= expiry:
        raise ValueError('owner_expired')

    def read(path):
        return (root / path).read_bytes()

    scope = entry['scope']
    expected = scope_for(rid, scope['manifest_revision'], read)
    if expected != scope:
        raise ValueError('owner_scope_drift')
    manifest = json.loads(read(expected['manifest_path']))
    if not permits_patch(entry, dict(patch_exec=manifest)):
        raise ValueError('owner_ineligible')
    return 'LOCAL_SCOPE_MATCH'


if __name__ == '__main__':
    print(check(Path(__file__).resolve().parents[1], os.environ,
                sys.argv[1], datetime.now(timezone.utc)))
