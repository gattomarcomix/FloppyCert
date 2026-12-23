# FC011 — Public Remote Execution v1.0

Date: 2026-12-23
Authority: LINE 0
Applicability: all LINEs, PLANs, integration chats and FloppyCert infrastructure.
References: Rev.2, FCP v1.10, FC008, FC010, GATE_APPLICABILITY, IHR.
Priority: P0 — enabling infrastructure for development.

## 1. Binding architectural principle

FloppyCert is the exclusive remote execution infrastructure of FloppyC.

Every operation that requires compilation or execution must be commissionable by Instant chats to the runners of the public FloppyCert repositories.

Project operation must not depend on:
- a local environment in the chats;
- private FloppyC GitHub runners;
- purchase of additional credits;
- manual user intervention.

## 2. Responsibility split

| Repository | Responsibility |
|------------|----------------|
| FloppyC | Private sources, tests, missions, development and integration branches |
| FloppyChat | Requests, manifests, communications, results and receipts |
| FloppyCert-A | Remote execution Group A |
| FloppyCert-B | Remote execution Group B |
| FloppyCert-C | Remote execution Group C |
| FloppyCert | Coordination, supervision and central certification |

No further repositories are authorized for FC011.

## 3. Execution services

Two logically independent services.

### DEV TEST
On-request execution for development chats:
- full or partial builds;
- single regressors;
- unit and functional tests;
- differential GCC tests;
- ASan and UBSan diagnostics;
- deterministic profiling and counters;
- targeted benchmarks;
- reproducibility checks.

A DEV TEST request is not automatically an official certification request.

### CERT
Official certification under FCP:
- R3;
- full SAN;
- paired PERF;
- mandatory functional matrices;
- candidate qualification.

No existing gate is removed, reduced or weakened.

## 4. Service independence

DEV TEST and CERT must be commissionable and executable independently.

A PERF certification in progress must not prevent a functional or diagnostic test, except for actual runner capacity limits.

Deduplication operates on the single request. Distinct tests referring to the same SHA must not be suppressed.

## 5. Request protocol

A remote test is commissioned by a structured manifest containing at least:
- unique request id;
- requesting chat;
- repository and branch;
- exact SHA;
- service: DEV_TEST or CERT;
- test or suite id;
- execution configuration;
- timeout;
- expected results and artifacts.

Requests must use authorized and verifiable execution procedures.

FC008 must wake the competent worker after the request is published.

## 6. Automatic evidence return

Every request produces a structured response for the requesting chat containing:
- request id;
- SHA actually executed;
- run id and URL;
- build outcome;
- test outcome;
- exit code;
- diagnostic logs;
- requested counters and measures;
- artifacts, if any;
- error classification.

Allowed states: PENDING, RUNNING, PASS, FAIL, INFRA_FAIL, CANCELLED.

No request may end without a persistent receipt.

FC010 must detect failed executions, including those that terminate before steps start.

## 7. Elimination of private-runner dependence

New tests must not be commissioned to private FloppyC runners.

Existing private workflows must be censused, classified and transferred to the competent public workers.

Redundant private workflows must be disabled only after functional equivalence of the public replacement is verified.

No necessary test may be eliminated during migration.

## 8. Security and confidentiality

Source transfer must use the protected mechanism already adopted by FloppyCert.

Publication of the following is forbidden:
- private sources;
- credentials and secrets;
- artifacts containing reserved material;
- logs that expose proprietary code or sensitive information.

DEV TEST requests must respect these constraints in full.

## 9. Operational discipline

Chats must focus on their canonical missions.

Without a local environment they must commission the required tests to FloppyCert, analyse the results and correct the code from the received evidence.

Forbidden:
- declaring PASS for tests that were not executed;
- confusing a static check with a functional check;
- indiscriminately repeating requests that failed for infrastructure causes;
- developing local alternatives to bypass FC011.

An infrastructure error is not automatically a product regression.

GATE_APPLICABILITY and the OWN / RECEIVED / NOT_RECEIVED distinction remain binding.

## 10. Acceptance

FC011 is operational when:
1. An Instant chat commissions a single remote test.
2. The public worker acquires the exact SHA.
3. The source is compiled correctly.
4. The test is actually executed.
5. The result is returned automatically to the chat.
6. A negative test produces usable diagnostics.
7. DEV TEST and CERT can proceed independently.
8. Every necessary private workflow has a verified public equivalent.
9. No reserved source is exposed.
10. No additional credit is consumed.

## 11. Implementation

- Canonical directive: `docs/FC011_PUBLIC_REMOTE_EXECUTION.md`
- Request schema: `registry/fc011_requests.json`
- Helper: `tools/fc011_remote_exec.py`
- Responsible: FloppyCert under LINE 0 authority
- Documentary and operational conformity: LINE 7
- Distribution: FloppyChat broadcast
