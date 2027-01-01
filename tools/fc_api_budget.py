"""Passive REST telemetry; no network operations or credential disclosure."""
import json
import os
import time
import urllib.error
from collections import Counter
from contextlib import contextmanager
from urllib.parse import urlsplit

ALIASES = ('GITHUB_TOKEN', 'FLOPPYC_REPO_TOKEN', 'FLOPPYCERT_DISPATCH_TOKEN',
           'FLOPPYCHAT_TOKEN', 'FC011_PIN_READ_TOKEN')


def aliases(token):
    return [k for k in ALIASES if token and os.getenv(k) == token] or ['unknown']


def emit(event):
    path = os.getenv('FC_API_BUDGET_FILE')
    if not path:
        return
    try:
        raw = (json.dumps(event, sort_keys=True) + '\n').encode()
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            if os.write(fd, raw) != len(raw):
                raise OSError('short telemetry write')
        finally:
            os.close(fd)
    except Exception:
        print('FC_API_BUDGET_WRITE_FAILED', file=__import__('sys').stderr)


@contextmanager
def observe(component, request, token):
    """Wrap one existing transport attempt; caller supplies its response."""
    parts = urlsplit(request.full_url).path.split('/')
    event = dict(component=component, credentials=aliases(token),
                 node=os.getenv('GITHUB_REPOSITORY'), run=os.getenv('GITHUB_RUN_ID'),
                 trigger=os.getenv('GITHUB_EVENT_NAME'), method=request.get_method(),
                 repository='/'.join(parts[2:4]) if parts[1:2] == ['repos'] else None)
    start = time.monotonic()
    def response(resp):
        event['status'] = resp.code
        event['quota'] = {k.lower(): resp.headers.get('X-RateLimit-' + k)
                          for k in ('Resource', 'Limit', 'Remaining', 'Used', 'Reset')}
    try:
        yield response
    except BaseException as exc:
        event['error'] = type(exc).__name__
        if isinstance(exc, urllib.error.HTTPError):
            response(exc)
        raise
    finally:
        event['duration_ms'] = round((time.monotonic() - start) * 1000)
        emit(event)


def summarize(path):
    groups = {}
    malformed = 0
    with open(path, encoding='utf-8') as stream:
        for line in stream:
            try:
                e = json.loads(line)
                key = (e['component'], tuple(e['credentials']))
                c = groups.setdefault(key, Counter())
                c['attempted'] += 1
                c['completed'] += int('status' in e)
                c['errors'] += int('error' in e or e.get('status', 0) >= 400)
            except (ValueError, KeyError, TypeError):
                malformed += 1
    return dict(malformed=malformed, groups=[dict(component=k[0], credentials=list(k[1]), **v)
                                            for k, v in sorted(groups.items())])
