# PLAN 002.B R89 — GCC 14/15 static diagnostic boundary
2026-12-19 — SOLA ANALISI — Rev.2.
FloppyCert R3 GCC 15.2 build run 50481576745 remains FAIL; source roundtrip run 50480931488 PASS is transport evidence only. No new build/test execution.
Static observation: R3 workflow invokes 'make -j2 all WITH_SQLITE=0 WITH_INIH=1 GCC_OPT=-O2' without an explicit C language-standard selection; the canonical Makefile likewise does not specify -std in default CFLAGS. The first observed error concerns ATOMIC_VAR_INIT. No root cause established from this observation.
Independent next check: on immutable pinned source, compare GCC 14.2 and 15.2 language-mode defaults, stdatomic.h resolution and macro expansion with exact build flags, then compile the affected unit and record compiler versions/first diagnostics. NOT_RUN until authorized. Source fix owner LINE 6; integration PLAN 002.B; acceptance LINE 0. No automatic CI or promotion.
LIGHT/FULL/ABI/SQLite/SAN NOT_RUN. A4.4 NDEBUG, WIN034 and FFI030 are separate. No private code, secrets or decrypted packages disclosed.
