# R91 — post-R69 dual-compiler admission criteria (analysis only)

2026-12-19. Protocollo Federato Rev. 2. Delta to prior R90 matrix.

The native candidate has completed static blob review, but its Git branch publication is blocked by a push-triggered workflow that could initiate CI. No dual-compiler build has run. The public gate remains **HOLD / NOT_RUN / NO_PROMOTION**.

## Admission conditions

1. Independently validate the immutable post-intake source tree and exact changed-file set; confirm canonical GNU17 build flags and the narrow atomic-initializer corrections without changing unrelated files.
2. Obtain explicit owner authorization for branch-ref publication and any automatic CI/dispatch, or use a separately authorized trigger-safe mechanism. A detached commit object alone is not branch admission.
3. Run clean builds on the **same immutable source candidate** with GCC 14.2 and GCC 15.2 and effective `-std=gnu17`; record runner/toolchain versions, actual compile commands, source/workflow identifiers, process exits, first diagnostic and independent evidence artifacts.
4. Accept DUAL_GCC_BUILD_PASS only after both independently verifiable build outcomes pass. Functional, ABI, database and sanitizer gates remain separate.

## Independent private diagnostic variant

A standalone C11 regression with a negative diagnostic outcome is not automatically covered by a GNU17 Makefile. A proposed GNU17 companion should use the **same source/harness and expected diagnostic**, changing only the compiler standard selection; it must retain the original C11 witness unchanged, independently identify compiler and standard, and never conflate a reproduced defect with correctness. This companion is **PROPOSAL_ONLY / NOT_RUN / NOT_AUTHORIZED**.

No CI, no source changes, no private source/commit mapping, no decrypted artifacts or credentials published. Native and ABI/FFI certification gates remain separate.
