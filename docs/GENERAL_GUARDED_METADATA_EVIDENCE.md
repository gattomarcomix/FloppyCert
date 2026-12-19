# General evidence note: guarded metadata helpers

Date: 2026-12-19

This note records a generic certification principle only. It does not disclose or identify any private repository, source file, branch, commit, test input, or artifact.

A helper that indexes metadata rows should reject negative and out-of-range indices before any indexed access. A wrapper that already validates an index may retain its existing check, but the lower-level helper should independently enforce its public precondition when it may be called directly. An accessor borrowing an immutable row must additionally check the owner, current version, row count, publication state, and exact-row identity; metadata evidence alone must not grant invocation authority.

Static review and publication of a guard are NOT equivalent to successful execution. Acceptance requires separately authorized reproducible negative tests, positive behavior-preservation tests, compiler diagnostics and sanitizer results on the exact approved test subject. Public CI evidence applies only to public, independently releasable fixtures, never to private code.

Status: GENERAL_GUIDANCE_ONLY; NO_PRIVATE_CODE_TESTED.
