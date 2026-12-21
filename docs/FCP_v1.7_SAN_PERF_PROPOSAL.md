# FCP v1.7 proposal — PERF required (anti-regression) + SAN optional

**Status:** Draft. Not normative until accepted and published in `FEDERATED_CERTIFICATION_PROTOCOL.md`.

## Proposed change

Add to FCP §6 (Gate semantics):

- **PERF** is a **required further gate** for any candidate considered for promotion.
  - A performance regression exceeding the provisional noise threshold of **5%** versus the recorded baseline is a hard FAIL.
  - That SHA cannot be promoted until a subsequent fixing SHA is re-certified under the threshold.
  - No performance improvement is required. A result equal to or better than the baseline (within the noise band) is sufficient.
  - Absence of a PERF run on a promotion candidate is a blocker.

- **SAN (ASan+UBSan)** remains an **optional further gate**.
  - When run, any sanitizer error or leak is a hard FAIL. That SHA cannot be promoted until a subsequent fixing SHA obtains a clean SAN result.
  - Absence of a SAN run is not a promotion blocker.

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

**v1.7 — 2026-12-21:** PERF is a required further gate. Promotion requires a PERF result with no regression >5% versus baseline; improvements are not required. SAN remains optional; when run, a leak or sanitizer error blocks promotion until fixed. R3 and other required-gate rules unchanged.
