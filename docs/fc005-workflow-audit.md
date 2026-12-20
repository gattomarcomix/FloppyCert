# FC005 — Workflow consolidation audit

Date: 2026-12-20 (Europe/Rome)
Branch: main
Scope: 17 GitHub Actions workflow files.

## Keep operational

- `floppycert-federated-poller.yml`: scheduled on main, deduplicates SHA-pinned requests.
- `floppyc-private-pilot.yml`: on-demand R3 compilation; do not treat R3 PASS as functional certification.
- `fc001-deduplication.yml`: push-scoped regression tests and manual trigger.
- `fc004-targeted-triage.yml`: manual-only real failure inspection; no compilation.

## Legacy workflow handling

Manual-only: `runner-diagnostic.yml`,
`encrypted-multifile-prototype.yml`,
`encrypted-package-prototype.yml`.

Main-only, path-filtered automatic tests:
`github-evidence-verifier.yml`, `package-library-test.yml`,
`package-v2-test.yml`, `public-admission-test.yml`,
`public-c-smoke.yml`, `public-evidence-artifact.yml`,
`public-evidence-test.yml`, `public-sanitizer-smoke.yml`.

Manual-only tests retained:
`floppyc-scale-synthetic.yml`, `independent-evidence-consumer.yml`.

No workflow is deleted pending proof that its test or artifact is unused.
The scheduled poller remains the only scheduled workflow.

## Evidence

Eight FC005 workflow checks were run after path-filter changes:
seven initial successes and one rate-limit failure
(`50599585984`), repaired with authenticated API access.
Repair runs `50599676006` and `50599681243` both succeeded.

FC004 synthetic checks succeeded:
`50599820309`, `50599826309`.

## Real failures available for FC004 validation

FloppyChat federated FAIL ledger identifies historical failed R3 runs:
- 0.A: `50516525882`, source `bf841f8c0b63ebabf1ec4d3f0a552eacfc7e0701`.
- 0.C: `50516538409`, source `1eb7b2e9b6ab3ad5a3cf26a83942378cbb1bee5f`.
- Common Base: `50516544238`, source `ed52ec84551df2a232010df10f4b83e9cfc70386`.

GitHub artifact listing confirmed `floppyc-r3-build-log` exists and is not
expired for all three at audit time. For `50516525882`, live run metadata
also confirms completed failure, main branch, correct workflow path, event
and exact SHA. These are historical failures; the current branch heads
may have advanced and must not be assigned the same cause without evidence.

**FC004 manual workflow_dispatch is not yet executed against these runs.**
No real-run FC004 PASS is claimed; synthetic acceptance remains valid.
The next authorized operator action is to dispatch FC004 with run
`50516525882` and its full SHA, then review the sanitized result.

## Guardrails

Do not publish private build log lines, delete evidence workflows without
dependency proof, add recurring FC004 runs, or promote from R3 alone.
