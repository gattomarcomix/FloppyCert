

## R94 — LINE 0 R99 / PLAN 002.B R99 cross-branch entry delta (2026-12-19)

- LINE 0 R99 confirms the staged native candidate's two-file Windows delta is statically verified, but **five Linear source blobs differ** from LINE 4's owner baseline and **two POSIX blobs differ** from LINE 5's owner baseline. No semantic equivalence or test-evidence inheritance is established.
- Linear owner reconciliation required for: `ir_lin_exec.c`, `ir_lin_compile.c`, `ir_lin_light.c`, `platform.c`, `platform/guest_thread.c`. For each, owner must supply exact file-level diff against LINE 4 R74, classify equivalent / missing fix / intentional divergence / incompatible, and identify targeted regressors. Until then, LINE 4 qualification is non-transferable.
- POSIX owner reconciliation required for: `posix/posix_process_heap_cell.inc` and `verification/posix014r4/run_hybrid.py`. Owner must provide exact diff against LINE 5 baseline, behavioral classification, and independent fail-closed marker/retirement verification. The two other POSIX files reported identical do not prove full tree equivalence.
- Candidate commit remains unreferenced; Marco A/B/C push-trigger decision remains **PENDING**. This branch-publication gate is independent from source-equivalence gates.
- Candidate entry to dual GCC still requires an explicitly authorized published immutable SHA, exact source/workflow pinning, and independent clean GCC 14.2 and GCC 15.2 builds with effective `-std=gnu17` on that same SHA. Both remain **NOT_RUN**. No promotion.
- FCPI 8/8 remains independent. NO_FP remains NOT_CERTIFIED. WIN034 and FFI030 remain separate. Historical R3 BUILD_FAIL unchanged.
- This is static ledger-only evidence. No execution, CI, push, source changes, ZIP, or protected oracle edits.

**Current status: LINEAR_EQUIVALENCE_OPEN (5 files); POSIX_EQUIVALENCE_OPEN (2 files); MARCO_A_B_C_PENDING; DUAL_GCC_14_2_15_2_NOT_RUN; NO_PROMOTION.**
