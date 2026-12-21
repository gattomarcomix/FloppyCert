# Experimental SAN and Performance gates

**Status:** Experimental. Manual `workflow_dispatch` only.  
**Not part of required FCP gates.** A PASS here does not authorize promotion.

## Current evidence (2026-12-21)

| Gate | SHA | Result | Notes |
|------|-----|--------|-------|
| PERF | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | Release build + embedded micro; external benches absent (non-fatal) |
| SAN  | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | ASan+UBSan build + real `fib` smoke |

SAN smoke has been expanded to three small cases (`fib`, array sum, simple pointer). Re-run required to confirm the expanded set.

## Observed failure modes

### SAN_ASAN_UBSAN
- On SHA `021fc6f3054b61f8c2571bc7f950732301335eed`: build fails on deprecated `ATOMIC_VAR_INIT` in `winapi/src/wprivate.c:10`.
- On post-fix SHA `f493259a…` the initializer is already corrected. Use a post-fix SHA.

### PERF_GATE
- `tools/perf_gate.py` expects sibling `../bench/cases/`. Those files are absent in the isolated CI checkout, so the script exits 2.
- Experimental workflow treats exit 2 as non-fatal recording and adds a tiny embedded micro.

## Path to optional FCP further gates

Per FCP §6, sanitizer and performance are **further gates**. They become named optional gates only after:

1. Repeated PASS on at least two distinct post-fix SHAs with the expanded smoke.
2. Named evidence (run URL + artifacts) recorded for each.
3. Explicit FCP amendment (version bump + changelog) that adds them as optional further gates, not required for promotion.
4. No change to R3 semantics or promotion criteria until LINE 0 decides otherwise.

Until that amendment, these workflows remain experimental and manual-only.

## Next steps
1. Confirm expanded 3-case SAN smoke on the current good SHA.
2. Run the same expanded SAN on one additional recent SHA.
3. If both PASS, prepare a short FCP proposal for optional SAN/PERF further gates.
