"""Read-only authenticated lease snapshot for PATCH_EXEC; no dispatch authority."""
import base64
import json
from fc_blob_identity import git_blob_sha
from fc_remote_cas import observe_remote_file
from fc_work_lease import validate_lease, validate_work, work_id

HUB = 'gattomarcomix/FloppyCert'


def acquire_authenticated_lease(work, *, expected_head, read, now, allowed_states=('CLAIMED',)):
    """Use an authenticated GitHub GET reader; reject drift and stale claims.

    This is only provenance evidence. It does NOT authorize a CAS or dispatch.
    """
    work = validate_work(work)
    if type(now) is not int or now < 1:
        raise ValueError('PATCH_EXEC_LEASE_CLOCK')
    path = 'registry/work_leases/' + work_id(work) + '.json'
    head, blob = observe_remote_file(HUB, 'main', path, read)
    if head != expected_head or not blob:
        raise ValueError('PATCH_EXEC_LEASE_HEAD')
    item = read(HUB, '/git/blobs/' + blob)
    if item.get('encoding') != 'base64' or item.get('sha') != blob:
        raise ValueError('PATCH_EXEC_LEASE_BLOB')
    raw = base64.b64decode(''.join(item['content'].split()), validate=True)
    if git_blob_sha(raw) != blob:
        raise ValueError('PATCH_EXEC_LEASE_DIGEST')
    lease = validate_lease(json.loads(raw), work)
    if (type(allowed_states) is not tuple or not allowed_states
            or any(state not in ('CLAIMED', 'DISPATCH_UNKNOWN', 'RUN_BOUND') for state in allowed_states)
            or lease['state'] not in allowed_states
            or (lease['state'] == 'CLAIMED' and now >= lease['expires_at'])):
        raise ValueError('PATCH_EXEC_LEASE_NOT_LIVE')
    if observe_remote_file(HUB, 'main', path, read) != (head, blob):
        raise ValueError('PATCH_EXEC_LEASE_DRIFT')
    return lease


def acquire_authenticated_operation(request, work, *, expected_head, read, now, allowed_states=('CLAIMED',)):
    """Authenticate queue row and lease against one stable hub HEAD.

    This snapshot is read-only and grants no dispatch/reconciliation authority.
    """
    from fc_remote_cas import observe_remote_file
    from fc_blob_identity import git_blob_sha
    import hashlib
    from fc_work_lease import validate_work
    if type(request) is not dict or type(request.get('patch_exec')) is not dict:
        raise ValueError('PATCH_EXEC_OPERATION_REQUEST')
    work = validate_work(work)
    manifest = request['patch_exec']
    if (request.get('id') != manifest.get('request_id') or
            request.get('sha') != work['source_sha'] or
            manifest.get('repository') != HUB or manifest.get('branch') != 'main' or
            request.get('service') != 'DEV_TEST' or
            request.get('test') != 'patch_exec_alignment_fixture'):
        raise ValueError('PATCH_EXEC_OPERATION_IDENTITY')
    canonical = json.dumps(dict(request_id=request['id'], patch_exec=manifest),
                           sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')
    if hashlib.sha256(canonical).hexdigest() != work['config_digest']:
        raise ValueError('PATCH_EXEC_OPERATION_DIGEST')
    path = 'registry/fc011_requests.json'
    head, blob = observe_remote_file(HUB, 'main', path, read)
    if head != expected_head or not blob:
        raise ValueError('PATCH_EXEC_OPERATION_HEAD')
    item = read(HUB, '/git/blobs/' + blob)
    if type(item) is not dict or item.get('sha') != blob or item.get('encoding') != 'base64':
        raise ValueError('PATCH_EXEC_OPERATION_BLOB')
    raw = base64.b64decode(''.join(item['content'].split()), validate=True)
    if git_blob_sha(raw) != blob:
        raise ValueError('PATCH_EXEC_OPERATION_BLOB_DIGEST')
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError('PATCH_EXEC_OPERATION_DUPLICATE_KEY')
            result[k] = v
        return result
    rows = json.loads(raw, object_pairs_hook=unique)['requests']
    matches = [row for row in rows if type(row) is dict and row.get('id') == request['id']]
    if len(matches) != 1 or matches[0] != request:
        raise ValueError('PATCH_EXEC_OPERATION_PREIMAGE')
    lease = acquire_authenticated_lease(work, expected_head=expected_head, read=read, now=now, allowed_states=allowed_states)
    if observe_remote_file(HUB, 'main', path, read) != (head, blob):
        raise ValueError('PATCH_EXEC_OPERATION_DRIFT')
    return lease
