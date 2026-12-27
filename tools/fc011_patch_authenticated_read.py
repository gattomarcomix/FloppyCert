"""Bind read-only FC011 CAS readers to the existing authenticated GitHub API.

No caller-provided transport, authority or dispatch capability is accepted.
"""
import base64
from fc_blob_identity import git_blob_sha
import re
SHA = re.compile(r"[0-9a-f]{40}")

HUB = 'gattomarcomix/FloppyCert'


def bind_authenticated_readers(*, api, checked, root, token):
    if root != '/repos/' + HUB or type(token) is not str or not token:
        raise ValueError('PATCH_EXEC_READER_IDENTITY')
    if not callable(api) or not callable(checked):
        raise ValueError('PATCH_EXEC_READER_TRANSPORT')

    def read(node, suffix):
        if node != HUB or type(suffix) is not str or not suffix.startswith('/'):
            raise ValueError('PATCH_EXEC_READER_SCOPE')
        if suffix.startswith('//') or '://' in suffix or '..' in suffix:
            raise ValueError('PATCH_EXEC_READER_PATH')
        return checked(api('GET', root + suffix, token))

    def read_blob(node, blob):
        if node != HUB or type(blob) is not str or not SHA.fullmatch(blob):
            raise ValueError('PATCH_EXEC_BLOB_SCOPE')
        item = read(node, '/git/blobs/' + blob)
        if (type(item) is not dict or item.get('sha') != blob
                or item.get('encoding') != 'base64'
                or type(item.get('content')) is not str):
            raise ValueError('PATCH_EXEC_BLOB_METADATA')
        raw = base64.b64decode(''.join(item['content'].split()), validate=True)
        if git_blob_sha(raw) != blob:
            raise ValueError('PATCH_EXEC_BLOB_DIGEST')
        return raw

    return read, read_blob


def evidence_readers(read, revision):
    """Use complete Actions pages, never a partial set of matches."""
    def page(node, workflow, cursor):
        if node != HUB or workflow != 'fc011-devtest.yml':
            raise ValueError('PATCH_EXEC_RUN_SCOPE')
        number = 1 if cursor is None else int(cursor)
        if not 1 <= number <= 100:
            raise ValueError('PATCH_EXEC_PAGE_LIMIT')
        data = read(node, '/actions/workflows/'+workflow+'/runs?per_page=100&page='+str(number))
        rows, total = data['workflow_runs'], data['total_count']
        offset = (number-1)*100
        if (type(total) is not int or total < offset or type(rows) is not list
                or len(rows) != min(100, total-offset)):
            raise ValueError('PATCH_EXEC_PARTIAL_RUNS')
        return rows, str(number+1) if total > offset+100 else None

    def jobs(node, workflow, run, attempt):
        if node != HUB or workflow != 'fc011-devtest.yml' or attempt != 1:
            raise ValueError('PATCH_EXEC_JOB_SCOPE')
        data = read(node, '/actions/runs/%d/attempts/1/jobs?per_page=100' % run)
        rows = data['jobs']
        if (type(data['total_count']) is not int or data['total_count'] != 1
                or type(rows) is not list or len(rows) != 1 or rows[0]['head_sha'] != revision):
            raise ValueError('PATCH_EXEC_JOB_REVISION')
        return rows
    return page, jobs
