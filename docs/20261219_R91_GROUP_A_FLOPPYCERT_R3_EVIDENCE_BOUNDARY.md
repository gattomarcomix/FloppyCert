# R91 — Group A admission boundary after FloppyCert R3 update
2026-12-19 12:55 Europe/Rome — Protocollo Federato Rev. 2 — SOLA ANALISI.

Status: R91_STATIC_INTAKE_ONLY / NO_GROUP_A_EXECUTIVE_CERTIFICATION / NO_PROMOTION.

Existing FloppyCert R3 evidence remains unchanged: source encryption/decryption roundtrip SUCCESS, run 50480931488; GCC real-source build FAILURE, run 50481576745, workflow commit 438920f1ef8b3484426738b9e7570519d93faa51. The first compiler error reported in the existing R88 checkpoint concerns ATOMIC_VAR_INIT; root cause is not certified. Owner assignment stays with LINE 6, supported by PLAN 002.B and admitted by LINE 0. No automatic retries.

Group A separately completed a static audit of its summary-uniqueness parser correction. That static result is NOT an executed FloppyCert gate, nor a GCC BUILD_PASS, nor LIGHT/FULL/SQLite/SAN certification. Do not borrow the roundtrip SUCCESS to promote Group A. Required next admission: an explicitly authorized execution of the exact Group A candidate with SHA-pinned source/workflow, runner/job/step evidence and sanitized receipts, after the independent build blocker is resolved or isolated by the owner. This document is evidence-boundary metadata only.

No new run, workflow modification, private source, credentials, decrypted package, private code diff, ZIP, merge, or gate promotion. WIN034 and FFI030 separate.
