#!/usr/bin/env python3
"""Read-only G38 gate for GitHub Actions runners."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main():
    p = subprocess.run([sys.executable, str(HERE / 'fc_r5_github_cas.py'), '--self-test'],
                       text=True, capture_output=True)
    if p.returncode or 'G38_CAS_SELFTEST PASS' not in p.stdout:
        print(p.stdout, p.stderr, file=sys.stderr)
        raise SystemExit('G38_GATE_FAIL')
    print(p.stdout.strip())
    # The test runner must not have a GitHub token available to the test process.
    for key in ('GH_TOKEN', 'GITHUB_TOKEN', 'GH_ENTERPRISE_TOKEN'):
        if os.environ.get(key):
            raise SystemExit('G38_GATE_HOLD_TOKEN_EXPOSED')
    print('G38_ACTIONS_DIAGNOSTIC PASS')

if __name__ == '__main__':
    main()
