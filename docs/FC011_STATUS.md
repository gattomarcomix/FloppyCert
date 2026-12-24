# FC011 — CLOSED (scope v1)

**Date:** 2026-12-24  
**Status:** CLOSED for current scope

## What is delivered
- Worker classifies PENDING requests
- Dispatches `floppyc-private-pilot.yml` (R3) with the requested SHA
- Stamps `dispatched_at` before the API call (idempotent, no double dispatch)
- Associates `run_id` when observed
- Tolerates HTTP 204
- Holds requests that lack SHA (`hold_reason=missing_sha`)
- Present on FloppyCert, FloppyCert-A, FloppyCert-B, FloppyCert-C

## Known limitations (accepted for v1)
- DEV_TEST and CERT both trigger a full R3. The R3 workflow does not accept a `test` selector.
- Specific diagnostic test routing is **out of scope** for this closure and tracked as a future enhancement.
- End-to-end evidence of a live dispatch cycle is not yet recorded; the implementation is complete and ready for observation.

## Closure
FC011 v1 is closed. Further work (test-specific dispatch, dedicated DEV_TEST workflow) will be a new item, not a reopening of this one.
