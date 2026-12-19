# Federated R3 evidence delta — 19 December 2026

Protocollo Federato Rev. 2. ANALYSIS ONLY. This is a generic public certification-status note; no private repository/source identifiers, private commit mappings, source paths, raw logs, keys, decrypted packages, credentials or binaries are included.

## Distinct evidence gates

- **Authenticated source transport and encrypted roundtrip: PASS** in the separately authorized pilot. This proves transfer/integrity for that pilot only.
- **Real-source GCC compilation gate: FAIL** in a distinct execution. The first compiler diagnostic is retained in the authorized private coordination record. A compiler failure is not proof of a specific root cause.
- **Second-toolchain portability: NOT_RUN**. A separate independent comparison across both required compiler environments is needed; do not infer compatibility from a single toolchain or synthetic fixture.
- **Functional LIGHT/FULL, ABI/FFI, database and strict sanitizer gates: NOT_RUN**.
- **Independent attestation of a private workload and host-runtime admission: NOT_CERTIFIED**. Public synthetic demonstration evidence cannot substitute for authenticated private-source execution and receipt verification.
- **Group certification / central promotion: NONE**.

The next gate is a separately authorized, fixed-source, one-cause/one-owner compiler diagnosis with recorded compiler versions, exact commands, reproducible preimages and independent verification. Preserve distinct statuses SOURCE_PUBLISHED, STATIC_REVIEWED, EXECUTED, GROUP_CERTIFIED and CENTRALLY_PROMOTED. Never infer one state from another. Unrelated native callback and FFI certification gates remain independent.

This publication changes documentation only; it does not run CI, change source or workflow, authorize a new test, or promote any candidate.

**Status: SOURCE_ROUNDTRIP_PASS / GCC_BUILD_FAIL / DUAL_TOOLCHAIN_NOT_RUN / FUNCTIONAL_NOT_RUN / NO_PROMOTION.**
