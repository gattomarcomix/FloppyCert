# Public certification evidence — updated 2026-12-19

This ledger records **observed public workflow results**, not a blanket FloppyC certification. Historical 2026-12-18 evidence is retained.

## Public runner and fixture evidence (2026-12-18)

| Scope | Public commit | Run ID | GitHub conclusion |
|---|---|---:|---|
| Runner allocation and basic tool availability | 6411644316e8430923680734938dfad0b7631e27 | 50394722126 | success |
| Runner allocation and basic tool availability | 6411644316e8430923680734938dfad0b7631e27 | 50394851401 | success |
| Independent public C compilation and execution | 2b2eff212307211c2d96ddb8f63484bf9b4bd080 | 50395114954 | success |
| Independent public C compilation and execution | 2b2eff212307211c2d96ddb8f63484bf9b4bd080 | 50395217421 | success |
| Independent public ASan/UBSan smoke (initial incorrect expected value) | d24abcc4e0ddc5f3c37f94bf544c9e33196230b2 | 50395465032 | failure |
| Independent public ASan/UBSan smoke (corrected fixture) | d5516095bf095f341717ed6e0502dc4c71a7bec2 | 50395823028 | success |

These fixture runs do not establish FloppyC build or functional correctness.

## Real-source pilot and R3 build (2026-12-19)

| Gate | Public workflow / run | Evidence | Certification status |
|---|---|---|---|
| Encrypted source transport roundtrip | [50480931488](https://github.com/gattomarcomix/FloppyCert/actions/runs/50480931488) | success | TRANSPORT_PASS only |
| R3 GCC build | [50481576745](https://github.com/gattomarcomix/FloppyCert/actions/runs/50481576745) | failure; compiler build step failed; diagnostic artifact produced | BUILD_FAIL |
| Independent GCC 14.2 / GCC 15.2 compatibility | No authorized candidate run yet | NOT_RUN | NOT_CERTIFIED |
| LIGHT / FULL / ABI / SQLite / SAN | No candidate runs | NOT_RUN | NOT_CERTIFIED |
| Independent private diagnostic observer | No authorized execution | NOT_RUN | NOT_CERTIFIED |

R3 workflow source revision: `438920f1ef8b3484426738b9e7570519d93faa51`. Observed runner toolchain: GCC 15.2.0, GNU Make 4.4.1. The first observed compiler error concerned an atomic static initializer. This is a diagnostic observation, not proof of the complete root cause or the only build failure.

A narrow source correction and an explicit GNU17 build-mode change have been prepared separately and statically integrated by their respective owners. **The corrected candidate has not yet passed either compiler build.** No inferred PASS, no promotion, and no blending of unrelated runtime/ABI/native-platform gates.

## Acceptance and evidence boundaries

1. Preserve exact immutable source/workflow identifiers, run/job/artifact references, compiler version, relevant flags, runner image and first diagnostic in the authorized evidence channel.
2. Require independent GCC 14.2 and GCC 15.2 build evidence on the same corrected candidate; a single compiler PASS does not establish dual compatibility.
3. Build success alone does not establish functional, ABI, SQLite or sanitizer certification; these gates require separate evidence.
4. Distinguish public fixtures, encrypted transport, real-source build, and private diagnostic execution. A raw receipt or self-asserted JSON does not prove execution without independent provenance.
5. Keep private source, credentials, decrypted artifacts, private repository mappings and private logs out of this public ledger.

**Current status: R3 BUILD_FAIL on historical baseline; corrected candidate DUAL_GCC_NOT_RUN; NO_PROMOTION.**
