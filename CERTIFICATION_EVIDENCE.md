

## R94 — LINE 0 R99 / PLAN 002.B R99 cross-branch entry delta (2026-12-19)

- LINE 0 R99 confirms the staged native candidate's two-file Windows delta is statically verified, but **five Linear source blobs differ** from LINE 4's owner baseline and **two POSIX blobs differ** from LINE 5's owner baseline. No semantic equivalence or test-evidence inheritance is established.
- Linear owner reconciliation required for: `ir_lin_exec.c`, `ir_lin_compile.c`, `ir_lin_light.c`, `platform.c`, `platform/guest_thread.c`. For each, owner must supply exact file-level diff against LINE 4 R74, classify equivalent / missing fix / intentional divergence / incompatible, and identify targeted regressors. Until then, LINE 4 qualification is non-transferable.
- POSIX owner reconciliation required for: `posix/posix_process_heap_cell.inc` and `verification/posix014r4/run_hybrid.py`. Owner must provide exact diff against LINE 5 baseline, behavioral classification, and independent fail-closed marker/retirement verification. The two other POSIX files reported identical do not prove full tree equivalence.
- Candidate commit remains unreferenced; Marco A/B/C push-trigger decision remains **PENDING**. This branch-publication gate is independent from source-equivalence gates.
- Candidate entry to dual GCC still requires an explicitly authorized published immutable SHA, exact source/workflow pinning, and independent clean GCC 14.2 and GCC 15.2 builds with effective `-std=gnu17` on that same SHA. Both remain **NOT_RUN**. No promotion.
- FCPI 8/8 remains independent. NO_FP remains NOT_CERTIFIED. WIN034 and FFI030 remain separate. Historical R3 BUILD_FAIL unchanged.
- This is static ledger-only evidence. No execution, CI, push, source changes, ZIP, or protected oracle edits.

**Current status: LINEAR_EQUIVALENCE_OPEN (5 files); POSIX_EQUIVALENCE_OPEN (2 files); MARCO_A_B_C_PENDING; DUAL_GCC_14_2_15_2_NOT_RUN; NO_PROMOTION.**


## R101 — federated static status index (2026-12-19)

- PLAN 002.B R101: `d34376940e80f44a95eea641260e826d832ca05b`; incorporates LINE 4/5 owner findings into static handoff. Cross-branch semantic qualifications remain open where explicitly stated.
- LINE 6 R77: `a70db472f5f31cc62170af7cfc624fa39536b964`; TLS whole-system pre-CODE audit and phase authorization drafts only. E3 owner not proven; N1–N3 NOT_RUN.
- PLAN 002.A R103: `f86e09d2395789729a4e08a61323ec21dd962a6d`; draft-only two-file Night1556 CODE authorization gate, not authorization or execution.
- PLAN 002.C R77: `790143686d2959190e3f43bf72e30c1aef9fee95`; static state/teardown reachability matrix, blocker open.
- PLAN 001.A R75: `0e2d87db237d37ce3b00ba191b36564f8dc94dfc`; expected provenance/P0 GNUC and candidate divergence review. PLAN 001.C R62: `93986f43fd09d2b35d6c72496df9947200e814ac`; exact ABI pin boundary and lifetime guards audit, CODE HOLD.
- LINE 1 R87: `70dcdeeb99c06c900d497f8a277848037c8a2c4a`; Night1556 two-file static audit. LINE 4 R79: `c421cdffff42e492b7cf8c98f0e3ffafcfca9fe3`; five-file Linear functional-equivalence audit, no runtime PASS. LINE 2 R67: `c4fb7aa1061739c7c1401beca33cd086f44e5472`; runner/VM preimage static review. LINE 3 R49: `ea1df3ed4216ccd01309aecb15b787aaf405486e`; TLS/ABI hot-path cost audit. LINE 7 R8: `f737f131fa0861a3b62e6ac4e20188674ab16f4b`; federated readiness delta.
- Additional current PLAN 001.B R87 `1352144032a257b5fcfd4366d9bc7822c33daa7e` retains B011 static checklist; **NO_FP remains HOLD / NOT CERTIFIED**.
- Marco A/B/C on trigger for unreferenced `cce81837` remains **PENDING**. No push, CODE, CI or merge. GCC 14.2/15.2 **NOT_RUN**; **NO_PROMOTION**. FCPI 8/8 independent; WIN034/FFI030 separate.


## R102 — latest static handoffs (2026-12-19)

- PLAN 002.B R102 `6c380e4bc4a053df75c610f435457db83d449302`: POSIX retirement and hybrid-runner semantic gaps identified; candidate remains unreferenced. No runtime failure inferred, but equivalence cannot be claimed.
- LINE 6 R78 `fd9a5882d1691843b0470d506dfd352f243fd5ae` and R79 `79710f00280eaeb8c3f784f02747a216151e2ea3`: TLS snapshot restore helpers are void; fatal restore can abort before post-restore notification. E2 must precede fallible restore; E1 only after verified complete snapshot pop/release. Proposed status contract is design-only; E3 owner and N1–N3 remain unproven/not run.
- PLAN 002.A R104 `201acafff63de1a3023a84f6fc494f6279d48b3a`: Night1556 two-file intake remains draft-only; five VM preimages, R29 push-trigger and external asset integrity prerequisites remain unresolved. No CODE authorization.
- Marco A/B/C for cce81837 remains **PENDING**. HOLD push/ref update/CODE/CI. Dual GCC 14.2/15.2 **NOT_RUN**; **NO_PROMOTION**. NO_FP HOLD/NOT_CERTIFIED; FCPI 8/8 independent; WIN034/FFI030 separate.
