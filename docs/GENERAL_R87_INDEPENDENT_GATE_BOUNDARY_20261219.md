# General R87 — independent certification gates (analysis only)

2026-12-19. Protocollo Federato Rev. 2.

- Source transport integrity and compiler build are **separate gates**. A successful encrypted source roundtrip is not evidence of a successful build.
- The current general R3 build gate is **FAIL**. Independent second-toolchain, functional, ABI, database, and sanitizer gates remain **NOT_RUN**.
- An unrelated private runtime diagnostic checkpoint remains **NOT_RUN / NOT_AUTHORIZED**. It must not be inferred from R3, merged with another certification gate, or promoted.
- Each failure retains one assigned owner and an independent verification boundary; no blind retries or inferred PASS.
- This note records only general gate semantics. It contains no private repository mapping, source path, code, SHA, credentials, decrypted artifacts, or private evidence.

**NO_PROMOTION. NO runtime certification. NO NO_FP/token/tree certification.**
