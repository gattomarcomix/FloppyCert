# Manual sanitizer matrix — result propagation contract

Status: GENERIC PUBLIC POLICY / ANALYSIS ONLY / NO PRIVATE INPUT ADMISSION
Date: 2026-12-19 (Europe/Rome)

A manually triggered sanitizer comparison must not report a successful job merely because the shell loop completes after recording a failed case.

## Required behavior

- Use only an explicitly approved manual trigger; do not introduce push, pull-request, scheduled or chained triggers.
- Initialize an aggregate failure status before the matrix loop. Record every case exit status, timeout and elapsed duration. Preserve the prescribed per-case timeout.
- Continue running independent cases after an individual nonzero result when safe, but return a nonzero step exit after the loop if any required case failed, timed out, or had invalid evidence.
- Retain sanitized evidence on success and failure with an always-run artifact step; an artifact upload does not override the test failure.
- Pin subject commits and external actions to reviewed immutable SHAs; use least-privilege token permissions, no unnecessary credentials, and safe build pipelines with pipefail.
- Inspect raw exit codes, test outputs, build status and artifact digests independently. A green workflow conclusion is insufficient without matching case-level receipts.
- Classify missing runner assignment, absent job steps and unavailable logs as infrastructure/inconclusive, not application PASS or FAIL.

## Confidentiality boundary

This note contains no private repository source, identifiers, commit mappings, logs, artifacts or test data. It does not authorize checkout, transfer, decryption, execution or certification of private inputs in this public repository. All private-source admission remains separately gated under PUBLIC_CI_BOUNDARY.md and docs/MANUAL_AB_CERTIFICATION_SECURITY_CONTRACT.md.

No CI run or private certification was performed by publication of this policy.
