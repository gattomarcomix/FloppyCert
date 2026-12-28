"""Read-only G3 adapter. No dispatch or persistence authority is granted here."""
import os
import re
from pathlib import Path
from hashlib import sha256
from copy import deepcopy

from fc_federated_identity import resolve_worker
PIN = 'FC011_APPROVAL_INDEX_SHA256'
INDEX = 'config/fc011_approval_index.json'

def live_pin(api, env):
    node = resolve_worker(env.get('GITHUB_REPOSITORY'))
    if not node: raise ValueError('G3_NODE')
    token = env.get('FC011_PIN_READ_TOKEN')
    if not token:
        raise ValueError('G3_PIN_TOKEN_ABSENT')
    row = api('GET', '/repos/'+node+'/actions/variables/'+PIN, token)
    if type(row) is not dict or row.get('_error') or row.get('name') != PIN:
        raise ValueError('G3_PIN_UNAVAILABLE')
    value = row.get('value')
    if type(value) is not str or not re.fullmatch('[0-9a-f]{64}', value):
        raise ValueError('G3_PIN_INVALID')
    return value

def verify_pin(api, env, raw):
    pin = live_pin(api, env)
    if pin != env.get(PIN) or sha256(raw).hexdigest() != pin:
        raise ValueError('G3_PIN_DRIFT')
    return pin

def pertinent(row):
    return (row.get('service') == 'DEV_TEST' and
            row.get('test') == 'patch_exec_alignment_fixture' and
            row.get('state') in ('PENDING','RUNNING','DISPATCHED_UNCONFIRMED','SUSPENDED') and
            isinstance(row.get('patch_exec'), dict) and
            resolve_worker(row['patch_exec'].get('repository')) is not None and
            row['patch_exec'].get('branch') == 'main')

def build_context(row, *, api, token, env, checkout, observe, lookup, acquire):
    node = resolve_worker(env.get('GITHUB_REPOSITORY'))
    if not node or not token:
        raise ValueError('G3_CREDENTIALS_OR_NODE')
    if not pertinent(row) or row['patch_exec']['repository'] != node:
        raise ValueError('G3_NOT_PERTINENT')
    raw = (Path(checkout)/INDEX).read_bytes()
    pin = verify_pin(api, env, raw)
    def read(repo, suffix):
        if repo != node: raise ValueError('G3_NODE')
        result = api('GET', '/repos/'+repo+suffix, token)
        if type(result) is not dict or result.get('_error'): raise ValueError('G3_READ')
        return result
    from hashlib import sha1
    head, blob = observe(node, 'main', INDEX, read)
    if blob != sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest():
        raise ValueError('G3_INDEX_DRIFT')
    approval = lookup(Path(checkout), env)(row['id'])
    if type(approval) is not dict: raise ValueError('G3_APPROVAL_ABSENT')
    scope = approval['scope']
    ctx = dict(expected_head=head, authorized_workflow_sha=scope['workflow_sha'],
               authorized_workflow_blob=scope['workflow_blob'])
    verified = acquire(deepcopy(row), ctx)
    if verified.get('authority_verified') is not True: raise ValueError('G3_AUTHORITY')
    if verify_pin(api, env, raw) != pin: raise ValueError('G3_PIN_DRIFT')
    # No caller-supplied transport, CAS or provenance flag is returned.
    return ctx

def revalidate(row, ctx, *, rebuild):
    if rebuild(deepcopy(row)) != ctx:
        raise ValueError('G3_AUTHORITY_DRIFT')
    return True

def guarded_execute(row, ctx, *, rebuild, execute):
    """Last check before CAS submission; CAS itself must still bind expected HEAD."""
    def call(*args, **kwargs):
        revalidate(row, ctx, rebuild=rebuild)
        return execute(*args, **kwargs)
    return call


def execution_revision(row, ctx, lease, read, compare):
    """Derive the dispatch snapshot from the CAS chain, never from a run title."""
    import json
    from fc_blob_identity import git_blob_sha
    from fc_federated_identity import HUB
    queue = 'registry/fc011_requests.json'
    path = 'registry/work_leases/' + lease['work_id'] + '.json'
    base = ctx['authorized_workflow_sha']
    head = ctx['expected_head']
    def require(ok):
        if not ok:
            raise ValueError('PATCH_EXEC_CAS_LINEAGE')
    def file_at(oid, name):
        import base64
        entry = read(HUB, '/contents/'+name+'?ref='+oid)
        data = base64.b64decode(''.join(entry['content'].split()), validate=True)
        require(entry['type']=='file' and entry['path']==name and entry['encoding']=='base64'
                and git_blob_sha(data)==entry['sha'])
        return data
    def parent(oid, filename, status, sha):
        require(bool(re.fullmatch('[a-f0-9]{40}', oid)))
        commit = read(HUB, '/commits/'+oid)
        require(commit['sha']==oid and len(commit['parents'])==1 and len(commit['files'])==1)
        change = commit['files'][0]
        require(change['filename']==filename and change['status']==status and change['sha']==sha
                and commit['author']['login']=='github-actions[bot]'
                and commit['commit']['verification']['verified'] is True)
        previous = commit['parents'][0]['sha']
        require(bool(re.fullmatch('[a-f0-9]{40}', previous)) and previous != oid)
        return previous
    def lease_sha(value):
        return git_blob_sha((json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode())
    require(row['state']=='PENDING' and row['classification']=='DISPATCHED_UNCONFIRMED'
            and lease['state'] in ('DISPATCH_UNKNOWN','RUN_BOUND')
            and lease['epoch']==lease['attempt']==1 and lease['expires_at']==ctx['approval_expiry'])
    if lease['state']=='RUN_BOUND':
        head = parent(head, path, 'modified', lease_sha(lease))
    revision = head
    intent_parent = parent(head, queue, 'modified', ctx['observed_request_blob'])
    unknown = dict(lease,state='DISPATCH_UNKNOWN',run_id=None)
    claim_head = parent(intent_parent, path, 'modified', lease_sha(unknown))
    origin = parent(claim_head, path, 'added', lease_sha(dict(unknown,state='CLAIMED')))
    require(bool(re.fullmatch('[a-f0-9]{40}', base)))
    if origin != base:
        delta = compare(base,origin)
        allowed = {queue, INDEX, ctx['approval_scope']['manifest_path']}
        require(delta['status']=='ahead' and delta['merge_base_commit']['sha']==base
                and 1 <= len(delta['files']) <= len(allowed)
                and all(f['filename'] in allowed and f['status'] in ('added','modified')
                        for f in delta['files']))
    require(git_blob_sha(file_at(revision,'.github/workflows/fc011-devtest.yml'))
            ==ctx['authorized_workflow_blob'])
    def unique(pairs):
        require(len(dict(pairs))==len(pairs))
        return dict(pairs)
    old = json.loads(file_at(origin,queue),object_pairs_hook=unique)
    matches = [r for r in old['requests'] if r['id']==row['id']]
    require(len(matches)==1 and matches[0]['state']=='PENDING' and not matches[0].get('dispatched_at'))
    matches[0].update(classification='DISPATCHED_UNCONFIRMED', dispatched_at=row['dispatched_at'])
    require(matches[0]==row and git_blob_sha((json.dumps(old,indent=2,allow_nan=False)+'\n').encode())
            ==ctx['observed_request_blob'])
    return revision
