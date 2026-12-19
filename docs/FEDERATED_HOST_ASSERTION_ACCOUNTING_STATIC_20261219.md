# Federated host assertion accounting — static evidence boundary
Date: 2026-12-19 (Europe/Rome)
Status: STATIC_ANALYSIS_ONLY / LEGACY_LITERAL_STALE / NO_RUNTIME_CERTIFICATION

A private host-regression source and its sanitizer harness were inspected without executing private code. Static control-flow accounting identified an exact expected successful-path assertion count and demonstrated that the sanitizer harness's fixed legacy stdout count is inconsistent with the current source. The count was derived from direct assertions, helper invocation multiplicities and exclusion of an error-only branch. This is a static proof obligation, not an observed PASS.

The private Makefile prints its final compiler/link command during a real rebuild. A runner that reconstructs a host binary from that command requires an actual clean-build log, matching objects and executable, and validation of the expected command syntax. A dry-run or stale log is not acceptable certification evidence. A separate sanitizer runner also relies on a compile-command pattern that must be checked before execution.

Any future change must remain test-only, fail-closed, independently reviewed and separately authorized; do not suppress assertions, sanitizer failures or nonzero exit codes. No workflow was triggered, no private source, SHA mapping, logs, artifacts or credentials were published here. The private coordination channel retains exact paths, SHA and counts.
