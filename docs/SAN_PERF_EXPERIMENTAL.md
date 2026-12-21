# Experimental SAN and Performance gates

**Status:** Experimental. Manual `workflow_dispatch` only.  
**Proposed for FCP:** PERF required (anti-regression only); SAN optional with leak blocking.

## Current evidence (2026-12-21)

| Gate | SHA | Result | Notes |
|------|-----|--------|-------|
| PERF | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | Release build + embedded micro; external benches absent (non-fatal) |
| SAN  | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | ASan+UBSan + 3-case smoke |
| SAN  | `a39c300f6fc89c7d108a269947e3da67dafbdeab` | PASS | ASan+UBSan + 3-case smoke (group-b HEAD) |

## Provisional policy (pending FCP amendment)

- **PERF (required for promotion candidates):**
  - Must be run.
  - Regression > provisional **5%** noise threshold versus recorded baseline = hard FAIL.
  - No improvement required; equal or better (within noise) is sufficient.
  - Absence of the run blocks promotion.

- **SAN (optional):**
  - When run, any leak or sanitizer error = hard FAIL (promotion blocked until fixed).
  - Absence of the run is non-blocking.

Threshold and baseline are provisional until formalized in FCP and tool-supported.

## Path to FCP

1. Dual-SHA SAN evidence: done.
2. Draft FCP v1.7 amendment: PERF required (anti-regression), SAN optional.
3. LINE 0 acceptance before the amendment becomes normative.

Until the amendment is published, these workflows remain experimental and manual-only.
