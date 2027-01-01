"""Generate one review scope from committed Hub data. No approval or API writes."""
import hashlib
import json
import subprocess
import sys

from fc011_manifest_acquisition import patch_path
from fc011_patch_contract import SELECTOR, resolve, verified_image
from fc011_remote_exec import REGISTRY, patch_authorized_identity
from fc_blob_identity import git_blob_sha

HUB = 'gattomarcomix/FloppyCert'
WORKFLOW = '.github/workflows/fc011-devtest.yml'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def scope_for(rid, revision, read):
    path = patch_path(rid)
    rows = json.loads(read(REGISTRY))['requests']
    row, = [r for r in rows if r['id'] == rid]
    m = row['patch_exec']
    if (set(row) != set('id request_id repository branch sha service test requester state patch_exec'.split())
            or row['state'] != 'PENDING' or row.get('dispatched_at') or row.get('run_id')
            or row.get('classification') or row['request_id'] != rid or m['request_id'] != rid
            or row['repository'] != HUB or row['branch'] != 'main'
            or row['service'] != 'DEV_TEST' or row['test'] != SELECTOR
            or row['requester'] != m['actor'] or m.get('patch_version') != 2):
        raise ValueError('PATCH_EXEC_REVIEW_IDENTITY')
    registry = read('registry/authorized_branches.json')
    resolve(row, SELECTOR, HUB, json.loads(registry))
    if git_blob_sha(registry) != m['registry_blob'] or read(path) != canonical(m):
        raise ValueError('PATCH_EXEC_REVIEW_DRIFT')
    verified_image(m, read(m['path']))
    return dict(request_id=rid, repository=HUB, branch='main', candidate=row['sha'],
                request_digest=hashlib.sha256(canonical(patch_authorized_identity(row))).hexdigest(),
                config_digest=hashlib.sha256(canonical(dict(request_id=rid, patch_exec=m))).hexdigest(),
                manifest_path=path, manifest_revision=revision, workflow_sha=revision,
                workflow_blob=git_blob_sha(read(WORKFLOW)))


if __name__ == '__main__':
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
    def read(path):
        return subprocess.check_output(['git', 'show', revision + ':' + path])
    scope = scope_for(sys.argv[1], revision, read)
    subprocess.check_call(['git', 'merge-base', '--is-ancestor', scope['candidate'], revision])
    for name in ('registry/authorized_branches.json', json.loads(read(scope['manifest_path']))['path']):
        if read(name) != subprocess.check_output(['git', 'show', scope['candidate'] + ':' + name]):
            raise ValueError('PATCH_EXEC_CANDIDATE_DRIFT')
    print(json.dumps(scope, sort_keys=True, indent=2))
