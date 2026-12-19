# Federated Linear boundary static negative-case audit
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / NEGATIVE_REGRESSORS_PENDING / NO_RUNTIME_CERTIFICATION

An independent static review found that a newly returned operand verdict is not yet consumed by its caller and that a boundary helper can dereference indexed row pointers after a proof helper returns an unpublished verdict for invalid indices. This is a distinction between safety guaranteed by a dominating caller precondition and safety guaranteed autonomously by a callee. Future certification should cover negative and upper-bound indices, null slot and row pointers, invalid counts, ordinary fallback, certified path, and fail-closed nonlocal errors with sanitizer checks.

No private repository names, source text, branch/commit mappings, test fixtures, logs, artifacts or credentials. No workflow, packaging, code modification or CI execution.
