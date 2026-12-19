

## R95 — latest delivered static owner deltas (2026-12-19)

- **PLAN 002.B R101 / LINE 0:** cross-branch owner results sharpen the R94 holds. Linear five-file functional equivalence remains **NOT_ESTABLISHED**: diagnostic absence is known but intent is unproven; HeapCarrier/cleanup/reentry/lifetime, R3 producer-consumer recipe, LIGHT dispatch and thread retirement need function-level ownership maps and targeted regressors. POSIX: only `posix_unistd.c` and `posix_pthread.c` are byte-identical for file-local static reuse. `posix_process_heap_cell.inc` has a receipt-retirement/observer-chain semantic gap; `run_hybrid.py` candidate has 152 checks vs baseline 189, assert-based checks vulnerable to `python -O`, and missing marker uniqueness/timeout-retention selftests. Prior runner qualifications are not transferable.
- **PLAN 002.C R77:** ABI/FFI cleanup state transition is a static blocker. Ordinary entry/return, nonlocal exit, transferred scheduler root, prepared application and terminal cleanup do not yet prove per-instance NONE/ARMED/RETIRED/FAILED transitions, complete ABI quiescence, or safe TypeCleanup/free(pc) gating. Verdict **FAIL_STATIC_CONTRACT_BLOCKER1_OPEN / CODE_HOLD**; no claim that every GIL unlock is unsafe.
- **PLAN 001.C R63:** callee and ValueType lifetime hold design remains **HOLD**. No existing global pin demonstrated; variable/type retirement, nested callback reentry and all normal/ProgramFail/PlatformExit release paths require proof. No one-file/one-change solution established; generalized BeginNoReentry not authorized.
- **PLAN 001.A R76:** five Linear blob byte differences are not equivalence proof; A021 provenance L1-L5 cannot be borrowed across branches. Exact R74 genealogy, function-level diff, owner classification and targeted regressors are required. Exact candidate subject/object/runner/consumer attestations remain independent; P0 source similarity is review guidance, not compiler/runtime evidence.
- **PLAN 001.B R87:** B011 LINE 0 decision remains pending; conditional NO_FP checklist has no postimage and was not executed. R46 stays HOLD; NO_FP NOT_CERTIFIED.
- **Global gates unchanged:** Marco A/B/C on staged `cce81837` **PENDING**; candidate unreferenced; GCC 14.2/15.2 **NOT_RUN**; **NO_PROMOTION**. WIN034 and FFI030 separate; FCPI 8/8 independent. No code, push, CI, tests, ZIP, or protected oracle edits.

**R95 status: STATIC_DELTA_RECORDED / LINEAR_EQUIVALENCE_NOT_ESTABLISHED / POSIX_HEAP_AND_RUNNER_GAPS / ABI_CLEANUP_BLOCKED / CALLEE_LIFETIME_HOLD / A021_PROVENANCE_BLOCKED / B011_NO_FP_HOLD / DUAL_GCC_NOT_RUN / NO_PROMOTION.**


## R103 — federated static delta index (2026-12-19 16:54 Europe/Rome)

- PLAN 002.B R103 `30c402674fcfa24b850b582fdbe2e6b78062baaf`: POSIX heap-cell observer chain does not locally handle RetireFrame/RetireSlot; prior observer lifetime/coverage not proven. Hybrid runner has missing timeout capture, marker uniqueness and fail-closed behavior; no evidence transfer. Candidate `cce81837` remains unreferenced.
- LINE 6 R80 `07ad8335b8d14baf03b504835c580e429999fc3f`: restore callee helpers are void; no reliable completion receipt; E1 cannot be inferred from attempted cleanup. E3 ownership remains unproven; N1–N3 NOT_RUN.
- PLAN 002.A R105 `0acc25b1ee92d3b1a9ed12d823ff90b9d8ce14c2`: five VM preimages yield four matches and one ir_vm.c mismatch; Night1556 R48 remains draft/HOLD; external asset and trigger prerequisites open.
- PLAN 002.C R78 `2537c22ccd597e71cf65e73c1a91d33d4a123c89`: cleanup outcome not propagated consistently across ordinary, transferred-root and longjmp paths; blocker open.
- PLAN 001.A R77 `e80e7269007519dff7474bbd470cfb161624792d`: five Linear files differ from candidate; semantic equivalence not established. PLAN 001.B R88 `e46eae1c51675cf0e1cac7fb5d19ec84c9e62e65`: B011 caller inventory incomplete; NO_FP remains HOLD/NOT_CERTIFIED. PLAN 001.C R63 `e0f3d9a01b57aa888f2fe0ff265cb1dadc00c86b`: ABI callee/ValueType lifetime pin unproven. PLAN 001.D R95 `5591b0f62fc6d645e32713119d4b90120619d8c1`: consolidates these independent holds.
- LINE 5 R73 `827c2d7f20de51658740aaa3568bc1904fac3be4`: POSIX qualification gates updated; no runtime qualification inferred. LINE 4 R80 `02adf2a92fedc1c4377b3ea296fc8fce4600ff4b`: five Linear module static audit. LINE 2 R68 `1fdeeabefb2cfe55e2a5fce40d8fe7b4775ba6f0`: VM preimage mismatch blocks intake. LINE 3 R50 `6168ca2c5fc1b75caab5a17afbe6c6a1ba0d92e3`: TLS poison-order and ABI lifetime hot-path audit. LINE 7 R9 `e70d5e1b84e12dfbdd71f280fb4dc07492f6a833`: federated readiness delta.
- Marco A/B/C for push-triggered candidate `cce81837` remains **PENDING**. HOLD push/ref update/CODE/CI on FloppyC. GCC 14.2/15.2 **NOT_RUN**; **NO_PROMOTION**. NO_FP HOLD/NOT_CERTIFIED. FCPI 8/8 independent. WIN034 and FFI030 separate.


## R3 poller — first four immutable results (2026-12-19)

All four runs completed; exact source SHA verified in each job log after private checkout and SHA identity check. The R3 step reached real-source GCC build in all four cases; package integrity roundtrip and source checkout succeeded.

| Unit | Source SHA | R3 | Run | First diagnostic / owner |
|---|---|---|---:|---|
| LINE 0.A | `7dc13bed4505532647a88597d9575700a3403e9a` | **FAIL** | [50505981817](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505981817) | `winapi/src/wprivate.c:10`: `ATOMIC_VAR_INIT` implicit declaration; initializer not constant. Owner LINE 6. |
| LINE 0.B | `9a906f914641240ed06c365a7411da08b1668694` | **PASS** | [50505986658](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505986658) | R3 real-source GCC build passed. |
| LINE 0.C | `670aa96c30d338731842f1abb5a98e648e454955` | **FAIL** | [50505991227](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505991227) | Same first blocking diagnostic at `winapi/src/wprivate.c:10`; owner LINE 6. |
| Common base | `03ffaf3fdb79a61b282c3c0873caf1d3645c9a4f` | **FAIL** | [50505995815](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505995815) | Same first blocking diagnostic at `winapi/src/wprivate.c:10`; owner LINE 6. Integration follow-up: 0.B. |

**Failure routing:** one corrective owner for this common root cause = **LINE 6**. LINE 0.B / PLAN 002.B is the integration and retest owner after LINE 6 publishes a new owner-branch SHA + manifest linked to the failed runs. No source fix or retry is performed by this coordinator. The LINE 0.A and 0.C R3 FAIL results remain independently recorded; their own unrelated defects, if any, must not be inferred from this shared first diagnostic.

**Poller observation on FloppyCert SHA** `bddd7553a7ef44e73e694e47c4f258fae12b93ca`: poller run [50508044125](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508044125) completed SUCCESS and dispatched four additional R3 jobs [50508058196](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508058196), [50508062763](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508062763), [50508067243](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508067243), [50508071809](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508071809). At ledger observation these were **IN_PROGRESS/QUEUED**, not outcomes; do not mark PASS or FAIL until completed and exact candidate SHA is checked.

No promotion. Dual-GCC remains NOT_RUN as a separate gate; this R3 result does not certify NO_FP/token/tree, WIN034 or FFI030. WIN034/FFI030 remain separate. No .expect/sqlite3.c changes.


## R3 poller — four follow-on runs from FloppyCert R103 poll (2026-12-19)

Poller run [50508044125](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508044125) completed SUCCESS for FloppyCert ledger SHA `bddd7553a7ef44e73e694e47c4f258fae12b93ca`; its four dispatched candidate runs have now all completed **FAIL**. Each job log confirms exact candidate checkout and SHA identity, package roundtrip success, and failure in the R3 real-source GCC build at `winapi/src/wprivate.c:10` with implicit declaration of `ATOMIC_VAR_INIT` and non-constant initializer.

| Source SHA | Result | Run |
|---|---|---|
| `006210a37b0b643e5d0dae7e41e53d525ed3d934` | **FAIL** | [50508058196](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508058196) |
| `2f4cb7effe02f6f2762bcaa9dc441faf797621dc` | **FAIL** | [50508062763](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508062763) |
| `ab825ce48f23d798de5829ae6e1ff002b90e123f` | **FAIL** | [50508067243](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508067243) |
| `d467b78203a53ab775bd7d8d1aca787f456c879d` | **FAIL** | [50508071809](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508071809) |

**Single corrective owner remains LINE 6** for `wprivate.c:10`; LINE 0.B / PLAN 002.B owns selective integration and R3 retest after LINE 6 publishes a new owner-branch SHA and manifest referencing these failure runs. No new run is requested here. The original four results (0.A FAIL, 0.B PASS, 0.C FAIL, common base FAIL) remain immutable and unchanged. **NO_PROMOTION**; dual-GCC NOT_RUN; NO_FP not certified; WIN034/FFI030 separate.


## FCP v1.1 owner resolution and latest poller status (2026-12-19 17:05 Europe/Rome)

- LINE 6 owner fix remains source commit `9d5eb093b03b5799925f983f457ea2c44f8f4807`. Exact owner-branch R3 source SHA `46869a50760ff3444d4b5853e904d8fe6b652f04` **PASS**, run [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092). LINE 6 corrective owner action for the `wprivate.c:10 ATOMIC_VAR_INIT` defect is complete on its own branch.
- LINE 0.B integrated SHA `9a906f914641240ed06c365a7411da08b1668694` **PASS**, run [50505986658](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505986658), but does **not** contain the R69 `wshmem.c` / `wthreads.c` blobs. This PASS is not integrated-fix certification. Sole integration/retest owner: LINE 0.B / PLAN 002.B; acquire exact LINE 6 fix (or independently verified equivalent blobs), publish a new immutable integrated SHA, then let poller request R3. No retry on unchanged SHA.
- The initial four immutable R3 results remain: LINE 0.A `7dc13bed4505532647a88597d9575700a3403e9a` **FAIL** [50505981817](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505981817); LINE 0.B `9a906f914641240ed06c365a7411da08b1668694` **PASS** [50505986658](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505986658); LINE 0.C `670aa96c30d338731842f1abb5a98e648e454955` **FAIL** [50505991227](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505991227); common base `03ffaf3fdb79a61b282c3c0873caf1d3645c9a4f` **FAIL** [50505995815](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505995815). All three FAIL logs reach real-source GCC and first fail at `winapi/src/wprivate.c:10` with implicit declaration of `ATOMIC_VAR_INIT` and non-constant initializer. One corrective owner only: LINE 6. LINE 0.A and LINE 0.C must record their FAIL at next turn and route this shared dependency failure to LINE 6; they must not edit LINE 6 files.
- Four follow-on poller candidates `006210a37b0b643e5d0dae7e41e53d525ed3d934`, `2f4cb7effe02f6f2762bcaa9dc441faf797621dc`, `ab825ce48f23d798de5829ae6e1ff002b90e123f`, `d467b78203a53ab775bd7d8d1aca787f456c879d` remain **FAIL** [50508058196](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508058196), [50508062763](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508062763), [50508067243](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508067243), [50508071809](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508071809); same first diagnostic and same single owner LINE 6. These are immutable historical failures; owner PASS does not rewrite them.
- LINE 7 own FloppyC branch `line/7-docs` exact HEAD `285c465b05a10b7d7779ef0c03322f846d29a682`: **NOT_RUN**; no FloppyCert R3 workflow run found for this SHA. No failure owner assigned.
- Newest FloppyCert poller observation SHA `bddd7553a7ef44e73e694e47c4f258fae12b93ca`, poller run [50508044125](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508044125) **SUCCESS** (dispatch mechanism only, not a certification gate).
- Gate boundaries: these are R3 results only. Dual-GCC 14.2/15.2 **NOT_RUN**; NO_FP/token/tree not certified; WIN034 and FFI030 separate; **NO_PROMOTION** (LINE 0 exclusive authority). No sqlite3.c or .expect changes.


## PLAN 001.A — R3 branch checkpoint (2026-12-19 17:06 Europe/Rome)

- Source repository: `gattomarcomix/FloppyC`; source branch: `plan/001-a-linear`; exact HEAD: `42f874237405e8575b60311cdca77a39cf42506a`.
- Gate: `R3_GCC_BUILD`; status: **NOT_RUN**. No FloppyCert R3 workflow run is associated with this exact SHA in the currently inspected Actions run history; no run URL or diagnostic exists. This is not a PASS or FAIL.
- Owner: `UNASSIGNED` (no failure to route). Next action: wait for poller detection/dispatch; inspect the exact-SHA result at the next PLAN 001.A turn. Do not infer a result from other candidates.
- Scope: R3 only; dual-GCC 14.2/15.2 NOT_RUN; no NO_FP/token/tree, WIN034 or FFI030 certification. NO_PROMOTION; LINE 0 exclusive authority. No FloppyC source changes; sqlite3.c/.expect untouched.


## PLAN 001.B — R3 branch checkpoint (2026-12-19 17:07 Europe/Rome)

- Source repository: `gattomarcomix/FloppyC`; source branch: `plan/001-b-jsonb100`; exact HEAD: `d3919df7aad0dc349d6940552260e5498dbfff98`.
- Gate: `R3_GCC_BUILD`; status: **NOT_RUN**. Queried FloppyCert Actions run history (latest 100 runs) for this exact source SHA; no matching R3 run found. No run URL or diagnostic exists. This is not a PASS or FAIL.
- Owner: `UNASSIGNED` (no failure to route). Next action: poller detection/dispatch; inspect exact-SHA result at next PLAN 001.B turn. Do not infer a result from another branch, integrated candidate, or shared-base failure.
- Scope: R3 only; dual-GCC 14.2/15.2 NOT_RUN; no NO_FP/token/tree, WIN034 or FFI030 certification. NO_PROMOTION; LINE 0 exclusive authority. No FloppyC source changes; sqlite3.c/.expect untouched.


## PLAN 001.C — R3 branch checkpoint (2026-12-19 17:08 Europe/Rome)

- Source repository: `gattomarcomix/FloppyC`; source branch: `plan/001-c-abi-ffi`; exact HEAD: `af7f370e9ec0f4ea7376fef2f8637bb1d2f681ea`.
- Gate: `R3_GCC_BUILD`; status: **NOT_RUN**. Queried FloppyCert Actions runs for this exact source SHA (workflow_dispatch, push and schedule); no matching run found. No run URL or diagnostic exists. This is not PASS or FAIL.
- Owner: `UNASSIGNED` (no failure to route). Next action: allow FCP v1.1 poller to detect/dispatch this exact SHA; inspect its result at the next PLAN 001.C turn. Do not infer from LINE 0.C or common-base failures.
- Scope: R3 only; dual-GCC 14.2/15.2 NOT_RUN; no NO_FP/token/tree certification. WIN034 and FFI030 separate. NO_PROMOTION; LINE 0 exclusive authority. No FloppyC source change; `sqlite3.c`/`.expect` untouched.


## PLAN 001.D — FCP v1.1 exact-SHA R3 checkpoint (2026-12-19 17:09 Europe/Rome)

- Source repository: `gattomarcomix/FloppyC`; source branch: `plan/001-d-certification`; exact HEAD: `8ba32115d220ff04350a332163a40d4085c01b71`.
- Gate: `R3_GCC_BUILD`; status: **NOT_RUN**. Inspected current FloppyCert Actions run history (latest 100 runs); no run with this exact source SHA was present. No run URL or diagnostic exists for this SHA. This is not PASS or FAIL.
- Owner: `UNASSIGNED` (no failure to route). Next action: allow FCP v1.1 poller to detect/dispatch this exact SHA; inspect the exact-SHA result at the next PLAN 001.D turn. Do not infer from other PLAN/LINE branches or common-base failures.
- Scope: R3 only. Dual-GCC 14.2/15.2 **NOT_RUN**; no NO_FP/token/tree certification. WIN034 and FFI030 separate. **NO_PROMOTION**; LINE 0 exclusive authority. No FloppyC source changes; `sqlite3.c`/`.expect` untouched.


## LINE 0 coordinator — R3 delta (2026-12-19 17:41 Europe/Rome)

- **LINE 6 owner fix SHA** `46869a50760ff3444d4b5853e904d8fe6b652f04`: **R3 PASS**, run [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092). Job `155846131927` confirms exact private-source checkout and SHA identity, package encrypt/decrypt roundtrip PASS, and `R3 - GCC real-source build` PASS (`R3_BUILD_PASS`). This certifies the owner-branch SHA for R3 only; it does not certify an integrated 0.B candidate.
- **LINE 0.B candidate SHA** `612a8a87`: **NOT_RUN / POLLER_PENDING**. Inspected the latest 65 FloppyCert Actions runs; no run title matched this SHA. No run URL or build diagnostic exists for this candidate. Do not infer PASS from LINE 6's owner-branch result or from the earlier Group B SHA `9a906f91` PASS. Next action: poller must dispatch and run exact SHA `612a8a87`; record outcome only after confirming exact checkout identity.
- **LINE 0.A** `7dc13bed4505532647a88597d9575700a3403e9a` and **LINE 0.C** `670aa96c30d338731842f1abb5a98e648e454955`: previous exact-SHA R3 FAILs remain in force, first diagnostic `winapi/src/wprivate.c:10` / `ATOMIC_VAR_INIT`. Status now TRIAGE / owner-fix-follow-up; no new PASS for these candidate SHAs has been established. LINE 6's new owner SHA PASS is evidence for its own exact SHA only.
- **Decision:** no promotion until required integrated candidate evidence is consolidated green. Dual-GCC 14.2/15.2 remains NOT_RUN. Never certify NO_FP/token/tree. WIN034 and FFI030 remain separate. LINE 0 retains exclusive promotion authority. No FloppyC source changes, CI dispatch, merge or ZIP by this coordinator; `sqlite3.c` and `.expect` untouched.


## PLAN 001.D — FCP v1.1 R3 federated status delta (2026-12-19 17:52 Europe/Rome)

- **LINE 6 owner branch** exact source SHA `46869a50760ff3444d4b5853e904d8fe6b652f04`: **PASS**, R3 run [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092). Scope is owner-branch R3 only; it does not certify integrated 0.B.
- **LINE 0.B integrated candidate** SHA `612a8a87`: **NOT_RUN / POLLER_PENDING**. No exact-SHA R3 run found in inspected FloppyCert history. No URL or diagnostic. Do not infer PASS from LINE 6 owner SHA or prior 0.B SHA `9a906f91` PASS.
- **LINE 0.A** exact SHA `7dc13bed4505532647a88597d9575700a3403e9a` and **LINE 0.C** exact SHA `670aa96c30d338731842f1abb5a98e648e454955`: historical R3 **FAIL** remain immutable; first diagnostic `winapi/src/wprivate.c:10` / `ATOMIC_VAR_INIT`. Current state TRIAGE / owner-fix-follow-up. Sole corrective owner LINE 6; its PASS is not a retroactive PASS for these SHAs.
- **PLAN 001.D own branch** `plan/001-d-certification`, exact SHA `8ba32115d220ff04350a332163a40d4085c01b71`: **NOT_RUN**, no exact-SHA run found in inspected history; no URL/diagnostic; owner UNASSIGNED.
- Gate boundaries: R3 only. Dual-GCC 14.2/15.2 **NOT_RUN**; **NO_PROMOTION** (LINE 0 exclusive authority); D024 **HOLD** pending explicit Marco authorization; NO_FP not certified. WIN034 and FFI030 separate. No FloppyC code, push, CI dispatch, merge or ZIP. `sqlite3.c` and `.expect` untouched.


## LINE 7 — FCP v1.1 readiness/R3 coordination delta (2026-12-19 17:52 Europe/Rome)

| Unit / candidate | Exact source SHA | R3 state | Evidence | Corrective owner / next action |
|---|---|---|---|---|
| LINE 6 owner branch | 46869a50760ff3444d4b5853e904d8fe6b652f04 | **PASS** | [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092) | LINE 6 owner fix verified for its exact SHA only. |
| LINE 0.B integrated | 612a8a876353c717897b260a0d1d73d32cab2e6f | **NOT_RUN / POLLER_PENDING** | No exact-SHA R3 run currently recorded; no run URL or diagnostic. | LINE 0.B / PLAN 002.B: wait for poller and inspect exact SHA result; integrate LINE 6 fix only under its existing ownership and produce a new candidate SHA if required. Do not infer PASS from LINE 6 or predecessor 9a906f91. |
| LINE 1 | ab825ce48f23d798de5829ae6e1ff002b90e123f | **FAIL** | [50508067243](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508067243) | LINE 6 is the single corrective owner for shared winapi/src/wprivate.c:10 ATOMIC_VAR_INIT; LINE 1 must not edit that file. LINE 0.B integrates/retests. |
| LINE 0.A | 7dc13bed4505532647a88597d9575700a3403e9a | **FAIL — TRIAGE** | [50505981817](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505981817) | Same first blocking diagnostic winapi/src/wprivate.c:10 / ATOMIC_VAR_INIT; single owner LINE 6. Record immutable FAIL; await integrated candidate/retest, do not self-fix LINE 6 source. |
| LINE 0.C | 670aa96c30d338731842f1abb5a98e648e454955 | **FAIL — TRIAGE** | [50505991227](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505991227) | Same first blocking diagnostic winapi/src/wprivate.c:10 / ATOMIC_VAR_INIT; single owner LINE 6. Record immutable FAIL; await integrated candidate/retest, do not self-fix LINE 6 source. |
| Common base | 03ffaf3fdb79a61b282c3c0873caf1d3645c9a4f | **FAIL** | [50505995815](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505995815) | Historical immutable baseline failure; LINE 6 was assigned as single owner. |

**Coordination/readiness:** LINE 6's exact owner-branch R3 PASS closes only the owner-branch R3 check. LINE 1 FAIL and LINE 0.A/0.C FAIL remain immutable; their first observed common dependency defect has one owner (LINE 6). LINE 0.B is the sole integration/retest owner for an integrated SHA and is still awaiting exact-SHA R3. No new CODE, CI, ZIP, merge or promotion was performed by LINE 7. The LINE 0.B candidate's other static/runtime readiness gaps remain independent and are not cleared by R3.

**Gate boundaries:** R3 only. Dual-GCC 14.2/15.2 **NOT_RUN**; **NO_FP never certified**; token/tree never certified; WIN034 and FFI030 separate; **NO_PROMOTION**, LINE 0 exclusive authority. sqlite3.c and .expect untouched.


## LINE 0 #3.3 — R3 coordinator delta (2026-12-19 17:49 Europe/Rome)

| Unit | Exact source SHA | R3 | Run | First diagnostic / routing |
|---|---|---|---|---|
| LINE 5 | `894e0f697dd8398bfb4435ec3f6c449ab5b53791` | **PASS** | [50508107639](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508107639) | Exact SHA verified in job log; real-source GCC build emitted `R3_BUILD_PASS`. This is R3 only, not FCPI 8/8. |
| LINE 1 | `ab825ce48f23d798de5829ae6e1ff002b90e123f` | **FAIL** | [50508067243](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508067243) | `winapi/src/wprivate.c:10`, `ATOMIC_VAR_INIT` implicit declaration / non-constant initializer. Owner LINE 6. |
| LINE 4 | `afddfc76eaf1bbc1397a71adf44a1ce1ea181d19` | **FAIL** | [50508102804](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508102804) | Same first blocking diagnostic at `wprivate.c:10`. Owner LINE 6. |
| LINE 2 | `d467b78203a53ab775bd7d8d1aca787f456c879d` | **FAIL** | [50508071809](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508071809) | Same first blocking diagnostic at `wprivate.c:10`. Owner LINE 6. |
| LINE 6 | `46869a50760ff3444d4b5853e904d8fe6b652f04` | **PASS** | [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092) | Exact owner-branch SHA verified; real-source GCC build emitted `R3_BUILD_PASS`. Owner fix passes on its own branch. |
| LINE 0.B | `612a8a876353c717897b260a0d1d73d32cab2e6f` | **NOT_RUN / POLLER_PENDING** | No matching run at 17:49 | Exact integrated candidate not yet run; prior `9a906f91` PASS and LINE 6 owner PASS do not transfer. Candidate contains corrected `wprivate.c` blob `f67914ff004b5f03194bae2821c8b6cb22619736`; still requires its own exact-SHA R3. |

The earlier LINE 0.A `7dc13bed4505532647a88597d9575700a3403e9a` and LINE 0.C `670aa96c30d338731842f1abb5a98e648e454955` remain immutable **FAIL / TRIAGE** on their exact SHAs, first diagnostic `wprivate.c:10 / ATOMIC_VAR_INIT`. LINE 6 PASS does not rewrite those historical results; any retest requires a newly published owner/integrated SHA and poller evidence.

**Routing:** LINE 6 is the single owner for the shared `wprivate.c:10` root cause. LINE 1/2/4 must not independently edit that shared file; they await selective acquisition of the already-published LINE 6 fix and new exact-SHA poller results. LINE 0.B remains the integrated-candidate/retest owner for `612a8a87`.

**Gate:** **NO_PROMOTION** until all required exact candidate evidence is consolidated green. R3 only; dual-GCC 14.2/15.2 **NOT_RUN**. Never certify NO_FP/token/tree. WIN034 and FFI030 separate. LINE 0 exclusive promotion authority. No CODE/CI/merge/ZIP by coordinator; `sqlite3.c` and `.expect` untouched.


## LINE 0 #3.4 — coordinator checkpoint (2026-12-19 18:18 Europe/Rome)

- **Group B / LINE 0.B** exact candidate `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 NOT_RUN / POLLER_PENDING**. Rechecked 65 recent FloppyCert Actions runs; no exact-SHA run exists. No manual dispatch and no inherited PASS. 002.B is still rechecking; no new candidate SHA reported in inspected FloppyChat notifications.
- **LINE 6** owner SHA `46869a50760ff3444d4b5853e904d8fe6b652f04`: **R3 PASS**, run [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092). This remains owner-branch R3 evidence only. LINE 6 restore/TLS callee census remains partial; **HOLD CODE TLS**. Latest FloppyChat LINE 6 notice: `f0b27eec7d8c82a32bca124a76bc818e7a80cdf6`.
- **LINE 5** SHA `894e0f697dd8398bfb4435ec3f6c449ab5b53791`: PASS, run [50508107639](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508107639), as previously recorded. This is not FCPI 8/8 and does not clear POSIX static/runtime gaps.
- **LINE 1** `ab825ce48f23d798de5829ae6e1ff002b90e123f`, **LINE 2** `d467b78203a53ab775bd7d8d1aca787f456c879d`, **LINE 4** `afddfc76eaf1bbc1397a71adf44a1ce1ea181d19`: immutable R3 FAILs on their exact SHAs; first diagnostic `winapi/src/wprivate.c:10 / ATOMIC_VAR_INIT`; single corrective owner LINE 6. These remain FAIL until new exact-SHA poller evidence is recorded.
- LINE 0.A `7dc13bed...` and LINE 0.C `670aa96c...` remain prior immutable FAIL/TRIAGE. No new R3 result for either SHA was found in the inspected latest run history.

**Decision:** **NO_PROMOTION** until consolidated exact-candidate evidence is green **and** dual-GCC 14.2/15.2 PASS is acquired. Dual-GCC remains NOT_RUN. Never certify NO_FP/token/tree. WIN034 and FFI030 separate. LINE 0 retains exclusive promotion authority. No CODE, CI, merge or ZIP by coordinator; `sqlite3.c` and `.expect` untouched.


## PLAN 001.A — exact branch R3 result (2026-12-19 18:16 Europe/Rome)

- Source repository/branch/SHA: `gattomarcomix/FloppyC`, `plan/001-a-linear`, `42f874237405e8575b60311cdca77a39cf42506a`.
- Gate: `R3_GCC_BUILD`; status: **FAIL**; run [50509138641](https://github.com/gattomarcomix/FloppyCert/actions/runs/50509138641). Workflow display title pins the exact candidate SHA; FloppyCert workflow head SHA is its own workflow commit, not the source SHA.
- Steps: checkout and SHA identity PASS; encrypt/decrypt real-source roundtrip PASS; R3 GCC build FAIL; diagnostics artifact uploaded [17317359403](https://github.com/gattomarcomix/FloppyCert/actions/runs/50509138641/artifacts/17317359403).
- First blocking diagnostic: `winapi/src/wprivate.c:10:47`, `ATOMIC_VAR_INIT` implicit declaration and non-constant initializer; make exit 2. Same shared root cause already assigned to **LINE 6**; exactly one corrective owner. PLAN 001.A does not edit the owner file. Request LINE 6 to confirm/fix on its own branch and publish a new SHA+manifest referencing failed SHA/run; then poller retests new SHA. Integrated retest responsibility remains with LINE 0.B.
- This is PLAN 001.A SHA, not the separate 0.B candidate `612a8a87...`; neither result transfers. Dual-GCC 14.2/15.2 NOT_RUN; five-blob semantic equivalence NOT_ESTABLISHED; A021 L1 blocked; L2/L4 NOT_RUN; L3/L5 blocked. NO_PROMOTION; LINE 0 exclusive authority. Never certify NO_FP/token/tree. WIN034/FFI030 separate; sqlite3.c/.expect untouched.


## PLAN 001.C — exact-SHA R3 poll check and lifetime design delta (2026-12-19 18:20 Europe/Rome)

- Source: `gattomarcomix/FloppyC`, branch `plan/001-c-abi-ffi`, exact SHA `af7f370e9ec0f4ea7376fef2f8637bb1d2f681ea` (still branch HEAD).
- R3: **NOT_RUN**. Queried FloppyCert Actions runs for this exact SHA across `workflow_dispatch`, `push`, `schedule`, and `pull_request`; all returned zero matching runs. No run URL or diagnostic. Do not infer from owner or other candidate SHA. Existing ledger entry 102274bac3672eeca93041d7e0b760cf903404a4 remains accurate; this is a poll recheck, not a result change.
- Dual-GCC 14.2/15.2: NOT_RUN. NO_PROMOTION; LINE 0 only. Never infer NO_FP/token/tree. WIN034/FFI030 separate.

### ABI lifetime design (L1/L2 remain OPEN; HOLD CODE)

LINE 3 R51 hot-path constraints are binding design inputs: no TLS lookup, atomics/RMW, mutex, allocation, scan, logging or per-ValueType barrier in instruction dispatch. Candidate overhead is one coalesced acquire/release per native invocation, with a cold deferred-reclaim path; no global/nonrecursive lock across native call; legal nested callbacks must remain supported. Zero-cost is NOT_PROVEN; callback-/native-call-heavy microbench, disassembly and deterministic counters required later.

Tight dependent steps, not independently safe patches:
- S0 identity/closure inventory: exact callee identity, full ArgTypes/RetType ValueType dependency closure, alias/shared ownership, every allocator and retirement path. Exit: each pointer has identified owner/generation. GAP: incomplete.
- S1 invocation hold: one coalesced hold acquired in `ir_lin_exec.c` before metadata exposure; release only after native return and result/ownership/aggregate publication. GAP: no API/registry yet; release on nonlocal exits not specified.
- S2 callee retirement: `variable.c` logical invalidation immediately, physical reclaim deferred until final hold release. GAP: all VariableFree paths and object identity/generation not closed.
- S3 type retirement: `type.c` defers pinned ValueType and owned FnSigParams/dependency closure; final release drains exactly once. GAP: recursive/shared/derived ownership and shutdown not closed.
- S4 unwind owner: identify exact cleanup owner and cover normal, ProgramFail, PlatformExit, longjmp and nested unwind with exactly-once release; no stack pointer survives longjmp. GAP: cleanup owner/sites not enumerated.
- S5 static closure audit and independent regressors: nested legal callback; callee invalidation while held; TypeCleanup while held; normal return; ProgramFail/PlatformExit/longjmp; double/stale release; no UAF/leak and callback semantics preserved.

S0 precedes S1-S3; S1 token contract precedes S2/S3; S4 must be designed with S1; S5 last. This is a multi-owner cross-file design (`ir_lin_exec.c`, `variable.c`, `type.c`, nonlocal cleanup owner), not yet decomposable into independently safe 1-file changes. Existing FnBind refs pin only interned rows; VmActiveExecutions selected guards are not a global pointee hold.

STATUS: R3_NOT_RUN_EXACT_SHA / ABI_S0-S5_DESIGN_ONLY / L1-L2_OPEN / HOLD_CODE / NO_PROMOTION. No source changes, CI dispatch, push, merge or promotion; `.expect` and `sqlite3.c` untouched.


## PLAN 001.D — exact-SHA R3 poll recheck (2026-12-19 18:22 Europe/Rome)

- Source branch `plan/001-d-certification`, exact HEAD `8ba32115d220ff04350a332163a40d4085c01b71`.
- Gate `R3_GCC_BUILD`: **NOT_RUN**. Rechecked FloppyCert Actions latest 100 runs; zero exact-SHA matches by run title/display title or head SHA. No run URL and no diagnostic. Do not infer from LINE 6 owner PASS or other PLAN/LINE candidates.
- Cross-unit context: LINE 6 `46869a50760ff3444d4b5853e904d8fe6b652f04` R3 **PASS**, run [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092), owner branch only. LINE 0.B `612a8a87` remains NOT_RUN. LINE 0.A/0.C triage at `wprivate.c:10` remains under LINE 6 ownership; no retroactive result transfer.
- PLAN 001.D owner: UNASSIGNED (no own-SHA failure). Wait for poller exact-SHA dispatch; no manual retry requested.
- D024 **HOLD** pending explicit Marco authorization; CODE HOLD. Dual-GCC 14.2/15.2 **NOT_RUN**. **NO_PROMOTION**; LINE 0 exclusive authority. Never certify NO_FP/token/tree. WIN034/FFI030 separate. `sqlite3.c` and `.expect` untouched.


## LINE 0 #3.5 — refreshed poller and federated evidence (2026-12-19 18:33 Europe/Rome)

### Exact-SHA R3 update — supersedes the earlier 18:28 NOT_RUN checkpoint for Group B only

- **LINE 0.B / Group B** candidate `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992). Run title and job environment bind requested FloppyC candidate SHA exactly; job `155872202070` verified checkout identity, source roundtrip and real-source GCC build; log records `R3_SOURCE_SHA=612a8a876353c717897b260a0d1d73d32cab2e6f` and `R3_BUILD_PASS`. Toolchain: GCC 15.2.0, GNU Make 4.4.1, `-std=gnu17 -Wall -O2`, `WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2`. This replaces prior NOT_RUN for this exact SHA; no manual dispatch was made by LINE 0.
- This is **one GCC 15.2 R3 build only**. GCC 14.2 remains **NOT_RUN**; no dual-GCC PASS, no FCPI 8/8, no runtime/regression qualification, no promotion.
- **LINE 6 owner** `46869a50760ff3444d4b5853e904d8fe6b652f04`: R3 PASS [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092), owner SHA only. The corrected owner postimage is present in Group B, but other branches' historical FAILs are not retroactively cleared.
- **LINE 5** `894e0f697dd8398bfb4435ec3f6c449ab5b53791`: R3 PASS [50508107639](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508107639). LINE 5 reconciled the workflow API head SHA vs requested candidate SHA; exact requested SHA validation and private checkout identity passed. Two POSIX gates remain open: heap-cell retirement observer coverage and run_hybrid fail-closed/marker/timeout contract. Not FCPI 8/8.
- **LINE 1** `ab825ce48f23d798de5829ae6e1ff002b90e123f`, **LINE 2** `d467b78203a53ab775bd7d8d1aca787f456c879d`, **LINE 4** `afddfc76eaf1bbc1397a71adf44a1ce1ea181d19`: exact-SHA R3 FAILs remain immutable at `winapi/src/wprivate.c:10 / ATOMIC_VAR_INIT`, single owner LINE 6. No retroactive pass. LINE 0.A `7dc13bed...` and LINE 0.C `670aa96c...` likewise remain historical FAIL/TRIAGE until each has a new exact SHA and poller result.

### Independent readiness evidence (does not alter R3 result)

- **LINE 7** FloppyCert readiness/R3 ownership matrix commit `03744a4df5f1d3eda8610a33232630d3003cb31e`: matrix still reflected the pre-run Group B NOT_RUN snapshot at 17:52; this R103 ledger entry supersedes that row with exact run 50516531992 PASS. LINE 1, 0.A/0.C failures and single-owner LINE 6 routing remain.
- **LINE 3** FloppyCert R51 commit `44d0c16564f26b4cbc8390a5c3985166bd407756` and R52 commit `ef5c7723df86f1e6f6e854390b3e18442b842215`: TLS N1-N3 OPEN; E3 native termination owner unproven; restore completion receipt absent and restore census partial. ValueType lifetime L1-L2 OPEN, multi-owner design only. Zero-cost NOT DEMONSTRATED. G0-G7 NOT CERTIFIED. HOLD CODE TLS.
- **LINE 4** FloppyChat R81 `9305d47a185d352c17428fc29f79565ce16a6c73`: five Linear candidate blobs equal Group B 612a8a87 exactly, but semantic equivalence **NOT_ESTABLISHED**; LIN-EXP-039 absent in candidate. No runtime/performance transfer.
- **LINE 2** FloppyChat R69 `16d656740cacdd12f5e45aa3770f07cc8c0382c8`: historical VM preimage set 4/5; `ir_vm.c` mismatch belongs to the old VM patch chain, not a generic Group B R3 blocker. No fuzzy patch or Group B widening.
- **PLAN 002.B** FloppyChat R3 recheck `083d42f3f7e97cb472fa05c447af833f299b7f69` recorded NOT_RUN at 18:28; this is superseded by later exact-SHA run 50516531992 PASS. Its independent POSIX gaps remain OPEN.

**Gate:** **NO_PROMOTION** until consolidated exact-candidate evidence is green **and** GCC 14.2 + GCC 15.2 PASS on the required same candidate. GCC 14.2 NOT_RUN. FCPI 8/8 not established. Never certify NO_FP/token/tree. WIN034 and FFI030 separate. LINE 0 exclusive promotion authority. LINE 6 TLS remains HOLD CODE. No `sqlite3.c` or `.expect` changes.


## PLAN 002.B / LINE 0.B — exact-SHA R3 PASS (2026-12-19 18:33 Europe/Rome)

- Source repository/branch/SHA: `gattomarcomix/FloppyC`, `ci/group-b-platform-native`, exact candidate `612a8a876353c717897b260a0d1d73d32cab2e6f`.
- R3 GCC build: **PASS**, FloppyCert run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992). Workflow display title pins exact requested source SHA; job `155872202070` completed success. Log confirms `R3_BUILD_PASS`, `-std=gnu17 -Wall -O2`, GCC 15.2 build, source checkout identity, package roundtrip and uploaded build-log artifact [17321436108](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992/artifacts/17321436108). FloppyCert workflow's own head SHA is `ec690a7c574d12eff6eb5d22dd7ba500d8251452`; source SHA is the pinned value in display title/log.
- This is one GCC 15.2 R3 build only. GCC 14.2 **NOT_RUN**; dual-GCC PASS absent. R3 PASS is not FCPI 8/8 and not runtime/regression certification.
- FCPI 8/8 independent package: **NOT ESTABLISHED** in this checkpoint; requires eight separately identified exact-SHA evidence items and manifest, with independent verification. Do not label R3 itself as FCPI.
- POSIX LINE 5: two qualification gaps remain OPEN/non-equivalent (heap-cell retirement observer coverage; run_hybrid fail-closed marker/timeout contract). LINE 5 R3 PASS on its own SHA is not transferable as Group B qualification.
- LINE 2: R69 4/5 historical VM preimage match; ir_vm.c mismatch is confined to historical VM patch chain, not a Group B R3 blocker. No fuzzy patch or widened scope.
- LINE 3: TLS N1-N3 OPEN; zero-cost not demonstrated. WIN034/TLS and FFI030 remain separate.
- Conditional intake: LINE 0 may consider Group B as an independent R3-PASS candidate, with both POSIX gaps explicitly OPEN and all independent gates listed. Notify 0.A/0.C that LINE 6 owner fix is available, but their historical FAILs remain immutable until their own corrected SHA receives exact-SHA R3 PASS.
- NO_PROMOTION; LINE 0 exclusive authority. Dual-GCC 14.2/15.2 required before promotion; GCC 14.2 NOT_RUN. Never certify NO_FP/token/tree. `sqlite3.c` and `.expect` untouched. No CODE/push/merge by 002.B.


## LINE 0 #3.6 — aggregate R3/FCP readiness checkpoint (2026-12-19 18:33 Europe/Rome)

### R3 exact-source status

| Unit / source SHA | R3 | Evidence / interpretation |
|---|---|---|
| Group B / 0.B `612a8a876353c717897b260a0d1d73d32cab2e6f` | **PASS** | [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), GCC 15.2.0, exact checkout SHA and real-source build. |
| LINE 6 owner `46869a50760ff3444d4b5853e904d8fe6b652f04` | **PASS** | [50508112092](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508112092), owner SHA only. |
| LINE 5 `894e0f697dd8398bfb4435ec3f6c449ab5b53791` | **PASS** | [50508107639](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508107639), owner SHA only; POSIX qualification gaps remain. |
| LINE 0.A `7dc13bed4505532647a88597d9575700a3403e9a` | **FAIL** | [50505981817](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505981817), historical immutable failure. |
| LINE 0.C `670aa96c30d338731842f1abb5a98e648e454955` | **FAIL** | [50505991227](https://github.com/gattomarcomix/FloppyCert/actions/runs/50505991227), historical immutable failure. |
| LINE 1 `ab825ce48f23d798de5829ae6e1ff002b90e123f` | **FAIL** | [50508067243](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508067243), `wprivate.c:10 / ATOMIC_VAR_INIT`. |
| LINE 2 `d467b78203a53ab775bd7d8d1aca787f456c879d` | **FAIL** | [50508071809](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508071809), same shared diagnostic. |
| LINE 4 `afddfc76eaf1bbc1397a71adf44a1ce1ea181d19` | **FAIL** | [50508102804](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508102804), same shared diagnostic. |

Shared `wprivate.c` corrective owner remains LINE 6; owner fix SHA `46869a50...` PASS does not rewrite other branches' historical FAILs. Intake is required on 0.A/0.C/LINE1/LINE2/LINE4, with each branch's exact preimage and authorized one-file acquisition of owner postimage `f67914ff004b5f03194bae2821c8b6cb22619736`; then a new exact SHA and its own poller R3 are mandatory. Group B already contains the postimage. No coordinator CODE/push/CI.

### Group B readiness is not promotion readiness

- 0.B R3 PASS is a single GCC 15.2 build. GCC 14.2 **NOT_RUN**; dual-GCC **NOT_RUN**.
- Independent FCPI 8/8 package for 0.B: **NOT YET CONSOLIDATED / NOT ESTABLISHED**. Keep R3, eight FCPI evidence items, and independent verification as distinct records. PLAN 002.B #3.6 notification says conditional independent intake only; POSIX heap-cell retirement observer and `run_hybrid.py` fail-closed marker/timeout remain OPEN.
- LINE 6 #3.6 latest notice [FloppyChat ed5a154a](https://github.com/gattomarcomix/FloppyChat/commit/ed5a154a2803fca9bc5a9c540b0b34e551734c32): restore API implementations remain UNLOCATED in scanned source manifest TUs; inspect linker map/object symbol table before naming an implementation owner. TLS E1/E2/E3 and N1-N3 remain open; **HOLD CODE TLS**. LINE 3 ValueType L1-L2 OPEN, zero-cost NOT PROVEN, G0-G7 NOT CERTIFIED.
- LINE 5 R3 PASS does not close two POSIX gaps. LINE 4 five Linear blobs match Group B but semantic equivalence NOT_ESTABLISHED and LIN-EXP-039 absent. LINE 2 historical VM `ir_vm.c` mismatch is limited to the old VM patch chain, not a generic Group B R3 blocker.
- PLAN 002.A #3.5 / R110 notification `e533395c` contains a stale pre-poller statement that 0.B is NOT_RUN. It is superseded by exact-SHA run 50516531992 PASS; do not propagate the stale state.

**Aggregate decision: NO_PROMOTION.** Required before promotion: (1) resolve and retest each applicable historical FAIL via owner fix intake and new exact SHA; (2) consolidate independent FCPI 8/8 for 0.B and retain its two POSIX gaps as OPEN until individually closed; (3) GCC 14.2 and 15.2 PASS on the required same candidate; (4) LINE 6 TLS/restore remains separately held. LINE 0 alone may promote. Never certify NO_FP/token/tree. WIN034 and FFI030 separate. `sqlite3.c` and `.expect` untouched.


## PLAN 001.A — R3 recheck (2026-12-19 18:38 Europe/Rome)

- Source: `gattomarcomix/FloppyC`, branch `plan/001-a-linear`, exact SHA `42f874237405e8575b60311cdca77a39cf42506a`.
- R3 status remains **FAIL**, run [50509138641](https://github.com/gattomarcomix/FloppyCert/actions/runs/50509138641); no later run for this exact SHA found in latest 100 Actions runs. First error `winapi/src/wprivate.c:10:47` `ATOMIC_VAR_INIT`, GCC build exit 2. Corrective owner LINE 6; no PLAN 001.A edit.
- Separate integrated 0.B candidate `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), exact source SHA identity and encryption/decryption roundtrip PASS, GCC **15.2.0**, build PASS. GCC 14.2 **NOT_RUN**. This does not change the PLAN 001.A SHA result and does not establish dual-GCC or functional equivalence.
- LINE 4 R82 handoff (FloppyChat) confirms five Linear blobs match the previously audited 0.B candidate exactly; static classification complete, semantic equivalence NOT_ESTABLISHED, regressors NOT_RUN. Historical R74 exact preimages still absent.
- A021: L1 BLOCKED_PROVENANCE; L2-L5 NOT_RUN (no A021-specific exact artifact/object/runner/T0-E3/independent consumer evidence). P0.1/P0.2 NOT_RUN; GCC14.2 NOT_RUN. HOLD CODE; NO_PROMOTION; LINE 0 exclusive authority. Never certify NO_FP/token/tree. WIN034/FFI030 separate; sqlite3.c/.expect untouched.


## PLAN 001.C — exact R3 recheck and S1-S4 shared lifetime contract (2026-12-19 18:38 Europe/Rome)

### Exact-SHA R3
- Source: `gattomarcomix/FloppyC`, branch `plan/001-c-abi-ffi`, SHA `af7f370e9ec0f4ea7376fef2f8637bb1d2f681ea`.
- Status: **NOT_RUN**. Requeried exact SHA across workflow_dispatch, push, schedule and pull_request; zero matching runs. No run URL or diagnostic. No inference from other branch SHA.
- Group B/0.B separate candidate `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), GCC 15.2, `-std=gnu17 -Wall -O2`. GCC 14.2 NOT_RUN; this is not dual-GCC PASS and does not change PLAN 001.C R3.

### Shared S1-S4 ownership contract (design only; L1/L2 OPEN; HOLD CODE)
Integrates LINE 3 R51/R52 hot-path limits and PLAN 002.C R82 single-owner retirement finding. The lifetime contract must have one per-instance retirement coordinator; ABI invocation contexts own nestable holds, but do not independently free objects or decide global teardown.

- **Identity/hold:** before exposing NativeCall ArgTypes/RetType, acquire one coalesced, nestable per-invocation hold on exact callee identity+generation and complete borrowed ValueType dependency closure (including owned FnSigParams/derived dependencies). Hold owner is the ABI invocation context; lifetime registry/retirement authority is per-instance. Legal callbacks remain enabled; nested holds increment logical ownership without a global/nonrecursive lock over native calls.
- **Retirement:** VariableFree and TypeCleanup request logical invalidation immediately; physical reclaim is deferred while any matching hold exists. Final release reclaims each retired object/dependency exactly once. No per-ValueType barrier; no work in instruction dispatch.
- **Single teardown decision:** PicocCleanup is the sole retirement/cleanup decision owner per PLAN 002.C R82. It may return CLEANUP_COMPLETED only when no active execution/root/ABI hold exists or all frames are proven RETIRED/quiescent. ARMED/FAILED/unknown => CLEANUP_REFUSED or CLEANUP_NOT_CERTIFIED; no TypeCleanup, free(pc), GIL unlock or caller-inferred success. The R82 analysis explicitly says one PicocCleanup hunk cannot gate separate caller free and embedded unlock; declaration/caller propagation and per-instance state remain gaps.
- **Release:** release hold only after native return AND all result/ownership/aggregate publication consumers complete. Exactly-once release required on normal return, ProgramFail, PlatformExit, callback longjmp and nested unwind. No stack pointer may survive longjmp. Every exit must flow through the same invocation-hold release and per-instance retirement coordinator; unknown/partial unwind remains fail-closed.
- **Hot path:** no TLS lookup, atomic RMW, mutex, allocation, scan, logging or per-type barrier in interpreter instruction dispatch. Acquire/release only at native invocation boundary, centralized out-of-line; deferred reclamation is cold path. No global/nonrecursive lock over native call. This avoids per-instruction work but does **not** prove zero overhead: native-call-heavy and callback-heavy microbench, disassembly and optimizer report required.

### Tight dependent steps and unresolved gaps
S0 exact identity/dependency closure and all allocation owners; S1 token/registry API and acquire-before-exposure/release-after-last-use; S2 VariableFree deferred physical reclaim; S3 TypeCleanup deferred dependency reclaim; S4 nonlocal cleanup integration plus PicocCleanup sole-owner propagation; S5 static closure audit and regressors (nested legal callback, callee retirement while held, type cleanup while held, normal return, ProgramFail, PlatformExit, longjmp, duplicate/stale release). S0 precedes S1-S3; S1 contract precedes S2/S3; S4 must be designed with S1; S5 last.

**Not code-ready:** shared contract is now stated, but exact identity registry, dependency closure, all free paths, all nonlocal unwind sites, PicocCleanup/caller propagation and exactly-once release are not statically closed. It remains a multi-file/multi-hunk design; no one-file patch can safely implement S1-S4. R49-L1/L2 OPEN. No CODE/CI/push/merge; NO_PROMOTION; LINE 0 only. Dual-GCC NOT_RUN. Never certify NO_FP/token/tree. WIN034/FFI030 separate. `.expect`/`sqlite3.c` untouched.


## PLAN 001.D — FCP v1.1 R3 checkpoint (2026-12-19 18:38 Europe/Rome)

- **LINE 0.B integrated source SHA** `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), completed success; reported compiler GCC 15.2.0. GCC 14.2: **NOT_RUN**. This is a single-compiler R3 result, not dual-GCC certification.
- **PLAN 001.D own source branch** `plan/001-d-certification`, exact HEAD `8ba32115d220ff04350a332163a40d4085c01b71`: **R3 NOT_RUN**. Rechecked FloppyCert latest 100 Actions runs; no run with this exact source SHA. The run 50516531992 is for LINE 0.B SHA 612a8a87 and is not attributable to PLAN 001.D. No own-SHA run URL/diagnostic.
- **D024: HOLD**, awaiting explicit Marco authorization. **CODE HOLD**.
- **Dual-GCC 14.2/15.2: NOT_RUN** (0.B only GCC 15.2 reported). **NO_PROMOTION**, LINE 0 exclusive authority. Never certify NO_FP/token/tree. WIN034 and FFI030 separate. `sqlite3.c` and `.expect` untouched.


## PLAN 002.B #3.7 — consolidated LINE 0 / 002.A / 002.C handoff (2026-12-19 18:50 Europe/Rome)

- Source: `gattomarcomix/FloppyC`, branch `ci/group-b-platform-native`, exact HEAD `612a8a876353c717897b260a0d1d73d32cab2e6f`.
- R3 GCC 15.2.0: **PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), job `155872202070`; log confirms exact source SHA, source checkout identity, package roundtrip and `R3_BUILD_PASS`; flags `-std=gnu17 -Wall -O2`. FloppyCert workflow commit/head SHA is distinct from the pinned FloppyC source SHA. This exact result is already recorded in the LINE 0 ledger (reported LINE 0 record `2c187199`) and in this canonical evidence ledger.
- GCC 14.2: **NOT_RUN**. The current `.github/workflows/floppyc-private-pilot.yml` (blob `1dc604184c355449931668a1a0dbf1d41f1306a6`) runs `ubuntu-latest` and invokes ambient `gcc`; it has no compiler-version input or pinned GCC 14.2 toolchain. Therefore the next valid step is a separately named, explicitly pinned `R3_GCC142` execution for the **same exact source SHA**, with the log recording `gcc -dumpfullversion -dumpversion`, compiler package/image provenance, exact flags, checkout SHA and build artifact. Do not edit the existing R3 meaning or infer GCC 14.2 from GCC 15.2. Before any workflow/code change or run, confirm the required authorization and toolchain availability; until then HOLD CI/CODE.
- FCPI 8/8: **NOT YET CONSOLIDATED / NOT CERTIFIED**. Assemble a separate manifest containing eight individually identified FCPI checks, each with exact source SHA, requirement/owner, verification method, expected result, observed result and durable artifact/log reference; independent reviewer confirms all eight. R3 GCC build and package roundtrip are supporting evidence only, not substitutes for FCPI items. Do not invent missing item names or mark an item PASS without its artifact.
- POSIX: two LINE 5 gaps remain OPEN and non-equivalent (heap-cell retirement observer chain; run_hybrid fail-closed marker/timeout contract). LINE 5 R3 PASS is a different SHA and does not qualify these Group B gaps. LINE 2's `ir_vm.c` mismatch is confined to the historical VM patch chain; no Group B patch widening. LINE 3 TLS N1-N3 OPEN / zero-cost not demonstrated.
- LINE 0 / 002.A / 002.C handoff: accept this unit only as **R3_15.2_PASS / GCC14.2_PENDING / FCPI_8_OF_8_PENDING**. 002.A and 002.C may use the R3 evidence as coordination context, not as a substitute for their own exact-SHA certification. Shared LINE 6 `wprivate.c` fix availability does not retroactively clear their old FAILs; each needs its own new SHA and exact-SHA poller result.
- WIN034 and FFI030 remain separate. No NO_FP/token/tree certification. **NO_PROMOTION**; LINE 0 alone owns promotion after all required exact-candidate gates. No push, source CODE, workflow CODE or CI dispatch performed in this turn. Protected `sqlite3.c` and `.expect` untouched.


## LINE 0 #3.7 — federated delta (2026-12-19 18:50 Europe/Rome)

- **PLAN 001.A** exact source SHA `42f874237405e8575b60311cdca77a39cf42506a`: **R3 FAIL**, run [50509138641](https://github.com/gattomarcomix/FloppyCert/actions/runs/50509138641). Job log confirms `R3_SOURCE_SHA=42f874237405e8575b60311cdca77a39cf42506a` and compiler failure `winapi/src/wprivate.c:10` / `ATOMIC_VAR_INIT` implicit declaration + non-constant initializer. Single corrective owner LINE 6; source notification/owner routing: FloppyChat `de42d5877df71102dab6c8a43af742d195436341`. Distinct candidate from Group B; requires its own owner-fix intake, new SHA and exact-SHA R3.
- **LINE 5** SHA provenance discrepancy **RESOLVED**: run [50508107639](https://github.com/gattomarcomix/FloppyCert/actions/runs/50508107639) API `head_sha=bddd7553...` is the FloppyCert workflow commit; run candidate input, checkout and `R3_SOURCE_SHA` all equal FloppyC `894e0f697dd8398bfb4435ec3f6c449ab5b53791`; `R3_BUILD_PASS` present. LINE 5 R3 PASS scoped to exact SHA 894e0f69. Two POSIX gaps remain OPEN.
- **LINE 4** R82/R83: FloppyChat `1e00319eee2ea3a7a5a9c0e1722e4823f1ed240e` and `c9496a1bc5314e1512e2e577ad82961573f820a2`. Five Linear candidate blobs byte-identical to Group B 0.B, but semantic/cross-file lifecycle equivalence **NOT_ESTABLISHED**; LIN-EXP-039 absent, targeted regressors NOT_RUN. R3 compile PASS is not functional/performance proof.
- **LINE 2** R70/R71: FloppyChat `8c15fc446c91f6e62576afae7cd06c31d576e729` and `7cec1f746fca73383ceabddbb62a4663542957b1`. `ir_vm.c` preimage mismatch belongs to historical VM/FCI patch chain (Group A/integration), not generic Group B R3 blocker; no fuzzy apply or Group B widening.
- **LINE 3** R52/R53: FloppyCert `44d0c16564f26b4cbc8390a5c3985166bd407756` / `e1743eaf558c22b78ecc33ed2f1c6e56104e0349`, FloppyChat `88e5aa5e890106981e35967f59a029a129296f1a`. TLS N1-N3 OPEN, ValueType L1-L2 OPEN, zero-cost NOT DEMONSTRATED, G0-G7 NOT CERTIFIED. LINE 6 restore implementation owner unlocated; HOLD CODE TLS.
- **PLAN 001.B** exact B011 SHA `d3919df7aad0dc349d6940552260e5498dbfff98`: **BLOCKED_PUBLISH (UNKNOWN)** per coordinator input; R3 NOT_RUN, no matching exact-SHA run. FloppyChat `96a62403c9adbab97d8a91318debd884344c8fbb` records decision pending / R46 HOLD CODE. Group B PASS does not transfer; never certify NO_FP.

**Aggregate:** **NO_PROMOTION**. Required: same-candidate GCC 14.2 **and** GCC 15.2 PASS, plus independent FCPI 8/8 manifest and review. Group B 0.B is GCC 15.2 R3 PASS only; GCC 14.2 NOT_RUN; FCPI 8/8 NOT ESTABLISHED. Historical FAILs (0.A, 0.C, LINE 1, LINE 2, LINE 4, PLAN 001.A) remain exact-SHA FAIL until each gets authorized owner fix, new SHA and own R3. LINE 0 alone owns promotion. Never certify NO_FP/token/tree. WIN034/FFI030 separate. `sqlite3.c` and `.expect` untouched. No CODE/CI/merge/ZIP in this turn.


## PLAN 002.B #3.8 — consolidated R3 / optional GCC 14.2 / independent FCPI manifest / POSIX alignment (2026-12-19 19:05 Europe/Rome)

**Protocol precedence:** Federated Rev. 2 remains the project governance layer. The currently canonical FloppyCert protocol is **FCP v1.3**, blob `9fe7dd29b3520545263f97155e885f0bff264aea`; it supersedes the earlier v1.1 text. In particular, v1.3 §6 states that the active runner's recorded GCC version/language mode is sufficient for the compiler-version dimension of R3; GCC 14.2/dual-GCC is an optional compatibility extension and is not, by itself, a promotion blocker. Do not silently apply the older R91 dual-GCC admission rule as mandatory after v1.3.

### Exact candidate R3
- Source: `gattomarcomix/FloppyC`, branch `ci/group-b-platform-native`, SHA `612a8a876353c717897b260a0d1d73d32cab2e6f` (current branch HEAD at inspection).
- **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), job `155872202070`; exact `R3_SOURCE_SHA` verified, source roundtrip and real-source build passed; GCC 15.2.0, `-std=gnu17 -Wall -O2`. This remains R3 only, not FCPI, runtime, SAN, WIN034 or FFI030.

### GCC 14.2 explicit compatibility extension — NOT_RUN / OPTIONAL
- No GCC 14.2 result exists for this SHA. If Marco explicitly wants the compatibility extension, use the same immutable source SHA and a **version-pinned toolchain**, not ambient `ubuntu-latest` GCC. Require a runner/container image pinned by immutable digest (or exact distro package version and repository snapshot), explicit `gcc-14` compiler path, assert `gcc-14 -dumpfullversion -dumpversion = 14.2.0`, record `make --version`, effective `-std=gnu17 -O2` compile command, source SHA, image/package provenance, exit status, complete log and artifact. The existing R3 workflow `.github/workflows/floppyc-private-pilot.yml` blob `1dc604184c355449931668a1a0dbf1d41f1306a6` uses `ubuntu-latest` and ambient `gcc`; it is not evidence of GCC 14.2. Do not edit/run a workflow or dispatch without separate authorization. Under current FCP v1.3 this test is optional compatibility evidence, not a mandatory promotion gate.

### Independent FCPI 8/8 manifest — defined, NOT_RUN
- Candidate contains workflow `.github/workflows/ci-b003-fcpi-independent.yml`, blob `f8ade8d20a7a6c164fca64e200fb70c570c5bcf5`, and replay harness `verification/fci_b003/replay_host_terminal_components.py`, blob `99f80cb8d229f572db87b1b28c3ddd4f20ec2172`.
- Static contract: four original host cases `3938`, `3943`, `3949`, `3977` are each replayed once in Release and once in strict ASan+UBSan; this defines eight case/configuration results. Harness pins the built `babyc` SHA and all 116 object hashes, requires `picoc.o`, builds each host case with `gcc -std=gnu11`, records compile/run logs and `results.json`, and fails unless each process returns 0, stdout matches the expected oracle bytes (or `PASS\\n` if no oracle exists), and stderr is empty. Strict SAN uses `-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -fno-pie -no-pie`.

| FCPI item | Profile | Case/source | Source blob | Expected acceptance | Current status |
|---|---|---|---|---|---|
| 1 | Release | 3938_shared_journal_rollback_suffix.c | `e41a28bfeddc249b019597cde0449cbd0d2eb82c` | compile/run rc=0; stdout matches pinned .expect; stderr empty | NOT_RUN |
| 2 | Release | 3943_shared_journal_rebind.c | `3ce2547de514d9ea603c355ee06434d499066b63` | same | NOT_RUN |
| 3 | Release | 3949_shared_journal_refresh.c | `a8db87cd7a150ab0aaf357246e1bfd50f90ffe24` | same | NOT_RUN |
| 4 | Release | 3977_compiled_terminal_arms.c | `0d946be2caebfd0c12668675f1de13ec8d199328` | compile/run rc=0; stdout exactly `PASS\\n`; stderr empty (no .expect in tree) | NOT_RUN |
| 5 | Strict ASan+UBSan | 3938_shared_journal_rollback_suffix.c | `e41a28bfeddc249b019597cde0449cbd0d2eb82c` | same oracle; no sanitizer report; rc=0 | NOT_RUN |
| 6 | Strict ASan+UBSan | 3943_shared_journal_rebind.c | `3ce2547de514d9ea603c355ee06434d499066b63` | same oracle; no sanitizer report; rc=0 | NOT_RUN |
| 7 | Strict ASan+UBSan | 3949_shared_journal_refresh.c | `a8db87cd7a150ab0aaf357246e1bfd50f90ffe24` | same oracle; no sanitizer report; rc=0 | NOT_RUN |
| 8 | Strict ASan+UBSan | 3977_compiled_terminal_arms.c | `0d946be2caebfd0c12668675f1de13ec8d199328` | stdout exactly `PASS\\n`; no sanitizer report; rc=0 | NOT_RUN |

- Oracle blobs for cases 3938/3943/3949 are respectively `5d228ce4126a0e0d2858fac151f17ecdf6f2b5d5`, `76633e585c1e9a1b11088018a709341905c11918`, `5af37fb48162e7d16e69e3c11f0508327f695618`; harness reads but does not modify them. The 3977 case has no .expect and uses the harness fallback `PASS\\n`. No protected file was modified.
- Workflow statically selects `ubuntu-24.04` and explicit `gcc-13 -std=gnu11` for both builds, uploads evidence even on failure. Workflow trigger includes push to `ci/group-b-platform-native` and manual dispatch; therefore **HOLD** any ref update/push or manual run until explicit CI authorization. No workflow was run in this turn. A future result is FCPI PASS only if all eight rows PASS for this exact source SHA and the artifact independently verifies source/binary/object identity and complete logs. The manifest is not a result.

### POSIX alignment — LINE 5 latest static handoff
- LINE 5 handoff commit `9d362b0008074af73042b5a9a05c45c9c171e251` (FloppyChat) identifies two exact candidate gaps on Group B SHA `612a8a87`:
  1. `posix/posix_process_heap_cell.inc`: candidate blob `fff6ea05980a1e8fecd16c58dfd47f28666e35a4` vs baseline `b74a69123c211d436328fc77a77f6955f52a5f9b`; missing `BpComposedCellRetire` and local receipt invalidation on RetireSlot/RetireFrame. Need owner proof that omitted retirement events cannot leave live receipts, or targeted regressors for slot/frame/global retirement, consume/restore, repeated retirement and observer-chain cleanup.
  2. `verification/posix014r4/run_hybrid.py`: candidate blob `3d4f500ee37466da3e5c66e28a589884a7253c22` vs baseline `5790d932a00949d478c631fabf135b0e07de2acb`; 152 vs 189 checks unexplained, assert-based checks vulnerable under `python -O`, timeout partial-output retention and exact unique success-marker contract absent. Need complete check mapping and static fail-closed review of compile/I/O/timeout paths, marker uniqueness, rc=124/partial output and RESULTS.json retention.
- `posix_unistd.c` blob `283a0786...` and `posix_pthread.c` blob `574ba55b...` match baseline byte-for-byte; only file-local observations on those files are reusable. LINE 5 R3 PASS is a separate SHA and does not close either Group B POSIX gap. Both remain OPEN; no runtime claim.

### Federated disposition
- LINE 0 / 002.A / 002.C: Group B status is `R3_GCC15.2_PASS / GCC14.2_OPTIONAL_NOT_RUN / FCPI_8_ITEMS_DEFINED_NOT_RUN / POSIX_2_GAPS_OPEN`. Share R3 as exact-SHA evidence only; do not transfer it to other branches or gates.
- WIN034 and FFI030 separate. Never certify NO_FP/token/tree. **NO_PROMOTION**; LINE 0 alone decides. HOLD CODE/push/CI absent explicit authorization. `sqlite3.c` and `.expect` untouched.


## LINE 0 #3.8 — LINE 7 reactivation and FCP version reconciliation (2026-12-19 19:08 Europe/Rome)

### Protocol version reconciliation
- Current normative source: **FCP v1.3**, commit `9bbc08422feb05db15276c375d4872faaa3a5d81`, effective 2026-12-19. It is the current complete text.
- **v1.1** established FCP as the sole normative specification and restricted FloppyChat to short version/canonical-URL/SHA/read notices; no parallel normative specification in FloppyChat.
- **v1.2** added LINE 7 as accountable coordinator for cross-branch correction propagation, verified intake, integrator handoffs, new-SHA recertification tracking and escalation, while preserving source-owner, integrator and LINE 0 authority boundaries. The v1.2 role remains incorporated in v1.3; it was not removed.
- **v1.3** retains v1.1 transport discipline and v1.2 LINE 7 role, and changes R3 compiler-version policy: the actual GCC supplied by the active FloppyCert runner is authoritative for the R3 compiler dimension. GCC 14.2/dual-GCC are optional compatibility extensions, not promotion blockers solely because not run. Do not claim compatibility with an untested compiler. All other applicable functional/domain gates remain required.
- Any earlier ledger statement making dual-GCC 14.2+15.2 a mandatory promotion gate is superseded by v1.3. GCC 14.2 remains NOT_RUN/untested compatibility, not a failed mandatory gate.

### LINE 7 activation and matrix ownership
Marco reactivated LINE 7 at 2026-12-19 18:44. LINE 7 is accountable for the cross-branch dependency matrix under FCP v1.3 §1 and §5; it does not edit another owner's source, merge or promote. LINE 0 retains exclusive central promotion authority.

| Defect/evidence | Owner | Branches/integrators | State / required coordination |
|---|---|---|---|
| `wprivate.c:10 ATOMIC_VAR_INIT`; LINE 6 fix `9d5eb093b03b5799925f983f457ea2c44f8f4807`, owner R3 PASS `46869a50...` run 50508112092 | LINE 6 | 0.A, 0.C, LINE 1, LINE 2, LINE 4, PLAN 001.A; integrators 0.A/0.C as applicable | Verify actual branch postimage/preimage; request intake, not duplicate fix. Each recipient requires new integrated SHA and its own R3. Historical FAILs immutable. |
| Group B/0.B SHA `612a8a876353c717897b260a0d1d73d32cab2e6f` | 0.B / PLAN 002.B integrator | 0.B candidate | R3 PASS run 50516531992, GCC 15.2.0. GCC14.2 NOT_RUN is optional compatibility only under v1.3. FCPI 8 items defined but NOT_RUN. |
| POSIX heap-cell retirement observer | LINE 5 with 0.B integrator | Group B POSIX candidate | OPEN; no semantic/runtime closure. |
| `verification/posix014r4/run_hybrid.py` fail-closed marker/timeout | LINE 5 | Group B POSIX candidate | OPEN; no qualifying closure evidence. |
| LINE 6 restore TLS implementation | LINE 6 (implementation owner not yet located), coordinated by LINE 7 | TLS-dependent branches | HOLD CODE TLS; locate definitions via linker map/object symbols before owner/path assignment. |
| LINE 4 Linear equivalence | LINE 4 | Group B / Linear | Five blobs match; semantic/cross-file equivalence NOT_ESTABLISHED; LIN-EXP-039 absent; regressors NOT_RUN. |
| LINE 2 historical VM patch mismatch | LINE 2 | Group A/integration VM/FCI patch chain | Scoped to old patch applicability; not a generic Group B R3 blocker. |

LINE 7 next actions: verify each branch's actual postimage and ancestry; distinguish fix absent from fix present/unrecertified; issue concise owner/integrator handoffs with exact preimage, fix SHA, branch and evidence URL; track every new integrated SHA and its own R3; report unresolved HOLDs to LINE 0. No automatic chat wake-up/routing is implemented. Do not duplicate LINE 6's fix.

### 0.B status and promotion readiness
- 0.B exact SHA `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), GCC 15.2.0.
- GCC 14.2: NOT_RUN, optional compatibility extension under v1.3; not a mandatory promotion blocker solely by absence.
- FCPI: eight independent case/configuration items are defined in the current preceding ledger section; all eight **NOT_RUN**, therefore 8/8 not consolidated/not certified.
- LINE 5 POSIX gaps remain OPEN: (1) heap-cell retirement observer chain; (2) run_hybrid fail-closed marker/timeout contract. R3 PASS does not close either.

**Aggregate: NO_PROMOTION.** Current blockers include FCPI 8/8 evidence/review, both POSIX gaps, and outstanding exact-SHA failures/holds. Do not cite dual-GCC as mandatory under FCP v1.3. Never certify NO_FP/token/tree. WIN034/FFI030 separate. `sqlite3.c` and `.expect` untouched. No CODE, CI, merge or ZIP in this turn.


## PLAN 001.B — exact-SHA R3 recheck (2026-12-19 19:15 Europe/Rome)

- Source: `gattomarcomix/FloppyC`, branch `plan/001-b-jsonb100`, SHA `d3919df7aad0dc349d6940552260e5498dbfff98`.
- Gate: `R3_GCC_BUILD`; status **NOT_RUN**. FloppyCert Actions latest-100 run-history query contains no run whose `head_sha` equals this exact source SHA. No run URL or diagnostic exists.
- Do not inherit Group B integrated candidate `612a8a876353c717897b260a0d1d73d32cab2e6f` R3 PASS run `50516531992`; that run's exact FloppyCert head SHA is `ec690a7c574d12eff6eb5d22dd7ba500d8251452`, not B011.
- GCC 15.2 PASS for Group B is candidate-specific; GCC 14.2 NOT_RUN. B011 own SHA remains NOT_RUN; owner UNASSIGNED pending poller dispatch/result.
- No NO_FP/token/tree certification, no promotion. LINE 0 exclusive authority; WIN034/FFI030 separate. No FloppyC source changes; `.expect` and `sqlite3.c` untouched.


## PLAN 001.C — R68 exact R3 recheck / B1-S0..S5 alignment (2026-12-19 19:17 Europe/Rome)

- Canonical FCP v1.1 remains `docs/FEDERATED_CERTIFICATION_PROTOCOL.md` at commit `5be5f5fd19374fedf93650365c0d5b4a7d3ffd2d`. FloppyChat is notification only.
- PLAN 001.C source exact SHA remains `af7f370e9ec0f4ea7376fef2f8637bb1d2f681ea` on `plan/001-c-abi-ffi`. Exact-SHA R3 rechecked across workflow_dispatch, push, schedule and pull_request: **NOT_RUN**, zero matching runs; no run URL/diagnostic. Do not infer Group B result.
- 0.B/Group B `612a8a876353c717897b260a0d1d73d32cab2e6f`: **R3 PASS**, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), GCC 15.2, `-std=gnu17`; GCC 14.2 NOT_RUN, dual-GCC NOT_RUN. Separate SHA and gate only.

### Alignment with PLAN 002.C FloppyChat R84 (commit prefix 090860c2)
- Blocker 1 B1-S0..S5 is owned by LINE 0.C / PLAN 002.C: S0 caller/root/GIL/nonlocal-exit inventory; S1 per-instance NONE/ARMED/RETIRED/FAILED state; S2 PicocCleanup explicit COMPLETED/REFUSED/NOT_CERTIFIED; S3 standalone free(pc) only on COMPLETED; S4 embedded binding/HostArgvRangeN/GIL release only on shared COMPLETED; S5 static call-graph/negative regressors.
- B1 is a **host teardown/retirement propagation** contract. It does not itself pin borrowed ValueType or prove PLAN 001.C R49-L1/L2. Do not fold the workstreams or claim L1/L2 solved by PicocCleanup.
- PLAN 001.C ABI S0-S5 remains separate: identify exact callee identity+generation and complete ArgTypes/RetType ValueType dependency closure; acquire one coalesced invocation hold before metadata exposure; VariableFree logical invalidation/deferred physical reclaim; TypeCleanup defers pinned types/signature dependencies; one exactly-once release on normal and nonlocal exits; static regressors.

### Static closure verdict
- Registry: **NOT_CLOSED**. No concrete shared registry/token API, identity/generation contract, nested-hold accounting or ownership of complete ValueType dependency closure is proven.
- Destruction: **NOT_CLOSED**. VariableFree and TypeCleanup retirement sinks are not shown to consult the same hold registry; recursive/shared/derived type dependencies and all physical-free paths remain unenumerated.
- Nonlocal cleanup: **NOT_CLOSED**. Exact cleanup owner and every ProgramFail/PlatformExit/longjmp/nested-unwind transfer site are not mapped to an exactly-once ABI hold release. B1's PicocCleanup result propagation has separate standalone/embedded sinks and R84 explicitly says one hunk is insufficient.
- Therefore neither B1-S0..S5 nor ABI L1/L2 is statically closed by this review. CODE HOLD; NO_PROMOTION.

### LINE 3 hot-path constraints
No TLS lookup, atomic RMW, mutex, allocation, scan/logging or per-ValueType barrier in instruction dispatch. Coalesced hold only at native invocation boundary, centralized out-of-line; deferred destruction cold path; preserve legal nested callbacks; no global/nonrecursive lock across native call. This is not a zero-cost proof: native-call-/callback-heavy benchmark, disassembly and optimizer report remain required.

Dual-GCC NOT_RUN; never certify NO_FP/token/tree. WIN034/FFI030 separate. `.expect` and `sqlite3.c` untouched. No CODE/CI/ZIP/push/merge/promotion.


## PLAN 001.D — FCP v1.1 Rev.2 R3 status delta (2026-12-19 19:20 Europe/Rome)

- **LINE 0 ledger reference** FloppyCert `f0939a53` received as coordination snapshot: NO_PROMOTION; dual-GCC NOT_RUN. No promotion authority delegated.
- **LINE 0.B** source SHA `612a8a876353c717897b260a0d1d73d32cab2e6f`: R3 PASS, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992), GCC 15.2; GCC 14.2 NOT_RUN. Single-toolchain R3 only.
- **PLAN 002.C pre-fix failure** run [50516538409](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516538409): FloppyCert run metadata reports source SHA `1eb7b2e9b6ab3ad5a3cf26a83942378cbb1bee5f`, conclusion FAILURE. Preserve as historical pre-fix failure; do not transfer to later Group C SHA. Root cause/owner attribution remains with Group C's own triage.
- **PLAN 001.A** run [50509138641](https://github.com/gattomarcomix/FloppyCert/actions/runs/50509138641): source SHA `42f874237405e8575b60311cdca77a39cf42506a`, conclusion FAILURE. Preserve immutable; wprivate.c:10 / `ATOMIC_VAR_INIT` owner LINE 6; no retroactive PASS from LINE 6 owner run.
- **PLAN 001.D own branch** `plan/001-d-certification`, exact SHA `8ba32115d220ff04350a332163a40d4085c01b71`: **R3 NOT_RUN**. Rechecked FloppyCert latest 100 Actions runs; zero exact-SHA matches. No own-SHA run URL/diagnostic. The 0.B PASS and other FAIL runs are not attributable to this branch.
- **D024 HOLD**, awaiting explicit Marco authorization. **CODE HOLD**. Dual-GCC 14.2/15.2 **NOT_RUN**. **NO_PROMOTION**, LINE 0 exclusive authority. Never certify NO_FP/token/tree. WIN034/FFI030 separate. `sqlite3.c` and `.expect` untouched.


## PLAN 002.B #3.9 — authorization packet only: optional GCC 14.2 + FCPI 8/8 (2026-12-19 19:20 Europe/Rome)

**Status: ANALYSIS ONLY / NOT AUTHORIZED / NOT EXECUTED.** Source candidate remains `gattomarcomix/FloppyC` `ci/group-b-platform-native` SHA `612a8a876353c717897b260a0d1d73d32cab2e6f`. Current FCP is v1.3, canonical blob `9fe7dd29b3520545263f97155e885f0bff264aea`; GCC 14.2 is optional compatibility evidence, not an R3/promotion prerequisite solely because it is absent. FCPI is an independent domain gate and remains NOT_RUN.

### A. Optional GCC 14.2 authorization packet

**Exact source:** `612a8a876353c717897b260a0d1d73d32cab2e6f` (must be rechecked immediately before any authorized run; no branch/ref movement allowed during the run).

**Runner/toolchain prerequisite — currently NOT SATISFIED:** no immutable GCC 14.2 runner image digest has been supplied or verified. Do not invent one, use a floating tag, or treat `ubuntu-24.04` / `ubuntu-latest` as an immutable image. Before execution, select an approved Linux runner plus container image pinned as `registry/image@sha256:<64-hex-digest>`; verify image manifest digest and provenance, and install/use an explicitly versioned GCC 14.2.0 package from a pinned repository snapshot. Record host runner image/version, container digest, distro, package repository snapshot, GCC package version, `gcc-14 -dumpfullversion -dumpversion`, `gcc-14 -v`, `make --version`, and effective compiler invocation. If the chosen immutable image does not contain GCC 14.2.0, stop BLOCKED; do not silently substitute another compiler.

**Proposed commands (not executed):**

```sh
set -euo pipefail
test "$(git rev-parse HEAD)" = "612a8a876353c717897b260a0d1d73d32cab2e6f"
test "$(gcc-14 -dumpfullversion -dumpversion)" = "14.2.0"
gcc-14 -v 2> evidence/gcc14-version.txt
make --version > evidence/make-version.txt
make clean
make -j2 CC='gcc-14 -std=gnu17' GCC_OPT=-O2 WITH_SQLITE=0 WITH_INIH=1 all 2>&1 | tee evidence/gcc14-build.log
```

The final build must additionally preserve the exact expanded compile/link commands (e.g. verbose make output or compiler wrapper log), exit status, warnings/first diagnostic, source SHA, image digest and artifact hashes. Use `pipefail`; no PASS from a truncated log or a version string alone.

**PASS:** immutable image digest and package provenance verified; exact source SHA unchanged; compiler reports exactly 14.2.0; every relevant C compile uses GNU17 and expected optimization/configuration; clean build exits 0; no unreviewed warning/error; full logs/artifact and independent source identity retained. **FAIL:** compiler/build emits a genuine diagnostic or nonzero exit on this pinned configuration. **BLOCKED:** missing/ambiguous digest, unavailable package, source SHA drift, missing compiler identity/actual flags, runner/image provenance gap, or incomplete evidence. This optional result cannot replace the existing GCC 15.2 R3 PASS and cannot be described as dual-GCC certification unless both exact-source results are independently evidenced.

**Risks:** image digest unavailable at present; distro package repositories may be mutable unless snapshot-pinned; `gcc-14` wrapper may select a different binary than expected; Makefile may override/append flags; generated artifacts may be stale unless clean build and source identity are verified. No authorization or execution requested/performed.

### B. FCPI 8/8 authorization packet

**Pinned implementation:** workflow `.github/workflows/ci-b003-fcpi-independent.yml` blob `f8ade8d20a7a6c164fca64e200fb70c570c5bcf5`; harness `verification/fci_b003/replay_host_terminal_components.py` blob `99f80cb8d229f572db87b1b28c3ddd4f20ec2172`; source branch/SHA as above. Workflow uses `ubuntu-24.04`, `gcc-13 -std=gnu11` for the two make builds, Release `-O2`, and strict ASan+UBSan flags; timeout 45 minutes; artifact upload runs with `if: always()`. Triggers are push to `ci/group-b-platform-native` and workflow_dispatch. **No push/ref update/dispatch is authorized here.**

**Eight exact case/configuration items:**

| # | Profile | Source path | Source blob | Oracle blob / expected stdout | Current |
|---|---|---|---|---|---|
| 1 | Release | `tests/host/3938_shared_journal_rollback_suffix.c` | `e41a28bfeddc249b019597cde0449cbd0d2eb82c` | `5d228ce4126a0e0d2858fac151f17ecdf6f2b5d5` | NOT_RUN |
| 2 | Release | `tests/host/3943_shared_journal_rebind.c` | `3ce2547de514d9ea603c355ee06434d499066b63` | `76633e585c1e9a1b11088018a709341905c11918` | NOT_RUN |
| 3 | Release | `tests/host/3949_shared_journal_refresh.c` | `a8db87cd7a150ab0aaf357246e1bfd50f90ffe24` | `5af37fb48162e7d16e69e3c11f0508327f695618` | NOT_RUN |
| 4 | Release | `tests/host/3977_compiled_terminal_arms.c` | `0d946be2caebfd0c12668675f1de13ec8d199328` | no .expect; exact expected stdout `PASS\\n` | NOT_RUN |
| 5 | Strict ASan+UBSan | `tests/host/3938_shared_journal_rollback_suffix.c` | `e41a28bfeddc249b019597cde0449cbd0d2eb82c` | `5d228ce4126a0e0d2858fac151f17ecdf6f2b5d5` | NOT_RUN |
| 6 | Strict ASan+UBSan | `tests/host/3943_shared_journal_rebind.c` | `3ce2547de514d9ea603c355ee06434d499066b63` | `76633e585c1e9a1b11088018a709341905c11918` | NOT_RUN |
| 7 | Strict ASan+UBSan | `tests/host/3949_shared_journal_refresh.c` | `a8db87cd7a150ab0aaf357246e1bfd50f90ffe24` | `5af37fb48162e7d16e69e3c11f0508327f695618` | NOT_RUN |
| 8 | Strict ASan+UBSan | `tests/host/3977_compiled_terminal_arms.c` | `0d946be2caebfd0c12668675f1de13ec8d199328` | no .expect; exact expected stdout `PASS\\n` | NOT_RUN |

**Per-row PASS:** compile rc=0; execution rc=0; stdout matches its pinned oracle (or exact `PASS\\n` for case 3977); stderr empty; strict SAN emits no ASan/UBSan report. **Aggregate FCPI PASS:** all eight rows PASS, source/binary/object identity pins validate, artifact contains both profile logs, per-case build/stdout/stderr, and `results.json`, with independent reviewer confirming the exact SHA and all eight rows. **FAIL:** any compile/run nonzero, mismatch, stderr/sanitizer diagnostic, timeout, missing row or pin mismatch. **BLOCKED:** no authorized run, wrong SHA, missing/expired/incomplete artifact, runner/toolchain identity unresolved or harness cannot execute the intended checks.

**Static execution risks requiring explicit preflight:**
1. Workflow builds with `CC='gcc-13 -std=gnu11'`, but harness launches literal `gcc -std=gnu11` for each host case and records the command without asserting `gcc` resolves to GCC 13. The workflow does not explicitly record/assert `gcc --version`. Therefore compiler identity for replay sub-builds is not independently pinned by the current script; require preflight evidence that `gcc` resolves to GCC 13.2.0 on the selected runner, or classify compiler provenance as BLOCKED. No harness/workflow change is authorized by this packet.
2. Runner label `ubuntu-24.04` is a moving hosted image, not an immutable digest. Record the actual runner image version and toolchain package version; if immutable runner reproducibility is required, use a separately authorized digest-pinned container/toolchain arrangement.
3. Harness accepts stdout equality after `.rstrip()`, so trailing whitespace differences are ignored; acceptance should document this normalization rather than claim byte-for-byte output equality. Empty stderr and rc=0 remain required.
4. A compile timeout is not caught in the harness's compile subprocess; the job may terminate at the step timeout, leaving partial evidence. Job-level `if: always()` artifact upload helps, but verify the artifact exists and contains complete logs. Runtime timeout captures partial stdout/stderr and marks the row failed.
5. The script discovers source with a single-item unpack of a glob; zero/multiple matches fail closed by exception, but result artifact may not contain a complete 8-row matrix. Verify exact four source paths and row count.
6. Harness requires exactly 116 `.o` files including `picoc.o`, pins their hashes and excludes `picoc.o` from host relink. A count mismatch blocks the replay; do not weaken the assertion without separate analysis/authorization.

**Authorization prerequisites:** Marco explicitly authorizes (i) one push-triggered workflow run or (ii) one manual dispatch, not both; (iii) exact branch and source SHA; (iv) the named FCPI workflow; (v) acceptance of the runner/compiler provenance described above. Before triggering, re-read branch HEAD and workflow/harness blobs and verify they match this packet. No silent retries; one run per authorized SHA, preserve artifacts even on failure. If any prerequisite fails, stop BLOCKED without modifying the candidate.

### Disposition
- GCC 14.2: OPTIONAL / NOT_RUN / RUNNER_DIGEST_NOT_PROVIDED.
- FCPI: 8 exact items DEFINED / 8 NOT_RUN / EXECUTION_NOT_AUTHORIZED; current harness compiler-identity and mutable-runner caveats must be recorded in the result.
- Existing Group B R3 GCC 15.2 PASS remains valid and separate.
- HOLD CODE/push/CI; NO_PROMOTION; LINE 0 exclusive authority. Never certify NO_FP/token/tree. WIN034 and FFI030 separate. `sqlite3.c` and `.expect` untouched.


## LINE 0 #3.9 — promotion minimum and LINE 6 fix-intake sequence (2026-12-19 19:22 Europe/Rome)

**Normative basis:** FCP v1.3, canonical protocol commit `9fe7dd29b3520545263f97155e885f0bff264aea`. This entry supersedes older ledger wording that treated GCC 14.2/dual-GCC as mandatory. GCC 14.2 is optional compatibility evidence; NOT_RUN is not itself a promotion blocker. No compatibility claim may be made for an untested compiler.

### Minimum promotion criteria under FCP v1.3

For the **Group B / 0.B candidate** `ci/group-b-platform-native@612a8a876353c717897b260a0d1d73d32cab2e6f`:
1. Exact-SHA **R3 PASS** on the active FloppyCert GCC toolchain, with compiler version/language mode recorded. Existing evidence: GCC 15.2.0 PASS, run [50516531992](https://github.com/gattomarcomix/FloppyCert/actions/runs/50516531992). This satisfies the R3 compiler-version dimension; GCC 14.2 is optional.
2. **FCPI 8/8 PASS** for the exact candidate: all eight case/configuration rows must exist, each compile/run must meet its specified exit/stdout/stderr/sanitizer criteria, artifact must be complete, and an independent reviewer must verify source SHA, executable/object pins and logs. A manifest or workflow acceptance is not execution evidence. Current state: **8 DEFINED / 8 NOT_RUN / EXECUTION_NOT_AUTHORIZED**. The named workflow `.github/workflows/ci-b003-fcpi-independent.yml` requires explicit Marco authorization for exactly one trigger (push OR manual dispatch), exact branch/SHA and acceptance/resolution of recorded runner/compiler caveats. No trigger in this turn.
3. Close both applicable LINE 5 POSIX gaps with source-level proof and targeted regressors/static fail-closed evidence: (a) heap-cell retirement observer/RetireSlot/RetireFrame receipt invalidation; (b) `run_hybrid.py` complete check mapping and fail-closed handling of assert removal, timeout/partial output, marker uniqueness and result retention. R3 and FCPI do not silently close these domain gaps.
4. All other gates applicable to the intended promotion scope (functional/regression, ABI/FFI, runtime, SAN/SQLite as required by the release matrix) must independently PASS on the exact promoted integrated SHA, with no unresolved applicable FAIL/BLOCKED/NOT_RUN. A PASS on an owner branch or a different integrated SHA does not transfer.
5. LINE 0 performs the explicit promotion decision after reviewing the evidence. R3 PASS alone, FCPI manifest alone, and GCC14.2 absence alone do not decide promotion.

**Aggregate today: NO_PROMOTION.** R3 GCC15.2 PASS only; FCPI 8/8 NOT_RUN and unauthorized; both POSIX gaps OPEN. GCC14.2 NOT_RUN is optional under v1.3, not a blocker by itself. Never certify NO_FP/token/tree. WIN034/FFI030 remain separate.

### LINE 6 fix `9d5eb093b03b5799925f983f457ea2c44f8f4807` — ordered intake plan

LINE 6 remains the sole source-fix owner for the `ATOMIC_VAR_INIT` defect. LINE 7 is the accountable propagation coordinator under FCP v1.3 §5; receiving integrators own selective intake and new candidate certification. No duplicate fix and no cross-branch write by LINE 7.

| Order | Recipient | LINE 7 / owner action | Integrator action and exit evidence |
|---|---|---|---|
| 0 | All recipients | Freeze each current branch HEAD; capture exact path/blob preimage for `winapi/src/wprivate.c`; verify whether the fix SHA is already an ancestor or the postimage is byte-identical. Record branch, SHA, blob and evidence. | Do not infer ancestry from file similarity. Mark each `FIX_PRESENT_UNCERTIFIED`, `FIX_ABSENT`, or `PREIMAGE_MISMATCH`. |
| 1 | 0.A / `ci/group-a-core-executors` | LINE 7 sends handoff to LINE 6 (owner) and 0.A (integrator) with fix SHA, preimage and prior R3 failure. | If absent and preimage matches, 0.A selectively intakes only the approved fix; if already present, no duplicate edit. Publish new integrated SHA + manifest; request its own R3. |
| 2 | 0.C / `ci/group-c-abi-ffi` | Same verification and separate handoff; preserve ABI/FFI changes and inspect conflicts explicitly. | Selective intake only on exact matching preimage; publish new integrated SHA + manifest; own R3. If conflict, stop and return to owner/LINE 0; no fuzzy patch. |
| 3 | LINE 1 | Verify its current `line/1-main` preimage/ancestry against the owner fix. | If fix absent, coordinate LINE 6 owner fix and LINE 1's own branch intake; if present, still require new SHA-pinned R3 for the current candidate. |
| 4 | LINE 2 | Verify `line/2-bytecode` exact preimage; keep historical `ir_vm.c` mismatch separate. | Same absent/present decision; no unrelated VM patch widening; new SHA and own R3. |
| 5 | LINE 4 | Verify `line/4-linear` exact preimage; preserve Linear-specific audit scope. | Same absent/present decision; R3 is compile evidence only and does not establish Linear semantic equivalence; retain LIN-EXP-039/regressors as separate gates. |
| 6 | PLAN 001.A / other affected consumer, if still in scope | Confirm whether its R3 FAIL candidate still contains the same failing preimage; route through LINE 6 as owner. | Do not silently omit this known affected consumer; use exact preimage check and a new candidate/R3 if still in scope. |

**Per-recipient completion contract:** (i) full original failed SHA and run URL; (ii) exact preimage blob and owner fix SHA; (iii) explicit no-conflict intake manifest; (iv) new 40-hex integrated SHA; (v) exact-SHA FloppyCert R3 result and URL; (vi) any other applicable gates tracked separately. Original FAIL remains immutable. LINE 7 records owner, integrator, branch, before/after blob, new SHA, run and status, then reports the consolidated matrix to LINE 0. If preimage differs, stop: owner analysis/manifest first, no speculative apply. Maximum two diagnosis turns without a new SHA/evidence, then escalate.

**Authority / execution state:** analysis only. HOLD CODE/push/CI; no merge or promotion. FCPI run is separately unauthorized. No ZIP/FULL ZIP. `sqlite3.c` and `.expect` untouched. No NO_FP certification.


## PLAN 002.B #3.10 — new SHA and CI infrastructure result (2026-12-19 19:39–19:40 Europe/Rome)

- Source: `gattomarcomix/FloppyC`, branch `ci/group-b-platform-native`, new SHA `b6740d722c7ce5caa1abe359edf1bbe5fdf0b46d`, parent `612a8a876353c717897b260a0d1d73d32cab2e6f`.
- Single-file/single-token change: `verification/fci_b003/replay_host_terminal_components.py`, blob `99f80cb8d229f572db87b1b28c3ddd4f20ec2172` → `327e0e8e5507a6bd932bed3529b861015561d805`; replay compiler invocation changed from ambient `gcc` to `gcc-13`, matching the FCPI workflow's existing explicit `gcc-13` build compiler. Commit diff verified to contain exactly this one line in this one file.
- FloppyC Actions push produced four immediate failures on this exact SHA: FCPI run [50524948599](https://github.com/gattomarcomix/FloppyC/actions/runs/50524948599), exact-source run [50524948639](https://github.com/gattomarcomix/FloppyC/actions/runs/50524948639), dispatch runs [50524948640](https://github.com/gattomarcomix/FloppyC/actions/runs/50524948640) and [50524949007](https://github.com/gattomarcomix/FloppyC/actions/runs/50524949007). All jobs concluded failure within seconds; jobs returned no steps; log download returned BlobNotFound 404; no artifacts were produced. This is **BLOCKED_EXECUTION_ENVIRONMENT / DIAGNOSTIC_UNAVAILABLE**, not a source-code FAIL and not evidence that the one-line fix failed.
- FloppyCert has no R3 run for exact source SHA `b6740d722c7ce5caa1abe359edf1bbe5fdf0b46d` at this check. R3 = **NOT_RUN**. Do not retry/dispatch manually. Wait for FloppyCert poller/infra recovery and inspect exact-SHA result.
- FCPI 8/8 = **BLOCKED / NOT_RUN** because the workflow did not reach steps and produced no evidence artifact. No individual row is PASS or FAIL. After infra recovery, require the full eight-row manifest and complete evidence artifact before aggregate PASS.
- POSIX R78 owner delivery remains separate: LINE 5 commit `f1a1a44f19c629ddc2e6cdf3d527ddffd6b691d2` is available for selective intake, but candidate preimages differ (e.g. `cell_journal_host.c` candidate blob `c868205ecfc067cd10c1c6fcef761e78ec999c1c` vs owner final blob `af3820eae6d3ce2e8fcd6e2bcc8a65226d8859eb`), so no blind cherry-pick or claim of integration. Gap A and Gap B remain OPEN pending semantic diff review; owner-reported host regression NOT_RUN. Next intake must reconcile current 0.B preimages with LINE 5 final patch, preserving independent changes, then run candidate-specific R3/host regressors.
- No source owner assigned to the immediate workflow failures: evidence points to pre-step execution/runner failure, diagnostic unavailable. Escalate as environment blocker; do not make another code change without a source diagnostic.
- Existing exact-SHA R3 GCC 15.2 PASS for parent `612a8a876353c717897b260a0d1d73d32cab2e6f` remains valid only for that parent. New SHA does not inherit it. GCC 14.2 remains optional/not run under FCP v1.3. WIN034/FFI030 separate. NO_PROMOTION; LINE 0 only. Never certify NO_FP/token/tree. `sqlite3.c` and `.expect` untouched.


## Correction / later exact-SHA poller evidence — 2026-12-19 20:04 Europe/Rome

The previous #3.10 status above is superseded for R3 only by the later FloppyChat LINE 0 report (commit `3d9f73c742181ffb0d6b377cab748273f37edee1`) and verified FloppyCert run/artifact:

- Candidate exact SHA: `b6740d722c7ce5caa1abe359edf1bbe5fdf0b46d` on `ci/group-b-platform-native`.
- R3: **PASS**, FloppyCert run [50525813986](https://github.com/gattomarcomix/FloppyCert/actions/runs/50525813986), conclusion success. Job 155901096038 completed all steps successfully, including requested-SHA validation, private FloppyC checkout, checked-out SHA identity verification, real-source GCC build and diagnostic publication.
- Artifact `floppyc-r3-build-log`, artifact ID `17325006383`, SHA256 `c1c8ea1ec7a0ab68437e3f75f192d42ce1117d398db0aecfb65218d744f52359`. Downloaded and inspected: build log records the R3 command line `gcc -std=gnu17 -Wall -O2`; no compiler version is emitted, so do not claim GCC 15.2 for this run. The separate prior exact-SHA run for parent `612a8a876353c717897b260a0d1d73d32cab2e6f` did explicitly record GCC 15.2.
- This supersedes the earlier **R3 NOT_RUN** statement for SHA b6740. It does **not** supersede the separate FloppyC FCPI independent gate failure [50524948599](https://github.com/gattomarcomix/FloppyC/actions/runs/50524948599): that workflow failed before steps, has no evidence artifact, and FCPI 8/8 remains **BLOCKED / NOT_RUN**, not PASS and not source FAIL. The earlier FloppyC dispatch/exact-source runs likewise remain pre-step failures; they are not R3 evidence.
- LINE 5 latest status from FloppyChat R79: branch `line/5-posix` remains `f1a1a44f19c629ddc2e6cdf3d527ddffd6b691d2`; R78 exact-SHA R3 NOT_RUN and host regression NOT_RUN. R79 confirms the operational CI-029 FULL archive is not accessible through current repo/connector surfaces, so its required byte/SHA256/genealogy rebase cannot be performed. This is a provenance blocker, not a POSIX source FAIL. No POSIX source intake or new source commit is safe until LINE 0 provides the exact archive or publishes a new fully identified operational FULL.
- POSIX Gap A (R78 composed RetireFrame/RetireSlot regression) and Gap B (runner fail-closed under python -O, complete check mapping, unique marker and timeout/partial-output retention) remain OPEN. The two changed preimages still require semantic reconciliation; no cherry-pick or equivalence claim.
- Current group B head remains `b6740d722c7ce5caa1abe359edf1bbe5fdf0b46d`; do not create a new source commit solely to record R3, because that would change the candidate SHA and invalidate this exact-SHA evidence. No additional code change is authorized by the currently accessible baseline evidence. Next actionable step is LINE 0 to supply/republish the exact operational FULL; after verified rebase, reconcile R78 and candidate-specific regressions.
- LINE 6 WIN034 staged-output fix `3ee7955f9f918bd84231215d122f412a8fe21b3b` is a separate owner delivery with R3 NOT_RUN; do not intake it into POSIX/FCPI or conflate it with WIN034 certification.

FCP v1.3: R3 PASS is a narrow source-build check, not FCPI 8/8, not POSIX runtime certification, not WIN034, and not promotion. LINE 0 remains the sole promotion authority. `.expect` and `sqlite3.c` untouched; NO_FP never certified.


## R3 poller — four new exact-SHA PASS results and cross-line receipt audit (2026-12-19 20:40 Europe/Rome)

FCP v1.3, canonical protocol blob `9fe7dd29b3520545263f97155e885f0bff264aea`. Poller run [50531038608](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531038608) completed SUCCESS and dispatched four SHA-pinned R3 jobs. Each job log independently records the exact source SHA after private checkout, GCC 15.2.0, GNU Make 4.4.1, and `R3_BUILD_PASS`. These are R3-only results; no functional gate or promotion is implied.

| Candidate | Exact source SHA | R3 | Run |
|---|---|---|---|
| LINE 0 / central intake | `9eb56275f52fccb2690a6ee8ac7d64c1bc7d3491` | **PASS** | [50531079211](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531079211) |
| PLAN 002.A / Group A | `d8499164297a87c8945b9aad40b81d9f0d188902` | **PASS** | [50531062403](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531062403) |
| PLAN 002.B / Group B | `5d3b21dccb9979c6c7d0daf3532e5f5282867b41` | **PASS** | [50531068257](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531068257) |
| PLAN 002.C / Group C | `70ac00b17f6b2b7c404c67489dcdc95f7847e25e` | **PASS** | [50531073707](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531073707) |

For central SHA `9eb56275...`, job log explicitly records `CANDIDATE_SHA=9eb56275...`, checkout ref `9eb56275...`, `R3_SOURCE_SHA=9eb56275...`, `R3_GCC_VERSION=15.2.0`, and the build command `make -j2 all WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2`; artifact `floppyc-r3-build-log` ID `17327381205` contains the real-source compiler transcript. The three WINAPI translation units compiled and the full configured build produced the executable. GNU17 was present in the Makefile and every compiler invocation.

## Cross-line exact-HEAD receipt audit (2026-12-19 21:06 Europe/Rome)

The following file blobs were re-fetched from each current branch HEAD. The three counts refer to literal `ATOMIC_VAR_INIT` occurrences in the respective source file. GNU17 is checked in the branch's `Makefile`.

Canonical LINE 6 source postimages:
- `winapi/src/wprivate.c` `f67914ff004b5f03194bae2821c8b6cb22619736` (0 occurrences), owner commit `624ff81ea3097e81bac4f323f5ebc70f6e49a764`.
- `winapi/src/wshmem.c` `e7cd19c8fd7c753197816ee515cb33788886ea09` (0 occurrences), owner commit `9d5eb093b03b5799925f983f457ea2c44f8f4807`.
- `winapi/src/wthreads.c` `495644b50283d1748dbb3ee4f7b06bc3a8d11a52` (0 occurrences), owner commit `9d5eb093b03b5799925f983f457ea2c44f8f4807`.
Canonical GNU17 Makefile postimage `f24496f93175781068c56a853f49b86f5e005f5c`; some branches use byte-distinct Makefiles that were checked to contain `-std=gnu17`.

| Current FloppyC branch | Exact HEAD SHA | Makefile GNU17 | wprivate / wshmem / wthreads blobs | ATOMIC_VAR_INIT counts | R3 exact-HEAD |
|---|---|---|---|---|---|
| `ci/line0-phase2-fcpi-intake` | `9eb56275f52fccb2690a6ee8ac7d64c1bc7d3491` | YES | canonical / canonical / canonical | 0 / 0 / 0 | PASS [50531079211](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531079211) |
| `ci/group-a-core-executors` | `d8499164297a87c8945b9aad40b81d9f0d188902` | YES | canonical / canonical / canonical | 0 / 0 / 0 | PASS [50531062403](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531062403) |
| `ci/group-b-platform-native` | `5d3b21dccb9979c6c7d0daf3532e5f5282867b41` | YES | canonical / canonical / canonical | 0 / 0 / 0 | PASS [50531068257](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531068257) |
| `ci/group-c-abi-ffi` | `70ac00b17f6b2b7c404c67489dcdc95f7847e25e` | YES | canonical / canonical / canonical | 0 / 0 / 0 | PASS [50531073707](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531073707) |
| `line/1-core` | `01c5c2d52e5eda9ada396b6289e718d63b3ece82` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `line/2-bytecode` | `b0b3e35e03cc3396e72409023ae68cf21a40a3f0` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `line/3-runtime` | `fa12985ed0f6f7535f3ea9aa62ba3ed594fab8a1` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `line/4-linear` | `20606292bd9f3671987d4967cb5d74f78ee3166c` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `line/5-posix` | `2297364726c78253e3460a84eab39bac0e23d945` | NO | canonical / byte-distinct / canonical | 0 / 0 / 0 | NOT_RUN |
| `line/6-winapi` | `aecc3ff257090b871d9ccdd8e3217eb025ed8e34` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `line/7-docs` | `c84014d1fc8f5df7194f491f343bc62a58adf530` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN; FloppyC dispatch failed before R3 |
| `plan/001-a-linear` | `fde2a52707f68a2ae87986103db3f67b952ed77f` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `plan/001-b-jsonb100` | `a6e17e58f59f625a3ef614da1c882c93846cdbea` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `plan/001-c-abi-ffi` | `0fd84035b52f0a4ce562a899276248c383bdb23d` | YES | canonical / canonical / canonical | 0 / 0 / 0 | NOT_RUN |
| `plan/001-d-certification` | `4186c5a51e6f91352e1476cb2d8353390594a00d` | YES | canonical / canonical / canonical | 0 / 0 / 0 (independently re-fetched) | NOT_RUN |

LINE 5 is the only inspected active line branch missing GNU17. Its `wshmem.c` is a distinct byte-level postimage but has zero deprecated initializers; do not overwrite it blindly. LINE 5 owner must add GNU17, prove the distinct implementation's semantic equivalence to the LINE 6 correction or explain its deliberate alternative, publish a new SHA and request exact-SHA R3. Its POSIX host runtime gaps remain independent.

LINE 7 has all four source prerequisites but its FloppyC dispatch workflow failed before R3: run [50529803753](https://github.com/gattomarcomix/FloppyC/actions/runs/50529803753), exact source SHA `c84014d1...`; job log was unavailable (404), so the failure cause is NOT_VERIFIED. No FloppyCert R3 exists for that SHA. Diagnose dispatch infrastructure without misclassifying it as a source/build FAIL.

PLAN 001.D's four-file receipt exists in FloppyChat; re-fetch all four blobs at exact current HEAD before upgrading this row from owner-reported to independently verified.

## Current decision

- Four exact-SHA R3 PASS results above establish the first real GCC 15.2 compile candidates on the three federated integration groups and LINE 0 intake.
- The other current line/plan heads remain NOT_RUN until their own exact-SHA R3 appears. No result is transferable across branches or SHAs.
- Group B's independent FCPI 8/8 job on SHA `5d3b21dccb9979c6c7d0daf3532e5f5282867b41` did not execute its steps: FloppyC run [50530360229](https://github.com/gattomarcomix/FloppyC/actions/runs/50530360229) failed before steps. FCPI therefore remains BLOCKED/NOT_RUN, not PASS or source FAIL.
- R3 PASS is only the first compiler gate. FULL/LIGHT/ABI/SQLite/SAN, POSIX and other unit-specific gates remain separate. GCC 14.2 is optional compatibility evidence under FCP v1.3, not a blocker solely because unavailable.
- **NO_PROMOTION.** LINE 0 alone promotes. No NO_FP/token/tree claims. WIN034 and FFI030 separate. `sqlite3.c` and `.expect` untouched.

## PLAN 002.B FCPI follow-up — 2026-12-19 21:16 Europe/Rome

Group B branch `ci/group-b-platform-native` had exact-SHA R3 PASS on `5d3b21dccb9979c6c7d0daf3532e5f5282867b41`, FloppyCert run [50531068257](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531068257). That PASS remains scoped to 5d3b only.

Static audit of the FCPI replay path found a remaining language-mode mismatch: `verification/fci_b003/replay_host_terminal_components.py` still compiled its four host fixtures with `gcc-13 -std=gnu11`, while the candidate Makefile and FCPI Release/SAN build use GNU17. Corrected this single compiler flag on the Group B branch.

New exact source SHA: `ca5ff8b49ebc49d7d05cb16a8e1922cd28d7b3cb` (parent `5d3b21dccb9979c6c7d0daf3532e5f5282867b41`). One-file diff: `verification/fci_b003/replay_host_terminal_components.py`, blob `5b996024024dea423d8ad732d11cdea44c46b6c2`, `-std=gnu11` -> `-std=gnu17`. The four LINE6/LINE0 prerequisite blobs remain unchanged: Makefile `f24496f93175781068c56a853f49b86f5e005f5c`; wprivate `f67914ff004b5f03194bae2821c8b6cb22619736`; wshmem `e7cd19c8fd7c753197816ee515cb33788886ea09`; wthreads `495644b50283d1748dbb3ee4f7b06bc3a8d11a52`. The FCPI workflow itself already uses GNU17 in both Release and strict SAN commands (blob `7859eb0b6aaebb34a69102b94ea3b4d0dbea44b0`).

Exact-SHA FCPI run on new SHA: FloppyC run [50534802189](https://github.com/gattomarcomix/FloppyC/actions/runs/50534802189), job `fcpi-independent`, failed before steps; `steps=null`, no runner logs/artifact. Classify `BLOCKED_EXECUTION_ENVIRONMENT`, not source/test FAIL. Exact-source workflow on this SHA likewise pre-step failed. No FCPI cases ran; 8/8 remains NOT_RUN/BLOCKED.

R3 on new SHA `ca5ff8b49ebc49d7d05cb16a8e1922cd28d7b3cb`: NOT_RUN at this ledger update; no exact-SHA FloppyCert run visible. Do not inherit 5d3b R3 PASS. Poller owns next R3 request; no manual dispatch/retry.

Root blocker is now isolated from the source/compiler-mode correction: FloppyC private-repository Actions jobs are failing before runner assignment/steps, while FloppyCert public runner R3 works. FCP v1.3 assigns infrastructure triage to LINE 0; Group B has corrected the only static GNU11/GNU17 mismatch found in its FCPI execution path. Next viable route to execute 8/8 is an authorized FloppyCert-hosted FCPI workflow that checks out the exact private source SHA and runs the existing Release+strict-SAN replay, or restoration of FloppyC Actions runner allocation. No such hosted FCPI workflow is currently evidenced as implemented; do not claim the gate is unblocked.

No `.expect`/`sqlite3.c` changes, no NO_FP certification, WIN034/FFI030 separate, no promotion; LINE 0 alone.

## PLAN 002.A CI-A006 — R28 checkpoint accounting and exact-SHA candidate register (2026-12-19 20:18 UTC)

### Previous candidate R3 receipt
- Group A branch `ci/group-a-core-executors`, source SHA `d8499164297a87c8945b9aad40b81d9f0d188902`: **R3 PASS**, exact candidate recorded in job environment as `CANDIDATE_SHA=d849916...`; FloppyCert run [50531062403](https://github.com/gattomarcomix/FloppyCert/actions/runs/50531062403).
- Inspected job log: candidate SHA validation, private FloppyC checkout, checked-out SHA identity, encrypted package roundtrip and real-source GCC build all succeeded. Build command contains `gcc -std=gnu17 -Wall -O2`; terminal marker `R3_BUILD_PASS`. Artifact ID `17326787495`, SHA256 `223e37c29c779ab3ee1798e43229490de42c807688569be46535b1e422106b81`.
- The four first-build prerequisites were re-fetched at the next Group A candidate too (see below); the prior PASS remains immutable and scoped only to d849916.

### New Group A source candidate
- Branch `ci/group-a-core-executors`; parent `d8499164297a87c8945b9aad40b81d9f0d188902`; new commit/source SHA `09f07ab3bfe12a9cd0f63bf1626858127e4344fa`.
- Commit: https://github.com/gattomarcomix/FloppyC/commit/09f07ab3bfe12a9cd0f63bf1626858127e4344fa
- Two paths only:
  - `ir_lin_light.c`, blob `a018e17d02e990db3b7968d128651ab13619e76e`: under `BABYC_LIN_EXP_039_CPU_PROBE`, time recursive continuation snapshot save separately from dispatcher time; also account Resume continuation save and dispatcher completion separately. Checkpoint counter now covers restore + both save paths, while dispatcher counter excludes snapshot save. Normal builds are unchanged because instrumentation remains macro-guarded.
  - `.github/workflows/lin-exp-039-r28-cpu.yml`, blob `0f533831152c359f8080ac394bdb7e40420f286b`: retain manual dispatch and add path-filtered push trigger on Group A branch for `ir_lin_light.c`, `Makefile`, and the workflow itself, so changes to the measured code cannot silently skip the R28 probe gate.
- Four canonical prerequisites re-fetched at new exact SHA: Makefile `f24496f93175781068c56a853f49b86f5e005f5c` (GNU17 present); wprivate `f67914ff004b5f03194bae2821c8b6cb22619736` (0 ATOMIC_VAR_INIT); wshmem `e7cd19c8fd7c753197816ee515cb33788886ea09` (0); wthreads `495644b50283d1748dbb3ee4f7b06bc3a8d11a52` (0).
- Exact-SHA R3 for `09f07ab3...`: **NOT_RUN** at ledger update; no FloppyCert run found for workflow_dispatch, push or schedule. Do not inherit d849916 PASS.

### GitHub Actions evidence for new source SHA
- Push-triggered LIN-EXP-039 R28 run [50534849982](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849982), head SHA `09f07ab3...`: job `cpu-phases` failed before any step; Actions API reports `steps=[]`, no runner name/logs. Classify `BLOCKED_EXECUTION_ENVIRONMENT / NO_STEPS`, **not** R28 source/test FAIL. No timing or SAN assertions executed.
- Same push generated six other historical Group A workflows, runs [50534849896](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849896), [50534849864](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849864), [50534849824](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849824), [50534849826](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849826), [50534849924](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849924), [50534849890](https://github.com/gattomarcomix/FloppyC/actions/runs/50534849890). Each job likewise reports no steps; failures are not source diagnostics and must not be triaged as compiler/test FAILs.
- This confirms FloppyC Actions execution environment remains blocked at job startup. R3 remains available on FloppyCert's independent public runner, but the new SHA has not yet been polled/certified.

Status: `d849916 R3_PASS`; `09f07ab3 R3_NOT_RUN`; `R28_BLOCKED_NO_STEPS`; source candidate committed and manifest verified; no promotion. No .expect/sqlite3.c changes; no NO_FP; WIN034/FFI030 remain separate; LINE 0 alone promotes.


## LINE 0 — selective WIN034 intake (2026-12-19 21:38 Europe/Rome)

- Central branch: `ci/line0-phase2-fcpi-intake`.
- Parent candidate: `9eb56275f52fccb2690a6ee8ac7d64c1bc7d3491`.
- New integrated source SHA: `5f557c6b2a18a4f0902178881bdb250b59aad697`.
- Commit: https://github.com/gattomarcomix/FloppyC/commit/5f557c6b2a18a4f0902178881bdb250b59aad697
- Manifest: only `winapi/src/wfiles.c`; old blob `239b5c5ec75f43af0030446fdcf57701e666d6cc` exactly matched LINE 6 owner fix parent `ca7e3d619e8b36076292767f17e4aef5c09a125e`; acquired postimage blob `f6ff4e0c02b8e3699088024244be7a49c10d1faa` from LINE 6 owner commit `3ee7955f9f918bd84231215d122f412a8fe21b3b`.
- Semantic delta: `FindFirstFile` builds the first `WIN32_FIND_DATA` in a private local result, handles every fallible allocation/token/list-registration step, then copies the output to the guest only after successful handle registration. Failure before success leaves caller output untouched. This is the exact single-file owner postimage; no adjacent source was overwritten.
- Scope is WIN034 provider atomic-publication fix only. No journal/ABI generalization, no FFI030 implication.
- R3 gate: **NOT_RUN** for exact integrated SHA `5f557c6b2a18a4f0902178881bdb250b59aad697`; latest FloppyCert Actions history checked immediately after commit and no matching run exists. `run_id=null`, `run_url=null`; do not claim a CI proof or infer PASS from the owner commit or the prior central R3.
- Required next action: allow the FloppyCert poller to request R3 for this exact integrated SHA; record the actual run ID and source SHA, inspect the real-source GCC result. WIN034 failure-injection/runtime regressors and all other promotion gates remain separate.
- `sqlite3.c` and `.expect` untouched. NO_FP not certified. NO_PROMOTION; LINE 0 remains the only promotion authority.


### LINE 0 poller-eligibility correction (2026-12-19 21:40 Europe/Rome)

The initial selective intake commit `5f557c6b2a18a4f0902178881bdb250b59aad697` was published on `ci/line0-phase2-fcpi-intake`. Inspection of the actual FCP v1.3 poller source `tools/federated_poller.py` (blob `d609d98e2f2a84a2dfde0e32c6347e2fab24dfb4`) showed that this branch name is **not eligible**: the poller admits `line/*`, `plan/*`, the three `ci/group-*` names, `ci/plan002-*` and `ci/fci-*`, but not `ci/line0-*`.

To avoid leaving the candidate outside automated certification, the exact same one-file postimage was therefore committed on the poller-eligible LINE 0 branch:
- Branch: `line/0-ci001-fcpi-intake`
- Parent: `9eb56275f52fccb2690a6ee8ac7d64c1bc7d3491`
- New exact source SHA: `ca29a9f20703b8a49288c03153023cd1aaf634a1`
- Commit: https://github.com/gattomarcomix/FloppyC/commit/ca29a9f20703b8a49288c03153023cd1aaf634a1
- Only changed path: `winapi/src/wfiles.c`; same exact owner postimage blob `f6ff4e0c02b8e3699088024244be7a49c10d1faa`.

R3 status for eligible SHA `ca29a9f...`: **NOT_RUN** at the immediate post-commit check; no run ID/URL yet. The earlier mirror SHA `5f557c6b...` is also NOT_RUN and is not poller eligible. The canonical candidate to track for automated R3 is `line/0-ci001-fcpi-intake@ca29a9f20703b8a49288c03153023cd1aaf634a1`. No manual dispatch. The first commit remains immutable on its original branch.


### Correction — LINE 0 WIN034 exact integrated R3 result (2026-12-19 21:11 Europe/Rome)

The previous pending receipt for `line/0-ci001-fcpi-intake` SHA `ca29a9f20703b8a49288c03153023cd1aaf634a1` is superseded by this observed result:
- R3: **PASS**, run ID `50538553173`, https://github.com/gattomarcomix/FloppyCert/actions/runs/50538553173
- Job `private-pilot`, job ID `155940901000`, conclusion SUCCESS.
- Log proves requested candidate SHA and checked-out private FloppyC SHA both `ca29a9f20703b8a49288c03153023cd1aaf634a1`.
- Private source package roundtrip: PASS, 19,402 files, 126,644,275 bytes.
- GCC `15.2.0`; command `make -j2 all WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2`; compiler invocation uses `-std=gnu17 -Wall -O2`; terminal marker `R3_BUILD_PASS`.
- Nine non-fatal `-Wunused-result` warnings for ignored `write()` return values, in `winapi/src/wfile_handles.c`, `winapi/src/wprocess.c`, and `winapi/src/wserial.c`. The R3 workflow does not use `-Werror`; zero-warning O2 remains a separate gate.
- Scope remains R3 only. This does not certify WIN034 failure injection/runtime, FCPI, FULL/LIGHT/ABI/SQLite/SAN, or promotion.

A subsequent LINE 0 documentation/ledger commit is `c6e4cac16b21c5fc10e06470a6d246812f6fdb36`; that new exact SHA has not yet been R3-tested. The source commit `ca29a9f...` remains the certified code candidate.


### Correction — PLAN 002.A / LINE 0.A exact-SHA R3 result (2026-12-19)

The previously pending R3 receipt for Group A candidate `ci/group-a-core-executors` SHA `09f07ab3bfe12a9cd0f63bf1626858127e4344fa` is superseded by this observed result:
- R3: **PASS**, run ID `50535100794`, https://github.com/gattomarcomix/FloppyCert/actions/runs/50535100794
- Job `private-pilot`, job ID `155930100094`, conclusion SUCCESS.
- Log confirms requested `CANDIDATE_SHA` and private FloppyC checkout both equal `09f07ab3bfe12a9cd0f63bf1626858127e4344fa`; source package roundtrip PASS (17,988 files; 68,753,868 bytes).
- Real-source build: GCC `15.2.0`, `make -j2 all WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2`; compiler invocation uses `-std=gnu17 -Wall -O2`; terminal marker `R3_BUILD_PASS`.
- Nine non-fatal `-Wunused-result` warnings for ignored `write()` results in `winapi/src/wfile_handles.c`, `winapi/src/wprocess.c`, and `winapi/src/wserial.c`. This R3 workflow does not use `-Werror`; zero-warning O2 remains a separate gate.
- Build-log artifact ID `17328178801`, 2,792 bytes, SHA-256 `f1f26af01ced80c4bd122ca5b27a835a0b9815cd9b194aa061884f28e52c2883`.
- Scope is R3 only. This does not certify R28 measurement, FULL/LIGHT/ABI/SQLite/SAN, Group A completeness, or promotion. FloppyC run `50534849982` remains **INFRA_BLOCKED / NO_STEPS** with no source diagnostic and must be tracked separately. LINE 0 retains exclusive promotion authority.
