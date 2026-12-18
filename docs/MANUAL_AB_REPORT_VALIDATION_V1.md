# Manual A/B report validation v1 — public generic policy

Status: ANALYSIS ONLY; no test executed; no private workload admitted.
Date: 2026-12-19.

## Verified action pin references
The official GitHub Git refs/tags/v4 were queried and action.yml fetched at each resolved commit:
- actions/checkout: 11d5960a326750d5838078e36cf38b85af677262
- actions/upload-artifact: ea165f8d65b6e75b540449e92b4886f43607fa02

These are snapshot resolutions of mutable v4 tags, not guarantees of future provenance or absence of vulnerabilities. Revalidate exact commits and repository policy before use.

## Generic report acceptance
- Require a fixed declared case/variant/repetition matrix with no missing or duplicate coordinates; for a 2-case x 2-mode x 3-repeat x 2-variant example expect 24 records, 12 ordered pairs.
- Every record must show no timeout, exit code zero, a valid 64-hex SHA-256 for stdout and normalized application stderr, and a finite nonnegative duration bounded by the test timeout.
- Each pair must have equal stdout and application-stderr hashes. Baseline diagnostic lines must be absent. Instrumented variant must emit exactly one diagnostic line.
- Parse the diagnostic using a fully anchored regular expression with explicit numeric fields. Require unsigned integer counters, positive clocks-per-second, reject_count <= call_count, and no unknown fields. Do not infer nonzero call counts unless independently required by the test contract.
- The verifier must exit nonzero on any failed assertion; a green workflow alone is insufficient without matching evidence and logs.
- Build with isolated clean workspaces; record source commit, action pins, compiler/version, full flags, executable hashes, runner identity, run ID and attempt. Use shell pipefail.
- Retain only sanitized JSON, digests and reviewed logs, with minimal retention and approved readers; no private code, repository identifiers, commit mappings, ciphertext, keys, binaries, or source dumps in this public repository.
- Classify pre-runner failures separately from actual build/test failures. No performance or sanitizer certification from A/B identity alone.

This is generic public documentation, not a workflow, permission grant, or private source certification.
