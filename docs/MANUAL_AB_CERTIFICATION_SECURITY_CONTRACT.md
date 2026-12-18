# Manual A/B certification — security and evidence contract

Status: ANALYSIS ONLY / GENERIC PUBLIC POLICY / NO PRIVATE INPUT ADMISSION
Date: 2026-12-19 (Europe/Rome)

This document contains only generic, non-confidential certification requirements. It does not authorize private source transfer, execution, or public artifact publication.

## Workflow boundary
- Explicit manual trigger only (`workflow_dispatch`); no push, pull_request, schedule, workflow_run, or automatic execution.
- Repository token least privilege: `contents: read`, no secrets, OIDC, or write permissions unless independently justified.
- Pin every external action to a full-length, provenance-verified immutable commit SHA. Unverified action SHAs block publication.
- Pin the test subject to an immutable commit and assert the checked-out SHA. Use isolated clean workspaces for baseline and instrumented builds.
- The workflow file must be present on the default branch for manual dispatch; publication and execution require separate authorization.

## Build and evidence
- Record immutable subject SHA, compiler identity/version, flags for both variants, runner label/identity, run ID and attempt, timestamps, and executable SHA-256 digests.
- Capture build failures correctly with `set -euo pipefail`; no false green status from pipelines or recorded nonzero test exit codes.
- Require explicit per-pair comparison: successful exit, no timeout, matching application stdout/stderr digests, absent baseline diagnostic, present and well-formed instrumented diagnostic.
- Verify expected record count and unique matrix coordinates, not only total count.
- Retain sanitized result JSON, hashes and reviewed logs; avoid binaries, source dumps, secrets, private paths and raw diagnostic memory traces.
- Set minimum necessary artifact retention, review access, and classify 0-step/no-runner failures as infrastructure failures, not test failures.

## Confidentiality and certification limits
- Public workflows may test only independently approved public fixtures. Never fetch, decrypt or check out private repositories or transfer private code, ciphertext, logs, artifacts or identifying commit mappings into this public repository.
- A public runner diagnostic PASS does not certify any private source workload.
- This note is a reusable generic security contract, not evidence that any A/B run or private certification occurred.

Status: SECURITY_CONTRACT_DOCUMENTED / NO_TEST_EXECUTED / NO_PRIVATE_CERTIFICATION.
