# FloppyCert — Federated Certification Protocol (FCP) v1.9

**Status:** Normative operating contract; implementation coverage is explicitly recorded below.  
**Effective:** 2026-12-21.  
**Authority:** User-approved federated workflow. This document governs certification requests, result handling, corrective ownership and recertification. It does **not** authorize uncontrolled merges, promotion, or bypass of project gates.  
**Canonical location:** `gattomarcomix/FloppyCert/docs/FEDERATED_CERTIFICATION_PROTOCOL.md`. FloppyChat transports notifications and handoffs, but is **not** the authoritative definition of this protocol.

## 1. Actors and authority

- **Producers:** LINE 1–7 and PLAN 001/002 participants own changes on their respective branches.
- **Federated integrators:** LINE 0.A (core/executors), LINE 0.B (platform/native), LINE 0.C (ABI/FFI) assemble selective candidates and request certification of their **integrated** SHA.
- **LINE 0:** exclusive authority for central integration and promotion. A FloppyCert PASS does not perform or authorize promotion.
- **LINE 7:** accountable federated coordination owner for cross-branch correction propagation, documentation, dependency tracking and handoffs; no authority to modify another owner's source, merge or promote except as explicitly authorized for hierarchical baseline alignment.
- **FloppyCert:** independent runner and evidence producer. It does not own source fixes.
- **FloppyChat:** append-only notification channel; its messages do not automatically awaken chat sessions.

## 5A. Hierarchical alignment — LINE to PLAN 001.x (v1.9 / FC009)

**Rule (normative as of v1.9):** Alignment is hierarchical. Every LINE MUST be aligned to the certified baseline of its reference PLAN 001.x.

**Authorized mechanism (v1.9):** A controlled merge of a certified PLAN baseline SHA onto subordinate LINE branches is authorized and may be automated, subject to the following constraints:

1. The PLAN baseline must have a successful R3 (and any other required gates for the integration scope) before the merge is offered.
2. FC009 detects the new certified SHA and posts a short notice (issue #1 and/or FloppyChat) identifying the PLAN, the SHA, and the subordinate LINEs.
3. The merge is performed as a non-fast-forward merge commit on the LINE branch (or equivalent merge via the GitHub API). The merge commit message must reference the PLAN SHA and the FCP version.
4. If the merge produces conflicts, it is aborted. The LINE owner is notified and remains responsible for resolution. No force-push of a conflicted state is permitted.
5. After a successful merge, FC008 is triggered to certify the new LINE SHA.
6. The original LINE commits are preserved in the history. The merge is reversible by the LINE owner.
7. This authorization does **not** extend to promotion, to merges between arbitrary branches, or to silent force-pushes.

**Canonical dependencies** remain those of v1.8 (Group A ← LINE 1/2/4, Group B ← LINE 3/5/6, Group C as designated).

**Operational cycle (updated):**
1. PLAN 001.x integrates and certifies a new baseline SHA.
2. FC009 detects it and notifies.
3. Controlled merge is applied to subordinate LINE branches (or aborted on conflict).
4. FC008 certifies the resulting LINE SHA.
5. LINEs resume development on the new baseline.

No LINE may continue indefinitely developing on a baseline superseded by its reference PLAN.

## 6. Gate semantics

- **R3:** private-source checkout by exact SHA, package integrity roundtrip and real-source GCC build. R3 PASS is **not** FULL/LIGHT/ABI/SQLite/SAN certification.
- **PERF (v1.7):** required further gate. Regression >5% versus baseline is hard FAIL. No improvement required. First PERF on an integration scope establishes the baseline.
- **SAN (v1.7):** required for integration chats; optional for development chats. Leak or sanitizer error is hard FAIL when run or required.
- **PERF measurement (post-correction):** must use only the four canonical configurations (LINEAR OFF/ON × BYTECODE OFF/ON). TREE executor is disabled and must not be used. No silent fallbacks.
- No automatic promotion. Controlled hierarchical baseline merges are the sole authorized exception to the no-merge rule.

## 10. Changelog

- **v1.9 — 2026-12-21:** Authorize controlled, automatable merge of certified PLAN baseline SHAs onto subordinate LINE branches. Constraints: R3 (and required gates) must pass first; FC009 notifies; conflicts abort and return to owner; merge commit is logged and reversible; FC008 certifies the result. Does not authorize promotion or arbitrary merges. PERF measurement restricted to four canonical LINEAR/BYTECODE configurations; TREE disabled.

- **v1.8 — 2026-12-21:** Hierarchical alignment (FC009). LINEs MUST align to their reference PLAN 001.x baseline. Immediate operational requirement before automation. No automatic merges at that time.

- **v1.7 — 2026-12-21:** PERF required (anti-regression, 5% threshold). SAN required for integration chats, optional for development. Experimental workflows added.

(Previous changelog entries retained from v1.0–v1.6.)
