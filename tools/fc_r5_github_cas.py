#!/usr/bin/env python3
"""G38: fail-closed GitHub-backed CAS primitive. No network in --self-test.

This is a building block, NOT an adapter for R5 Store.cas or a dispatch engine.
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

OID = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')
REF = 'refs/heads/floppycert-r5-state'

class Hold(RuntimeError):
    pass

def git(*args, cwd=None, input_bytes=None):
    env = os.environ.copy()
    env['GIT_TERMINAL_PROMPT'] = '0'
    p = subprocess.run(['git', *args], cwd=cwd, input=input_bytes,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    if p.returncode:
        raise Hold('HOLD_GIT_OPERATION_FAILED: ' + p.stderr.decode(errors='replace')[:300])
    return p.stdout.decode().strip()

def check_oid(s):
    if not isinstance(s, str) or not OID.fullmatch(s):
        raise Hold('HOLD_INVALID_OID')
    return s

def update_remote_cas(remote, expected, proposed, ref=REF, cwd=None):
    """Git push lease enforces expected remote ref. Ref must already exist.

    Push rejection is a HOLD, never retried without fresh authorization.
    Caller must independently verify provenance, authorization and commit contents.
    """
    if ref != REF:
        raise Hold('HOLD_UNAUTHORIZED_REF')
    check_oid(expected)
    check_oid(proposed)
    if expected == proposed:
        raise Hold('HOLD_NO_TRANSITION')
    if not remote or remote.startswith('-'):
        raise Hold('HOLD_INVALID_REMOTE')
    observed_before = git('ls-remote', '--exit-code', remote, ref, cwd=cwd).split()
    if len(observed_before) != 2 or observed_before[0] != expected or observed_before[1] != ref:
        raise Hold('HOLD_STALE_PREIMAGE')
    p = subprocess.run(['git', 'merge-base', '--is-ancestor', expected, proposed],
                       cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise Hold('HOLD_NON_FAST_FORWARD')
    # Push with a strict expected value, not an unrestricted force push.
    git('push', '--porcelain', f'--force-with-lease={ref}:{expected}',
        remote, f'{proposed}:{ref}', cwd=cwd)
    observed = git('ls-remote', '--exit-code', remote, ref, cwd=cwd).split()
    if len(observed) != 2 or observed[0] != proposed or observed[1] != ref:
        raise Hold('HOLD_POSTCONDITION_UNVERIFIED')
    return {'status': 'OK', 'ref': ref, 'old': expected, 'new': proposed}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--self-test', action='store_true')
    ap.add_argument('--remote')
    ap.add_argument('--expected')
    ap.add_argument('--proposed')
    args = ap.parse_args()
    if args.self_test:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)/'remote.git'
            git('init', '--bare', str(repo))
            work = Path(td)/'work'
            git('init', str(work))
            git('-C', str(work), 'config', 'user.name', 'G38 Test')
            git('-C', str(work), 'config', 'user.email', 'g38@example.invalid')
            (work/'state.json').write_text('{"version":1}\n')
            git('-C', str(work), 'add', 'state.json')
            git('-C', str(work), 'commit', '-m', 'initial')
            old = git('-C', str(work), 'rev-parse', 'HEAD')
            git('-C', str(work), 'push', str(repo), f'{old}:{REF}')
            (work/'state.json').write_text('{"version":2}\n')
            git('-C', str(work), 'commit', '-am', 'transition')
            new = git('-C', str(work), 'rev-parse', 'HEAD')
            result = update_remote_cas(str(repo), old, new, cwd=str(work))
            assert result['status'] == 'OK'
            try:
                update_remote_cas(str(repo), old, new, cwd=str(work))
            except Hold:
                pass
            else:
                raise AssertionError('stale CAS unexpectedly succeeded')
            assert git('ls-remote', str(repo), REF).split()[0] == new
            print('G38_CAS_SELFTEST PASS (transition + stale rejection)')
        return
    if not (args.remote and args.expected and args.proposed):
        ap.error('required: --remote --expected --proposed (or --self-test)')
    try:
        print(json.dumps(update_remote_cas(args.remote, args.expected, args.proposed)))
    except Hold as exc:
        print(json.dumps({'status':'HOLD','reason':str(exc)}))
        raise SystemExit(2)

if __name__ == '__main__':
    main()
