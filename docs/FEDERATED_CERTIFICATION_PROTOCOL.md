# FloppyCert — Federated Certification Protocol (FCP) v1.11

**Status:** Normative operating contract; implementation coverage is explicitly recorded below.  
**Effective:** 2026-12-23.  
**Authority:** User-approved federated workflow. This document governs certification requests, result handling, corrective ownership and recertification. It does **not** authorize uncontrolled merges, promotion, or bypass of project gates. Controlled hierarchical baseline merges are the sole authorized exception.  
**Canonical location:** `gattomarcomix/FloppyCert/docs/FEDERATED_CERTIFICATION_PROTOCOL.md`. FloppyChat transports notifications and handoffs, but is **not** the authoritative definition of this protocol.

This file is FCP v1.11. It incorporates all prior sections of v1.10 and adds:

## 11. BG001 — Branch Guard (v1.11)

Normative. Every chat must know its authorized repository and branch. Before any write, preflight must verify repository, authorized branch and HEAD. Every GitHub create, update or delete must name the destination branch explicitly. Omitting the branch parameter is forbidden. If the tool cannot specify or verify the destination branch, the operation is forbidden. No fallback. No force push.

A write on an unauthorized branch is `BRANCH_GUARD_FAIL`. It blocks the responsible chat and any recipients actually involved. It does not impose a general HOLD on unrelated lines.

Canonical: `docs/BRANCH_GUARD.md`
Registry: `registry/authorized_branches.json`
Helper: `tools/fc_branch_guard.py`

Every CODE turn must report a `branch_guard` section. `NOT_APPLICABLE` is allowed only in turns with no Git write.

## 12. FC011 — Public Remote Execution (v1.11)

Normative. FloppyCert is the exclusive remote execution infrastructure of FloppyC. Every compilation or execution must be commissionable to the public FloppyCert runners. Project operation must not depend on a local chat environment, private FloppyC runners, additional credits, or manual user intervention.

Two independent services:
- `DEV_TEST`: on-request builds, regressors, unit and functional tests, differential GCC, ASan/UBSan, profiling, targeted benchmarks. Not a certification.
- `CERT`: official R3, full SAN, paired PERF, mandatory matrices, qualification.

No existing gate is removed, reduced or weakened. DEV_TEST and CERT proceed independently. Deduplication is per request, not per SHA.

Every request ends with a persistent receipt in one of `PENDING`, `RUNNING`, `PASS`, `FAIL`, `INFRA_FAIL`, `CANCELLED`. FC010 covers failures including those before steps start. No private source, credential or reserved artifact may be published.

Canonical: `docs/FC011_PUBLIC_REMOTE_EXECUTION.md`
Registry: `registry/fc011_requests.json`
Helper: `tools/fc011_remote_exec.py`
Census: `registry/fc011_private_workflow_census.json`

No new test may be commissioned to private FloppyC runners.

## Changelog addition

- **v1.11 — 2026-12-23:** BG001 Branch Guard and FC011 Public Remote Execution. Explicit branch required on every write; fail-closed; no force push. FloppyCert is the exclusive remote execution infrastructure. DEV_TEST and CERT are independent. No existing gate is weakened. No new test may be commissioned to private FloppyC runners.

Prior sections of FCP v1.10 remain in force and are not superseded except where this version explicitly amends them.
