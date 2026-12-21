# FCP v1.7 proposal — Optional SAN and PERF further gates

**Status:** Draft. Not normative until accepted and published in `FEDERATED_CERTIFICATION_PROTOCOL.md`.

## Proposed change

Add to FCP §6 (Gate semantics):

- **SAN (ASan+UBSan)** and **PERF** are **optional further gates**. They are not required for promotion.
- When a SAN or PERF run is executed for a candidate SHA:
  - A sanitizer error or leak is a hard FAIL. That SHA cannot be promoted until a subsequent fixing SHA obtains a clean SAN result.
  - A performance regression exceeding the provisional noise threshold of **5%** versus the recorded baseline is a hard FAIL. That SHA cannot be promoted until a subsequent fixing SHA is re-certified under the threshold.
  - Results inside the noise band are recorded and non-blocking.
- Absence of a SAN or PERF run is not a promotion blocker.
- R3 semantics and all existing required-gate rules are unchanged.

## Evidence supporting the proposal

- Expanded 3-case SAN smoke PASS on two distinct post-fix SHAs:
  - `f493259a614a75638b350dc02609b0edd54cf226` — run 50779412762
  - `a39c300f6fc89c7d108a269947e3da67dafbdeab` — run 50809462400
- Experimental PERF gate PASS (recording mode) on `f493259a…`.

## Provisional parameters

- Noise threshold: 5% (to be refined with real bench data).
- Baseline: the last certified PERF result for the relevant scope, or a recorded baseline file when available.
- Leak detection: ASan `detect_leaks=1` with `halt_on_error=1`.

## Changelog entry (proposed)

**v1.7 — 2026-12-21:** Added SAN and PERF as optional further gates. When run, a leak/sanitizer error or a performance regression >5% blocks promotion of that SHA until fixed and re-certified. Absence of the run is non-blocking. R3 and required-gate rules unchanged.
