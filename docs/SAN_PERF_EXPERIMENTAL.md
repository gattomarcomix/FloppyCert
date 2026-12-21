# Experimental SAN and Performance gates

**Status:** Experimental. Manual `workflow_dispatch` only.  
**Proposed for FCP:** optional further gates with provisional blocking rules (see below).

## Current evidence (2026-12-21)

| Gate | SHA | Result | Notes |
|------|-----|--------|-------|
| PERF | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | Release build + embedded micro; external benches absent (non-fatal) |
| SAN  | `f493259a614a75638b350dc02609b0edd54cf226` | PASS | ASan+UBSan + 3-case smoke |
| SAN  | `a39c300f6fc89c7d108a269947e3da67dafbdeab` | PASS | ASan+UBSan + 3-case smoke (group-b HEAD) |

Two distinct post-fix SHAs have PASS on the expanded SAN smoke.

## Provisional policy (pending FCP amendment)

SAN and PERF remain **optional** to run. However, when they are run:

- **SAN:** any detected leak or sanitizer error is a hard FAIL. Promotion of that SHA is blocked until a fixing SHA is certified clean.
- **PERF:** a regression greater than a provisional noise threshold of **5%** versus the recorded baseline is a hard FAIL. Promotion is blocked until a fixing SHA is re-certified under the threshold.
- Values within the noise band are recorded but non-blocking.
- Absence of a SAN/PERF run is not a blocker (gates stay optional).

Threshold and baseline are provisional until formalized in FCP and tool-supported.

## Path to FCP

1. Dual-SHA SAN evidence: done.
2. Draft FCP v1.7 amendment adding SAN/PERF as optional further gates with the blocking rules above.
3. LINE 0 acceptance before the amendment becomes normative.

Until the amendment is published, these workflows remain experimental and manual-only.
