"""Read-only routine CI. Derive tests from committed code, never execute queue payloads."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from fc011_patch_contract import PATH, SELECTOR, build_delta, require, resolve
from fc011_patch_worker import isolated
from fc_blob_identity import git_blob_sha

HUB = 'gattomarcomix/FloppyCert'
REG = 'registry/authorized_branches.json'
QUEUE = 'registry/fc011_requests.json'
ROOT = Path(__file__).resolve().parents[1]
POLICY = 'alignment-exact-errors-v1'


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def derive(before):
    old = b'with self.assertRaisesRegex(ValueError, "NONLOCAL_TARGET"):'
    new = b'with self.assertRaisesRegex(ValueError, "^ALIGNMENT_NONLOCAL_TARGET$"):'
    if old not in before:
        return before, None
    image = before.replace(old, new)
    return image, build_delta(PATH, before, image)


def match(row, manifest, registry, delta):
    rid = row['id']
    require(row.get('request_id') == rid and row.get('requester') == 'FLOPPYCERT-ALIGNMENT'
            and row.get('repository') == HUB and row.get('branch') == 'main'
            and row.get('service') == 'DEV_TEST' and row.get('test') == SELECTOR
            and row.get('state') == 'PENDING' and not row.get('dispatched_at')
            and row.get('run_id') is None, 'ineligible row')
    expected = dict(delta, actor='FLOPPYCERT-ALIGNMENT', repository=HUB, branch='main',
                    registry_blob=git_blob_sha(registry), request_id=rid, expected_head=row['sha'])
    require(manifest == canonical(expected) == canonical(row['patch_exec']), 'outside routine scope')
    resolve(row, SELECTOR, HUB, json.loads(registry))
    return hashlib.sha256(manifest).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()


def main():
    env = os.environ
    head = git('rev-parse', 'HEAD')
    require(env['GITHUB_REPOSITORY'] == HUB and env['GITHUB_REF'] == 'refs/heads/main'
            and env['GITHUB_SHA'] == head and env['GITHUB_EVENT_NAME'] in ('push','workflow_dispatch'),
            'wrong checkout')
    require(not git('status','--porcelain'), 'dirty checkout')
    before = (ROOT/PATH).read_bytes()
    image, delta = derive(before)
    registry = (ROOT/REG).read_bytes()
    rows = json.loads((ROOT/QUEUE).read_bytes())['requests']
    matches = []
    for row in rows:
        rid = row.get('id')
        if not delta or not row.get('patch_exec') or not isinstance(rid,str) or not re.fullmatch(
                r'[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',rid):
            continue
        try:
            require(sum(r.get('id') == rid or r.get('request_id') == rid for r in rows) == 1, 'duplicate')
            path = ROOT/'inbox'/'LINE-0'/(rid+'.json')
            require(path.resolve() == path and path.is_file(), 'manifest')
            digest = match(row, path.read_bytes(), registry, delta)
            sha = row['sha']
            require(git('merge-base', sha, head) == sha, 'ancestry')
            require(not git('diff','--name-only',sha,head,'--',REG,'config/fc_fleet.json',
                            'tools/fc_*.py','tools/test_fc_alignment_*.py','tools/fc011_patch_worker.py',
                            'tools/fc011_patch_contract.py'), 'suite drift')
            matches.append(dict(request_id=rid, candidate=sha, manifest_sha256=digest))
        except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError):
            continue
    with tempfile.TemporaryDirectory() as tmp:
        require(isolated(ROOT, {'path':PATH}, image, tmp) == 0, 'regression failed')
    require(not git('status','--porcelain') and git('rev-parse','HEAD') == head, 'workspace drift')
    receipt = dict(policy=POLICY, policy_blob=git_blob_sha(Path(__file__).read_bytes()),
                   revision=head, run_id=int(env['GITHUB_RUN_ID']), attempt=int(env['GITHUB_RUN_ATTEMPT']),
                   preimage=git_blob_sha(before), postimage=git_blob_sha(image),
                   patch_sha256=delta['patch_sha256'] if delta else None,
                   matches=matches, diagnostic_passed=True, publication_authorized=False,
                   dispatch_authorized=False, westa_attested=False)
    raw = canonical(receipt)
    (Path(env['RUNNER_TEMP'])/'routine.json').write_bytes(raw)
    print('ROUTINE_RECEIPT',raw.decode())
    print('ROUTINE_SHA256',hashlib.sha256(raw).hexdigest())


if __name__ == '__main__':
    main()
