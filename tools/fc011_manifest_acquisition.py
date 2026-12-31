"""Staged immutable manifest acquisition; caller supplies trusted approval."""
import json
import re
import base64
from urllib.parse import quote

def acquire_manifest(api, token, path, revision, approved_revision, *, public_node=None, expected_bytes=None):
    """Read manifest at an independently approved immutable revision."""
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("invalid_manifest_revision")
    if revision != approved_revision:
        raise ValueError("manifest_revision_not_approved")
    if not isinstance(path, str) or not re.fullmatch(r"inbox/LINE-0/[A-Za-z0-9_.-]+\.json", path):
        raise ValueError("invalid_manifest_path")
    if not token:
        raise ValueError("missing_private_manifest_token")
    if public_node is None:
        repository = "gattomarcomix/FloppyChat"  # historical non-PATCH callers only
    else:
        from fc_federated_identity import resolve_worker
        repository = resolve_worker(public_node)
        if not repository:
            raise ValueError("invalid_public_node")
    item = api("GET", "/repos/" + repository + "/contents/" + quote(path, safe="/") + "?ref=" + revision, token)
    if item.get("_error") or item.get("type") != "file" or item.get("path") != path or item.get("encoding") != "base64":
        raise ValueError("manifest_unavailable")
    raw = base64.b64decode("".join(item["content"].split()), validate=True)
    import hashlib
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if blob != item.get("sha"):
        raise ValueError("manifest_blob_mismatch")
    if public_node is not None and (not isinstance(expected_bytes, bytes) or raw != expected_bytes):
        raise ValueError('PATCH_EXEC_AUTHORITY_MANIFEST')
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate_manifest_key")
            result[k] = v
        return result
    document = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(document, dict):
        raise ValueError("invalid_manifest_document")
    return document


def patch_path(request_id):
    if not isinstance(request_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,99}', request_id):
        raise ValueError('PATCH_EXEC_MANIFEST_ID')
    return 'inbox/LINE-0/' + request_id + '.json'


def _public_repository(api, token, node):
    from fc_federated_identity import resolve_worker
    if not resolve_worker(node) or not token:
        raise ValueError('PATCH_EXEC_REPOSITORY_IDENTITY')
    repo = api('GET', '/repos/'+node, token)
    if repo.get('_error') or repo.get('full_name') != node:
        raise ValueError('PATCH_EXEC_REPOSITORY_IDENTITY')
    if repo.get('private') is not False or repo.get('fork') is not False:
        raise ValueError('PATCH_EXEC_WORKFLOW_VISIBILITY_HOLD')


def _payload(row, node, head, read):
    """Validate public alignment deltas against live and candidate blobs."""
    from fc011_patch_contract import SELECTOR, general, verified_image, resolve
    from fc_remote_cas import observe_remote_file
    from fc_blob_identity import git_blob_sha
    m = row['patch_exec']
    fields = set('repository branch actor request_id expected_head registry_blob path preimage '
                 'expected_postimage patch_size patch_base64 patch_sha256 publication_authorized'.split())
    if type(m) is dict and general(m):
        fields.add('patch_version')
    if (type(m) is not dict or set(m) != fields or type(m['patch_size']) is not int
            or m['request_id'] != row['id'] or row['requester'] != 'FLOPPYCERT-ALIGNMENT'
            or row['service'] != 'DEV_TEST' or row['test'] != SELECTOR
            or m['repository'] != node or m['publication_authorized'] is not False):
        raise ValueError('PATCH_EXEC_PUBLIC_FIELDS')
    def snapshot(path, expected):
        if observe_remote_file(node, 'main', path, read) != (head, expected):
            raise ValueError('PATCH_EXEC_PUBLIC_BASE')
        data = read(node, '/git/blobs/'+expected)
        raw = base64.b64decode(''.join(data['content'].split()), validate=True)
        if data.get('encoding') != 'base64' or data.get('sha') != expected or git_blob_sha(raw) != expected:
            raise ValueError('PATCH_EXEC_PUBLIC_BLOB')
        return raw
    registry = json.loads(snapshot('registry/authorized_branches.json', m['registry_blob']))
    resolve(row, SELECTOR, node, registry)
    PATH = m['path']
    verified_image(m, snapshot(PATH, m['preimage']))
    # A SHA from the request must actually resolve to this public fixture on the node.
    candidate = read(node, '/contents/'+PATH+'?ref='+m['expected_head'])
    if (candidate.get('type') != 'file' or candidate.get('path') != PATH
            or candidate.get('sha') != m['preimage']):
        raise ValueError('PATCH_EXEC_PUBLIC_CANDIDATE')
    return json.dumps(m, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def stage_public_patch(request_id, expected_head):
    """Explicit producer for authorized intake only. Never called by the poller."""
    from fc011_remote_exec import _patch_transport, REGISTRY
    from fc011_patch_authenticated_read import bind_authenticated_readers, HUB
    from fc_remote_cas import observe_remote_file, remote_file_transaction, graphql_execute
    from fc_blob_identity import git_blob_sha
    path = patch_path(request_id)
    api, check, root, token = _patch_transport()
    _public_repository(api, token, HUB)
    read, read_blob = bind_authenticated_readers(api=api, checked=check, root=root, token=token)
    head, blob = observe_remote_file(HUB, 'main', REGISTRY, read)
    if head != expected_head or not blob:
        raise ValueError('PATCH_EXEC_QUEUE_DRIFT')
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError('PATCH_EXEC_DUPLICATE_KEY')
        return dict(items)
    queue = json.loads(read_blob(HUB, blob), object_pairs_hook=unique)
    rows = [r for r in queue['requests'] if request_id in (r.get('id'), r.get('request_id'))]
    if (len(rows) != 1 or rows[0]['id'] != request_id or rows[0].get('request_id',request_id) != request_id
            or rows[0].get('state') != 'PENDING' or rows[0].get('dispatched_at') or rows[0].get('run_id') is not None):
        raise ValueError('PATCH_EXEC_QUEUE_IDENTITY')
    data = _payload(rows[0], HUB, head, read)
    status, oid = remote_file_transaction(HUB, 'main', path, head, None, data,
        'FC011 stage public alignment manifest', read,
        lambda query, variables: graphql_execute(token, query, variables))
    if (status != 'COMMITTED' or observe_remote_file(HUB, 'main', path, read) != (oid, git_blob_sha(data))
            or observe_remote_file(HUB, 'main', REGISTRY, read) != (oid, blob)):
        raise ValueError('PATCH_EXEC_MANIFEST_CAS_' + status)
    return dict(manifest_path=path, manifest_revision=oid)


def read_public_patch(api, token, node, row, scope, head, read):
    """G3 verifies the pinned scope before this read, including config_digest."""
    from fc_remote_cas import observe_remote_file
    from fc_blob_identity import git_blob_sha
    _public_repository(api, token, node)
    path = patch_path(row['id'])
    if scope['manifest_path'] != path or scope['repository'] != node or scope['request_id'] != row['id']:
        raise ValueError('PATCH_EXEC_MANIFEST_SCOPE')
    data = _payload(row, node, head, read)
    revision = scope['manifest_revision']
    if not re.fullmatch('[a-f0-9]{40}', revision or ''):
        raise ValueError('invalid_manifest_revision')
    # Both immutable contents and the live tree must agree with the independently
    # authorized configuration. No alternate repository or default branch fallback.
    document = acquire_manifest(api, token, path, revision, scope['manifest_revision'],
                                public_node=node, expected_bytes=data)
    if json.dumps(document, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii') != data:
        raise ValueError('PATCH_EXEC_AUTHORITY_MANIFEST')
    if observe_remote_file(node, 'main', path, read) != (head, git_blob_sha(data)):
        raise ValueError('PATCH_EXEC_MANIFEST_DRIFT')
    return document
