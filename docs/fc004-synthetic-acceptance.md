# FC004 — Synthetic acceptance and real-FAIL follow-up

Date: 2026-12-20 (Europe/Rome)
Repository: `gattomarcomix/FloppyCert`
Branch: `main`

## Decision

**SYNTHETIC_ACCEPTED / REAL_FAIL_PENDING.**

FC004 is published on main as an **opt-in, manual-only** R3 failure triage workflow:
`.github/workflows/fc004-targeted-triage.yml`.

Synthetic tests cover a SHA-pinned failed R3 workflow response, a compiler
diagnostic in a ZIP build artifact, missing artifacts, invalid SHA, malformed
artifact sizes and mismatched workflow identity. The test response is local,
not a real GitHub failure; its token is a fixture and no private source is used.

GitHub Actions evidence:
- Run `50599820309`, commit `3cc46d48901c9754c218b75d14a67a128ce374ba`: SUCCESS.
- Run `50599826309`, commit `2c77d685cbddb47d943e8b40a15098fd4db85a74`: SUCCESS.

## At the first real R3 FAIL

1. Confirm the exact run ID, source SHA, R3 workflow path and GitHub conclusion.
2. Run FC004 manually with that run ID and full source SHA, on main.
3. Verify sanitized category or fail-closed HOLD result; inspect private evidence
   only through authorized channels.
4. Record the responsible LINE **only after diagnosis**, its fix SHA, a new R3
   run ID and functional gate status in the federated coordination ledger.
5. If FC004 fails or cannot find the artifact, record the exact blocker and
   repair the workflow without inventing evidence or retrying indefinitely.

No real-failure success is claimed. R3 build success does not establish
functional certification or authorize promotion.

## Resource controls

No periodic FC004 job, no synthetic R3 compilation, no ZIP distribution.
Existing poller schedule on main remains unchanged.
