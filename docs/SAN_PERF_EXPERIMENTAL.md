# Experimental SAN and Performance gates

**Status:** Experimental. Manual `workflow_dispatch` only.  
**Proposed for FCP:** PERF required (anti-regression); SAN required for integration chats, optional for development.

## Current evidence (2026-12-21)

| Gate | SHA | Result | Notes |
|------|-----|--------|-------|
| PERF | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | Release build + embedded micro; external benches absent (non-fatal) |
| SAN  | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | ASan+UBSan + 3-case smoke |
| SAN  | `a39c300f6fc89c7d108a269947e3da67dafbdeab` | PASS | ASan+UBSan + 3-case smoke (group-b HEAD) |

## Provisional policy (pending FCP amendment)

- **PERF (required for any promotion candidate):**
  - Must be run.
  - Regression > provisional **5%** noise threshold versus recorded baseline = hard FAIL.
  - No improvement required; equal or better (within noise) is sufficient.
  - Absence of the run blocks promotion.

- **SAN:**
  - **Required for integration chats** (LINE 0.A/0.B/0.C and federated integrators).
    Absence or a leak/sanitizer error blocks promotion of that SHA.
  - **Optional for development chats** (LINE 1–7 / PLAN producers).
    When run, a leak or sanitizer error is still a hard FAIL; absence is non-blocking.

Threshold and baseline are provisional until formalized in FCP and tool-supported.

## Path to FCP

1. Dual-SHA SAN evidence: done.
2. Draft FCP v1.7 amendment: PERF required (anti-regression); SAN required for integration, optional for development.
3. LINE 0 acceptance before the amendment becomes normative.

Until the amendment is published, these workflows remain experimental and manual-only.
