"""Offline proposal only. The owner pins the reviewed bytes independently."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone

from fc011_approval_provider import build_approval_lookup, permits_patch
from fc011_prepare_scope import scope_for


def proposal(ids, expires, revision, read, candidate_check):
    expiry = datetime.strptime(expires, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    if not ids or expiry <= datetime.now(timezone.utc):
        raise ValueError('empty_or_expired_batch')
    index = json.loads(read('config/fc011_approval_index.json'))
    if index != {'schema_version': 1, 'approvals': []}:
        raise ValueError('existing_index_requires_explicit_review')
    for rid in sorted(ids):
        scope = scope_for(rid, revision, read)
        manifest = json.loads(read(scope['manifest_path']))
        entry = dict(schema_version=1, authority='OWNER_PIN', decision='REQUIRE_LIVE_PIN',
                     revoked=False, expires_at=expires, scope=scope)
        if not permits_patch(entry, dict(patch_exec=manifest)):
            raise ValueError('outside_public_test_boundary')
        candidate_check(scope['candidate'], manifest['path'])
        index['approvals'].append(entry)
    build_approval_lookup(index)
    return (json.dumps(index, indent=2, sort_keys=True) + '\n').encode('ascii')


if __name__ == '__main__':
    def git(*args):
        return subprocess.check_output(['git', *args])
    head = git('rev-parse', 'HEAD').decode().strip()
    def read(path):
        return git('show', head + ':' + path)
    def check(candidate, target):
        git('merge-base', '--is-ancestor', candidate, head)
        for path in ('registry/authorized_branches.json', target):
            if read(path) != git('show', candidate + ':' + path):
                raise ValueError('candidate_drift')
    raw = proposal(sys.argv[2:], sys.argv[1], head, read, check)
    print(hashlib.sha256(raw).hexdigest(), file=sys.stderr)
    sys.stdout.buffer.write(raw)
