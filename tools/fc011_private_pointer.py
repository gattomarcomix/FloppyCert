"""Resolve a digest pinned by an authenticated Hub push. No publication authority."""
import base64
import hashlib
import json
import re

PREFIX = 'registry/fc011-line-requests/'
QUEUE = 'registry/fc011-private-queues/FloppyCert.json'
CHAT = 'gattomarcomix/FloppyChat'


def require(ok):
    if not ok:
        raise ValueError('FC011 private pointer mismatch')


def unique(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def resolve(pointer, parent, read):
    rid = pointer['request_id']
    require(set(pointer) == {'request_id', 'schema_version', 'private_ref'}
            and type(pointer['schema_version']) is int and pointer['schema_version'] == 1
            and re.fullmatch('[a-f0-9]{32}', rid)
            and re.fullmatch('[a-f0-9]{64}', pointer['private_ref']))
    meta = read('')
    require(meta['full_name'] == CHAT and meta['private'] is True and meta['fork'] is False)
    item = read('/contents/' + QUEUE + '?ref=main')
    require(item['path'] == QUEUE and item['type'] == 'file' and item['encoding'] == 'base64')
    data = base64.b64decode(''.join(item['content'].split()), validate=True)
    rows = json.loads(data, object_pairs_hook=unique)['requests']
    require(type(rows) is list)
    row, = [x for x in rows if isinstance(x, dict) and x.get('id') == rid]
    raw = json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    require(hashlib.sha256(raw).hexdigest() == pointer['private_ref']
            and row['worker_parent'] == parent and row['state'] == 'PENDING'
            and row.get('request_id', rid) == rid and 'run_id' not in row
            and 'dispatched_at' not in row and row['test'] == 'patch_exec_private_build'
            and row['patch_exec']['publication_authorized'] is False)
    return raw
