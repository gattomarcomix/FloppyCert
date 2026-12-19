# R90 — Dual-GCC candidate verification matrix (analysis only)

2026-12-19. Protocollo Federato Rev. 2. Delta to the public certification ledger; no build or runtime execution.

| Gate | State | Planned independent evidence |
|---|---|---|
| Historical R3 GCC 15.2 build | FAIL | Preserve original run and first diagnostic; never overwrite. |
| Corrected candidate readiness | HOLD | A further atomic-initializer owner handoff is pending independent intake. |
| GCC 14.2 build, explicit GNU17 | NOT_RUN | Exact same immutable candidate, controlled Linux runner, compiler/make versions, complete command, exit, warnings and first error. |
| GCC 15.2 build, explicit GNU17 | NOT_RUN | SHA-pinned authorized private-source workflow, runner image and compiler identity, run/job/artifact, command, exit, first error. |
| Dual-GCC acceptance | NOT_CERTIFIED | Both independent builds PASS on the same candidate; neither alone suffices. |
| Functional / ABI / database / sanitizer | NOT_RUN | Separate verification after build gate; no inferred PASS. |
| Independent private diagnostic C11/GNU17 comparison | NOT_RUN / NOT_AUTHORIZED | Retain original C11 witness; any GNU17 variant is a separate proposed diagnostic, not equivalent proof. |

Planned build command for each compiler: `make clean && make -j2 all WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2`, using a Makefile with explicit `-std=gnu17`; check the actual compiler invocation. Preserve exact toolchain identity, build environment, source/workflow SHA and all results in authorized private evidence. Public records contain only generic gate status and non-sensitive run links.

Do not run before separate authorization and corrected candidate intake. No promotion; no private source, private SHA mapping, credentials or decrypted artifacts published. Native platform and ABI/FFI gates remain separate.
