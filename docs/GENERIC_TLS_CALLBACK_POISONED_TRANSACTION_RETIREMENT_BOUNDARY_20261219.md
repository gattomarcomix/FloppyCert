# Generic callback transaction retirement boundary — static analysis
Date: 2026-12-19 (Europe/Rome)
Status: STATIC_REVIEWED_ONLY / RETIREMENT_OWNER_NOT_PROVEN / NO_CERTIFICATION.

A callback snapshot restore, a fatal nonlocal exit and native thread termination are distinct lifecycle events. None alone certifies retirement of an outer transaction that owns nested callbacks and a single-use completion receipt.
A fail-closed design may use durable per-thread transaction-generation tokens and bounded child callback scopes. Nested calls inherit transaction identity but use distinct child scope identities. Fatal propagation must not silently clear the outer transaction guard. If the owner that can prove terminal abandonment and generation retirement is absent, mark the transaction blocked and reject unsafe reuse rather than claiming recovery.
One independent negative verification family covers nested exit refusal, fatal nonlocal propagation with same-thread reuse attempt, and duplicate completion/stale generation rejection. These are proposed checks, NOT executed. Record owner/generation, callback outcome, scope retirement, completion count and native termination separately.
An authorized hosted source-integrity pilot and an unsuccessful real-source build do not establish runtime transaction safety. Synthetic sanitizer fixtures do not certify a private workload. Distinguish SOURCE_PUBLISHED, STATIC_REVIEWED, EXECUTED, GROUP_CERTIFIED and CENTRALLY_PROMOTED; none automatically implies the next.
No private repository names, paths, branch names, revision mapping, source, compiler diagnostics, logs, artifacts or credentials are included. No workflow changes, code, tests, CI runs, or certification are asserted.
