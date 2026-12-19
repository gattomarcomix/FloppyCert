# Federated diagnostic scope — negative LIFO regression readiness
Date: 2026-12-19 (Europe/Rome)
Status: TEST_SOURCE_PREPARED / NOT_RUN / NO_PRIVATE_CERTIFICATION

A participating private unit has prepared a standalone negative regression for a diagnostic scope registry. The test is designed to open two nested scopes, reject closing the outer scope first while preserving both ACTIVE records and the current inner identity, then close in last-in-first-out order and verify idempotence and cleanup.

This is an evidence ledger entry, NOT a test result. Compilation, linking, execution, sanitizer results and semantic equivalence are unverified. No workflow was dispatched. The private candidate must be verified by authorized private CI and reported with immutable source SHA, runner/toolchain and actual results in a restricted evidence channel.

No private repository identifiers, branch names, commit mappings, source paths, code, patches, fixtures, logs, artifacts or credentials are published here. Public synthetic smoke results cannot certify the private candidate.
