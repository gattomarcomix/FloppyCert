# Manual SAN run admission — generic preflight checklist

Status: ANALYSIS ONLY / NO PRIVATE INPUT ADMISSION / NO RUN AUTHORIZED
Date: 2026-12-19 (Europe/Rome)

Before a manually dispatched sanitizer matrix is run:

1. Confirm the workflow exists on the repository default branch, and the requested ref and subject commit are immutable and verified.
2. Obtain explicit owner authorization for the execution environment, data handling, cost and retention; a public demo approval is not private-source approval.
3. Check GitHub Actions enablement, allowed actions, effective GITHUB_TOKEN permissions and least privilege; pin external actions to reviewed immutable SHAs and disable persisted checkout credentials.
4. Confirm the requested hosted runner image, availability, quota, organization restrictions and any prior pre-runner failures; classify missing steps/runner as infrastructure, not test FAIL.
5. Verify the build profile, clean workspace, compiler identity, fixed test matrix, per-case timeout, aggregate nonzero failure exit and always-run sanitized evidence upload.
6. Approve an artifact allowlist and minimal retention; redact private source snippets, credentials, memory dumps, sensitive paths and environment values before any publication.
7. On execution, record exact run ID, attempt, runner, job steps, source SHA, executable hashes, case-level return codes, durations and artifact digests. A green job alone does not certify the matrix.

This generic document intentionally contains no private repository names, branches, SHAs, workflows, source code, logs, artifacts or identifying mappings. It does not authorize public runner use for private workloads, private material transfer or certification. Public CI policy remains governed by PUBLIC_CI_BOUNDARY.md and docs/MANUAL_AB_CERTIFICATION_SECURITY_CONTRACT.md.
