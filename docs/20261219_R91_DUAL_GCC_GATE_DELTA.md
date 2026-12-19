# R91 — corrected-candidate dual-compiler evidence gate
2026-12-19 13:45 Europe/Rome. Analysis-only; delta to CERTIFICATION_EVIDENCE.md (already updated 2026-12-19).
- Historical R3 GitHub build run 50481576745: BUILD_FAIL (GCC 15.2). This result remains unchanged.
- Two independently owned narrow corrections are statically integrated into a private group candidate; no corrected-candidate build has been executed or certified.
- Required next gate: independent clean GCC 14.2 and GCC 15.2 builds on the SAME immutable group candidate, explicit GNU17 mode and recorded flags. Group integrator owns verification, original source owner supports diagnosis, central coordinator owns promotion decision.
- Evidence to add only after execution: exact source/workflow SHAs in authorized private receipt, run/job/artifact links, runner and toolchain, command, exit status, first compiler error and warning diagnostics; public ledger must not disclose private source, credentials, decrypted artifacts or private logs.
- Until both build results are verified: BUILD_NOT_RUN for corrected candidate; DUAL_GCC_NOT_CERTIFIED; NO_PROMOTION. LIGHT/FULL/ABI/SQLite/SAN remain NOT_RUN independently.
- No new CI, no source changes, no merge/ZIP, no change to protected oracle files. WIN034 and FFI030 separate.
