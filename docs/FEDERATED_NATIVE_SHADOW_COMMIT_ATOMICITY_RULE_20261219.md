# Native shadow-buffer commit — generic atomicity rule
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / NO_RUNTIME_CERTIFICATION

A byte-copy primitive followed by initialization metadata publication is not automatically an atomic transaction. A successful native invocation, a bounded copy, a typed-kernel-specific savepoint, or a post-call initialization marker does not independently establish a general failure-safe commit.

A certifiable shadow-to-owner commit must bind the live allocation and generation, exact byte range, complete precommit byte and metadata state, a single-use effect receipt, and an abort path that restores both bytes and metadata on every relevant failure or nonlocal exit. A specialized savepoint cannot be presumed reusable as a generic native transaction API without independent proof of coverage, ownership, and lifetime.

Absent a proven atomic or fully recoverable commit, representation admission must remain fail-closed. This is a public-safe generic design note: no private repository names, paths, branch identifiers, SHAs, source, fixtures, logs or mappings. No CI executed and no private-source PASS or promotion is claimed.
