# Federated readiness — public certification boundary
Date: 2026-12-19 (Europe/Rome)
Mode: documentation / analysis only. No workflow run or source intake.

This note records the public/private evidence separation for federated certification. Public runner allocation, standalone C fixtures, sanitizer smoke tests, demonstration encrypted-package checks, and independently consumed signed evidence have separately documented public test results in the existing certification ledger. Those results are scoped to their **public self-contained fixtures only**.

A separate private development program has multiple independent source and workflow units at differing states: code published, static manifest prepared, execution pending, and certification pending. None of those states can be promoted by analogy to a successful public runner diagnostic. Public tests must not imply that private code was compiled, executed or certified.

Before any non-demo subject is admitted, require an explicit release authorization and confidentiality review for every input and dependency, a safe runner and trust model, reproducible expected outputs, pinned provenance and artifact verification, and independent execution evidence. Private source, repository identifiers, branch or commit mappings, internal logs, test details, artifacts and secrets are excluded from this public document.

Current public boundary: **PRIVATE_SOURCE_ADMISSION BLOCKED**; **PRIVATE_FULL_MATRIX NOT RUN**. Existing public demonstrations remain separately scoped; do not broaden their claims.

This note introduces no test, workflow, runtime admission, permission change, source transfer or certification decision.
