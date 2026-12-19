# R92 — certification ledger delta: staged post-R69 candidate and D024 diagnostic

2026-12-19. Protocollo Federato Rev. 2. Analysis-only; no execution or CI.

| Gate / decision | Current state | Entry or acceptance requirement |
|---|---|---|
| Post-R69 corrected native candidate | STAGED_UNREFERENCED | Independent static tree/blob review completed; branch ref update not authorized because push-triggered CI/dispatch may start. A detached Git commit does not establish a runnable branch candidate. |
| Marco decision A/B/C | PENDING | A: explicitly authorize branch fast-forward and possible CI/dispatch. B: maintain NO_CI and separately authorize trigger-safe workflow planning and subsequent ref update. C: HOLD, no workflow or ref change. |
| GCC 14.2 GNU17 build | NOT_RUN | Same immutable authorized candidate, clean build, actual `-std=gnu17`, compiler/runner versions, source/workflow SHA, exit and diagnostic artifact. |
| GCC 15.2 GNU17 build | NOT_RUN | Same immutable authorized candidate, SHA-pinned authorized workflow and runner, compiler version, run/job/artifact, actual flags, exit and first error. |
| Dual GCC gate | NOT_CERTIFIED | Independently verified 2/2 builds on identical source. Historical R3 FAIL remains historical FAIL. |
| Separate private diagnostic C11/GNU17 comparison | PROPOSAL_ONLY / NOT_AUTHORIZED | Retain original C11 regression; proposed GNU17 companion uses same source and expected diagnostic, changes only compiler language-mode flag, with distinct private receipt/provenance. No runtime correctness inference. |
| Functional / ABI / SQLite / SAN | NOT_RUN | Separate evidence; no implied PASS. |

Proposed build command on each compiler after authorization: `make clean && make -j2 all WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2`, verifying effective GNU17 compilation. Record source and workflow identities in the authorized private channel, not in this public generic ledger.

The push-trigger decision is a **separate authorization gate**. No branch ref update, no workflow edit, no CI, no source modification, no promotion. The diagnostic observer remains unexecuted pending explicit authorization. Native cold-path and ABI/FFI gates remain separate; no NO_FP/token/tree certification. No protected oracle changes.
