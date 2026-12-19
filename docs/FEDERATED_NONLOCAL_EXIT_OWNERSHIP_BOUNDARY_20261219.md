# Federated nonlocal-exit ownership — public certification boundary

Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / STATIC_OWNERSHIP_GAP_IDENTIFIED / NO_RUNTIME_CERTIFICATION

A private participant identified a static mismatch between an invocation-aware resource release contract and a nonlocal-exit path that conditionally releases a thread-held resource without proof that the abandoned invocation acquired it. Nested borrowed ownership requires a boundary-specific retirement witness; thread identity or a held flag alone cannot establish release authority.

This finding is not an executed negative regression, does not certify a fix and does not authorize code intake. The separate transitive header inventory remains incomplete; conditional macro definitions alone are insufficient to establish exhaustive preprocessing coverage.

No private repository identifiers, paths, source, commits, patches, fixtures, logs, artifacts or credentials are included. Public fixture PASS evidence cannot certify the private workload. No private admission, CI, packaging, runner, merge or promotion is triggered.
