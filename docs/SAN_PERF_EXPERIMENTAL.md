# Experimental SAN and Performance gates (test branch)

**Status:** Experimental. Not normative. Lives on `test/san-perf-gates`.
**Goal:** Validate reduced-scope sanitizer and performance certification on exact FloppyC SHAs using free GitHub runners. Expand only after successful runs.

## Gates under test

### SAN_ASAN_UBSAN (reduced)
- Checkout exact private SHA (same pattern as R3 pilot).
- Build with GCC + `-fsanitize=address,undefined -fno-omit-frame-pointer -O1 -g`.
- Run a small fixed smoke set (not full suite).
- PASS = build succeeds and smokes exit 0 with no sanitizer reports.
- Evidence: build log + smoke log + SHA + GCC version.

### PERF_GATE (recording only)
- Checkout exact private SHA.
- Normal release build (`GCC_OPT=-O2`).
- Execute `tools/perf_gate.py` (existing Makefile target).
- Record median times. Do **not** fail on regression yet (baseline to be fixed later).
- Evidence: perf output + SHA.

## Next steps if smokes pass
1. Expand SAN smoke set.
2. Add fail-on-regression for PERF once a stable baseline exists.
3. Promote definitions into FCP as optional/required further gates.
4. Optionally extend federated poller for manual or selective dispatch.

## Constraints
- Free runner timeouts (start with short jobs).
- No private source leakage in public logs/artifacts beyond what R3 already does.
- Manual workflow_dispatch only for now.
