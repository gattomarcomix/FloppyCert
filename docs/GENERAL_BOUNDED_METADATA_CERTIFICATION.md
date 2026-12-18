# General certification rule: bounded metadata access

Date: 2026-12-19

This note is a public, project-independent testing principle. It contains no private implementation details, repository identifiers, test inputs, or commit mappings.

A metadata projection helper that indexes a per-call-site array must establish a valid index before dereferencing any indexed element. If a helper relies on a caller's bounds proof instead of checking bounds itself, that precondition must be explicit, all callers must be audited, and negative tests should cover negative and out-of-range indices. A safe accessor should also reject absent rows, stale publication state, and mismatched ownership or version evidence without granting invocation authority.

Certification should distinguish static source review from executed tests. For any public test, record the exact publicly releasable subject, compiler and flags, run ID, outcome, and reproducible evidence. A public smoke test never certifies any private codebase. Do not copy private source, patches, SHA mappings, logs, artifacts, or credentials into public CI.

Status: GENERAL_GUIDANCE_ONLY; no private-source certification performed.
