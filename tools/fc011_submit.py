"""Owner-side submission only. Build and execution stay on GitHub Actions."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from fc011_private_pointer import CHAT, PREFIX, QUEUE, require, unique
from fc011_production_admission import request_digest
from fc011_production_scope import REPOSITORY, validate_scope
from fc_blob_identity import git_blob_sha

HUB = 'gattomarcomix/FloppyCert'


def gh(path, body=None, method='GET'):
    cmd = ['gh', 'api', '--hostname', 'github.com', path, '--method', method]
    if body is not None:
        cmd += ['--input', '-']
    proc = subprocess.run(cmd, input=json.dumps(body).encode() if body else b'',
                          capture_output=True, timeout=60)
    data = json.loads(proc.stdout, object_pairs_hook=unique)
    if proc.returncode and method == 'GET' and data.get('status') == '404':
        return None
    require(proc.returncode == 0 and not (isinstance(data, dict) and data.get('errors')))
    return data


def decode(item, path):
    require(item['type'] == 'file' and item['path'] == path and item['encoding'] == 'base64')
    raw = base64.b64decode(''.join(item['content'].split()), validate=True)
    require(git_blob_sha(raw) == item['sha'])
    return raw


def images(delta, sha, call):
    require(0 < len(delta) <= 65536 and delta.endswith(b'\n')
            and b'\r' not in delta and b'\0' not in delta)
    name = delta.decode('utf8').split('\n', 1)[0].removeprefix('--- a/')
    require(re.fullmatch(r'(?:[A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*\.[ch]', name)
            and delta.startswith(f'--- a/{name}\n+++ b/{name}\n@@ '.encode()))
    before = decode(call('repos/'+REPOSITORY+'/contents/'+name+'?ref='+sha), name)
    require(len(before) <= 524288)
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(before)
        def apply(*args):
            return subprocess.run(['git', 'apply', *args, '-'], cwd=tmp, input=delta,
                                  capture_output=True, check=True, timeout=20).stdout
        require(re.fullmatch(rb'[0-9]+\t[0-9]+\t'+re.escape(name.encode())+b'\0',
                             apply('--numstat', '-z')))
        apply()
        require(target.is_file() and not target.is_symlink() and target.stat().st_size <= 524288)
        after = target.read_bytes()
        require(before != after)
        return git_blob_sha(before), git_blob_sha(after)


def submit(sha, delta, call=gh):
    require(0 < len(delta) <= 65536)
    require(re.fullmatch('[a-f0-9]{40}', sha) and call('user')['login'] == 'gattomarcomix')
    private = 'repos/'+CHAT
    hub = 'repos/'+HUB
    meta = call(private)
    require(meta['full_name'] == CHAT and meta['fork'] is False and meta['private'] is True)
    source = call('repos/'+REPOSITORY)
    require(source['private'] is True and source['full_name'] == REPOSITORY and source['fork'] is False)
    parent = call(hub+'/git/ref/heads/main')['object']['sha']
    require(re.fullmatch('[a-f0-9]{40}', parent))
    path = 'registry/authorized_branches.json'
    registry = json.loads(decode(call(hub+'/contents/'+path+'?ref='+parent), path),
                          object_pairs_hook=unique)
    heads = call('repos/'+REPOSITORY+'/commits/'+sha+'/branches-where-head?per_page=100')
    require(len(heads) < 100)
    actor, branch = single_scope(registry, heads, sha)
    digest = hashlib.sha256(delta).hexdigest()
    rid = request_digest([HUB, actor, branch, sha, digest])[:32]
    pointer_path = PREFIX+rid+'.json'
    url = private+'/contents/'+QUEUE
    item = call(url+'?ref=main')
    queue = json.loads(decode(item, QUEUE), object_pairs_hook=unique) if item else {'requests': []}
    rows = queue['requests']
    require(type(rows) is list)
    matches = [r for r in rows if isinstance(r, dict) and r.get('id') == rid]
    require(len(matches) <= 1)
    old = call(hub+'/contents/'+pointer_path+'?ref='+parent)
    if old:
        require(len(matches) == 1)
        require(json.loads(decode(old, pointer_path), object_pairs_hook=unique) ==
                dict(schema_version=1, request_id=rid, private_ref=request_digest(matches[0])))
        return rid
    pre, post = images(delta, sha, call)
    patch = dict(request_id=rid, actor=actor, repository=REPOSITORY, branch=branch,
                 expected_head=sha, patch_version=2, publication_authorized=False,
                 patch_repository=CHAT, patch_blob=git_blob_sha(delta), patch_size=len(delta),
                 patch_sha256=digest, preimage=pre, expected_postimage=post)
    row = dict(id=rid, requester=actor, repository=REPOSITORY, branch=branch, sha=sha,
               service='DEV_TEST', test='patch_exec_private_build', state='PENDING',
               worker_parent=parent, patch_exec=patch)
    if matches:
        require(dict(matches[0], worker_parent=parent) == row)
    else:
        delta_path = 'registry/fc011-private-deltas/'+rid+'.patch'
        dest = private+'/contents/'+delta_path
        prior = call(dest+'?ref=main')
        if prior:
            require(decode(prior, delta_path) == delta)
        else:
            body = dict(branch='main', message='FC011 private delta', content=encode(delta))
            require(call(dest, body, 'PUT')['content']['sha'] == patch['patch_blob'])
        rows.append(row)
    if not matches or matches[0] != row:
        if matches:
            matches[0].update(row)
        raw = json.dumps(queue, sort_keys=True, allow_nan=False).encode()
        require(len(raw) < 1000000)
        body = dict(branch='main', message='FC011 private queue update', content=encode(raw))
        if item:
            body['sha'] = item['sha']
        require(call(url, body, 'PUT')['content']['sha'] == git_blob_sha(raw))
    pointer = dict(schema_version=1, request_id=rid, private_ref=request_digest(row))
    raw_pointer = json.dumps(pointer).encode()
    request = dict(branch=dict(repositoryNameWithOwner=HUB, branchName='main'),
                   expectedHeadOid=parent, message=dict(headline='FC011 owner DEV_TEST '+rid),
                   fileChanges=dict(additions=[dict(path=pointer_path,
                       contents=encode(raw_pointer))]))
    query = 'mutation($input:CreateCommitOnBranchInput!){createCommitOnBranch(input:$input){commit{oid}}}'
    try:
        result = call('graphql', dict(query=query, variables=dict(input=request)), 'POST')
        require(re.fullmatch('[a-f0-9]{40}', result['data']['createCommitOnBranch']['commit']['oid']))
    except (subprocess.TimeoutExpired, OSError, ValueError, KeyError, TypeError):
        # A lost response can follow a successful CAS. Never replay the mutation.
        published = call(hub+'/contents/'+pointer_path+'?ref=main')
        if published is None:
            raise
        require(decode(published, pointer_path) == raw_pointer)
    return rid


def single_scope(registry, heads, sha):
    match, = [(a['actor'], h['name']) for a in registry['associations'] for h in heads
              if h['commit']['sha'] == sha and a['repository'] == REPOSITORY
              and validate_scope(a['actor'], REPOSITORY, h['name'], registry)]
    return match


def encode(data):
    return base64.b64encode(data).decode()


if __name__ == '__main__':
    try:
        print(submit(sys.argv[1], sys.stdin.buffer.read(65537)))
    except Exception:
        sys.exit('FC011 submission failed or unconfirmed')
