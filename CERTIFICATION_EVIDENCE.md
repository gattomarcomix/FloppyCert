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

## R92 — R3 follow-up gate ordering (2026-12-19)

- Independent static audit found four further uses of the deprecated atomic initializer macro in two native-platform source files. Status: **R3_BLOCKED_ADDITIONAL_ATOMIC_INIT_SITES**. This is static evidence, not a new GCC execution result.
- The previously statically integrated intermediate candidate is **not the final R3 build candidate** and must not be certified as such. Its dual-GCC build remains **NOT_RUN**.
- Owner order: native-platform source owner completes the separately assigned narrow follow-up; group integrator independently reviews and incorporates it into a new immutable candidate; only then run independent clean GCC 14.2 and GCC 15.2 builds on that SAME candidate, with compiler versions, exact flags, source/workflow revisions and run/job/artifact evidence recorded in authorized channels.
- Historical R3 GCC 15.2 failure remains **BUILD_FAIL**. The future candidate is **BUILD_NOT_RUN** until actual independent evidence exists. No promotion; LIGHT/FULL/ABI/SQLite/SAN remain separate NOT_RUN gates.
- This public delta intentionally omits private source code, repository-specific candidate identifiers, credentials and decrypted material. WIN034 and FFI030 remain separate.

## R93 — independent build admission and ownership (2026-12-19)

- Native atomic-initializer owner correction is **CODE_READY** and its independent static audit reports no remaining occurrences within the audited native subtree. **Static verification is not a compiler PASS.**
- Group integrator has independently checked the corrected file contents and retained GNU17 mode. Its proposed candidate commit is **prepared but branch publication is blocked** because an existing push-triggered workflow could automatically dispatch CI; an unreferenced Git commit is not a published branch candidate. **BUILD_NOT_RUN** remains the only supported build status.
- Next owner/gate: group integrator must obtain explicit authorization for the branch update's CI consequence or an authorized trigger-safe publication plan, then publish and pin the integrated candidate. Independent GCC 14.2 and GCC 15.2 clean builds on that same candidate follow only when separately authorized. Central coordinator controls promotion.
- A separate executor group has identified five macro occurrences in its own snapshot; its compatibility manifest is analysis-only, GNU17 Makefile change **HOLD**, and it must not be conflated with the native group R3 build candidate.
- Baseline R3 **BUILD_FAIL** is unchanged; dual GCC **NOT_RUN**, functional and sanitizer gates **NOT_RUN**, **NO_PROMOTION**. WIN034 and FFI030 separate. No private source, credentials, or decrypted artifacts are included here.

## R94 — gate readiness confirmation (2026-12-19)

- Independent native-platform static audit: **PASS_STATIC**, zero remaining occurrences of the deprecated atomic-initializer macro in the audited native subtree. This is not a compiler result.
- The group integrator's corrected candidate is prepared as an **unreferenced commit object**. Branch publication is **BLOCKED_REF_UPDATE_AUTOMATIC_CI** because the current branch has a push-triggered workflow. Do not treat the object as a published branch HEAD or a tested candidate.
- **Next gate owner:** group integrator obtains explicit trigger-safe publication authorization, pins the resulting branch candidate, then obtains separately authorized independent clean GCC 14.2 and GCC 15.2 build evidence on the same revision. Central coordinator retains acceptance authority.
- **DUAL_GCC_NOT_RUN / NO_PROMOTION**. Historical R3 BUILD_FAIL remains unchanged; WIN034 and FFI030 separate. No new CI was authorized by this ledger update.

## R95 — decision pending on automatic dispatch (2026-12-19)

- Independent static audit of the prepared native-group candidate **PASS_STATIC**: exact two-file initializer delta, zero residual deprecated initializer macros in the audited subtree, and GNU17 build flag retained. This does **not** establish build success.
- The candidate remains an **unreferenced Git commit**, with branch publication blocked by an existing push-triggered workflow that could dispatch certification automatically. **Owner decision pending:** (A) explicitly authorize the possible CI/dispatch consequence, (B) authorize a separately controlled trigger change before branch publication, or (C) continue holding publication. No option is implicitly authorized.
- Separate native TLS ownership audit: **OWNER_UNPROVEN**, outside R3 dual-GCC build certification. Do not mix with WIN034 or FFI030.
- **Next gate:** owner decision, published immutable candidate, then independently authorized GCC 14.2 and GCC 15.2 clean builds on that same candidate. Until then **DUAL_GCC_NOT_RUN / NO_PROMOTION**. Historical R3 BUILD_FAIL unchanged.

## R96 — decision hold and separate TLS evidence (2026-12-19)

- Native group integrator published a **post-decision A/B checklist**, but the owner has **not selected A, B or C**. The previously audited candidate remains unreferenced; no authorized branch push, ref update, code change or CI execution is claimed.
- Dual GCC 14.2/15.2 on the corrected candidate: **NOT_RUN**. An independent clean build PASS from both compilers on the same published revision remains mandatory before R3 promotion.
- Separate native TLS destructor-transaction investigation: **OWNER_UNPROVEN / BLOCKED_INTERFACE**; negative regressors **N1–N3 NOT_RUN**. No assertion that a proposed guard is implemented. This is separate from R3, WIN034 and FFI030.
- FCPI 8/8 is an independent gate and must not be inferred from R3 static evidence or from a transport roundtrip. **NO_PROMOTION**.

## R97 — pending decision and separate static contracts (2026-12-19)

- Native group integrator R96 supplied a **draft** of the owner's A/B/C decision and fail-closed post-decision invariants. **No selection or authorization has been received.** The staged candidate remains unreferenced; no ref update, code change or CI is authorized by this entry.
- Native TLS owner R73 defined the **E1 callback-scope retirement / E2 poison / E3 terminal-retirement contract** for future implementation and negative regressors. **CONTRACT_DEFINED_STATIC / OWNER_NOT_PROVEN / N1–N3 NOT_RUN**; this does not certify TLS recovery.
- Separate Linear and POSIX teams have issued static transferability/evidence-reuse audits. Those do not establish runtime equivalence or FCPI 8/8 acceptance and must remain independent of the R3 compiler gate.
- Next action remains an explicit owner decision on the push-trigger consequence, followed by authorized publication and independent clean **GCC 14.2 and GCC 15.2** builds on the SAME immutable candidate. **DUAL_GCC_NOT_RUN / NO_PROMOTION**; WIN034 and FFI030 separate.

## R98 — independent readiness and NO_FP hold (2026-12-19)

- Native group integrator R97 consistency review **PASS_STATIC**; A/B/C owner handoff ready, but **no decision authorized** and the corrected candidate remains unreferenced. Push-trigger decision remains a prerequisite to any controlled publication.
- Separate executor-group Night1556 static three-way path audit: **32 clean additions / 0 direct path conflicts within the scoped 32 files**. This does not resolve other pull-request conflicts, runtime dependencies or certification.
- Native TLS E2 fatal callback notification is **conditional on the existing armed recovery path**; E3 terminal transaction owner is **UNPROVEN** across multiple files. No TLS runtime certification or negative-test PASS is implied.
- Separate NO_FP ABI mapper R84/R85: proposed one-hunk guard **NOT_APPLIED**, reverse include/caller closure **INCOMPLETE**, decision **PENDING**, R46 **HOLD**. **NO_FP MUST NOT BE CERTIFIED** on static proposal or partial caller inspection.
- **DUAL_GCC_14_2_15_2_NOT_RUN / NO_PROMOTION**. FCPI 8/8 independent; WIN034 and FFI030 separate. Historical R3 BUILD_FAIL remains unchanged.

## R99 — scoped delta versus cross-branch qualification (2026-12-19)

- Native-group candidate static audit: **STATIC_DELTA_VERIFIED**, only two native initializer source files changed by the staged commit; cross-branch Linear/POSIX semantic qualification **OPEN**. Static file-diff identity is not evidence that separate branch tests transfer to this candidate.
- LINE 4 identified five divergent Linear blobs; LINE 5 identified divergent POSIX retirement logic and hybrid verification script. These require independent reconciliation and regression before reuse of certification evidence.
- Native TLS E3 terminal owner remains **UNPROVEN**, with a three-file interface design only; no implementation or negative-test PASS.
- ABI/FFI integration has separate terminal cleanup refusal and callee/ValueType lifetime ownership issues; targeted regressors are designed, **NOT_RUN**, not code-ready or certified. WIN034 and FFI030 remain separate.
- Marco's A/B/C decision on the existing push-trigger remains **PENDING**. Staged candidate **UNREFERENCED**; no branch publication or CI authorized. Independent GCC 14.2 and GCC 15.2 real clean builds on the SAME published SHA remain **NOT_RUN**. **NO_FP_NOT_CERTIFIED / FCPI_8_OF_8_INDEPENDENT / NO_PROMOTION**.

## R100 — owner comparison and pre-CODE holds (2026-12-19)

- Native group integrator R99 issued a cross-branch Linear/POSIX owner-comparison handoff; R100 defined static equivalence criteria. **Owner classifications and targeted regressors remain pending**. The staged candidate is still unreferenced; Marco's A/B/C push-trigger decision **PENDING**.
- Native TLS R76 supplied a staged three-file pre-CODE interface plan and independent N1–N3 negative gates. **No code authorization, N1–N3 NOT_RUN, E3 terminal owner UNPROVEN**. Later static audits do not establish terminal ownership.
- Executor-group R102 identified a scoped two-file Night1556 workflow/runner intake, **analysis-only**; external source pin, prerequisites and runtime qualification remain independent. ABI/FFI integrator R76 defined a per-instance cleanup outcome/state contract; terminal cleanup refusal remains an open blocker, not a certified implementation.
- **DUAL_GCC_14_2_15_2_NOT_RUN / NO_PROMOTION / NO_FP_HOLD_NOT_CERTIFIED**. FCPI 8/8 independent; WIN034 and FFI030 separate. Historical R3 BUILD_FAIL unchanged; no CI or candidate ref publication authorized.

## Acceptance and evidence boundaries

1. Preserve exact immutable source/workflow identifiers, run/job/artifact references, compiler version, relevant flags, runner image and first diagnostic in the authorized evidence channel.
2. Require independent GCC 14.2 and GCC 15.2 build evidence on the same corrected candidate; a single compiler PASS does not establish dual compatibility.
3. Build success alone does not establish functional, ABI, SQLite or sanitizer certification; these gates require separate evidence.
4. Distinguish public fixtures, encrypted transport, real-source build, and private diagnostic execution. A raw receipt or self-asserted JSON does not prove execution without independent provenance.
5. Keep private source, credentials, decrypted artifacts, private repository mappings and private logs out of this public ledger.

**Current status: R3 BUILD_FAIL on historical baseline; corrected candidate DUAL_GCC_NOT_RUN; NO_PROMOTION.**
