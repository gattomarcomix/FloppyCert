# Native shadow-buffer confinement — generic static certification rule
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / NO_RUNTIME_CERTIFICATION

Passing an isolated temporary buffer to a native provider can confine partial writes, but it does not prove complete transaction safety. Eligibility requires an exact bounded write contract, live allocation and invocation identity, correct alignment/layout, no retained pointers, no external aliases, no uncontrolled callbacks or other side effects, and recovery on every relevant exit. The original object and its initialization metadata must remain untouched until validation.

A successful provider return is not proof of actual byte coverage. Commit must separately guarantee an atomic or rollback-protected transfer of only verified bytes and corresponding initialization metadata. If commit can fail partially, recovery of both bytes and metadata is mandatory. Any unknown effect or nonlocal exit without proven cleanup requires refusal.

This note is a public-safe, non-certifying design rule. It contains no private repository names, paths, branch identifiers, SHAs, source code, fixtures, logs or private mappings. No CI executed, no private-source PASS or promotion is claimed.
