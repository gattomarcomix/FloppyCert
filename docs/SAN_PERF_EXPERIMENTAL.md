# Experimental SAN and Performance gates

**Status:** Experimental. Manual `workflow_dispatch` only.

## Observed failure modes (2026-12-21)

### SAN_ASAN_UBSAN
- On SHA `021fc6f3054b61f8c2571bc7f950732301335eed` (old integration): build fails in `winapi/src/wprivate.c:10` on deprecated `ATOMIC_VAR_INIT`.
- On SHA `f493259a614a75638b350dc02609b0edd54cf226` (group-b): the same line is already fixed to a plain initializer. Use a post-fix SHA for SAN trials.

### PERF_GATE
- Release build succeeds.
- `tools/perf_gate.py` looks for benches under `../bench/cases/` (sibling of the FloppyC checkout). Those files are absent in the isolated CI workspace, so the script exits 2.
- Experimental workflow now treats exit 2 as non-fatal recording and adds a tiny embedded micro that always runs.

## Next expansion steps
1. Re-run SAN on a post-fix SHA and confirm ASan/UBSan build + placeholder smoke.
2. Once a real smoke set is chosen, replace the SAN placeholder.
3. For PERF, either vendor a minimal bench set inside FloppyC or keep the embedded micro until external benches are available in CI.
4. Only after repeated PASS, consider promoting the gates into FCP as optional further gates.
