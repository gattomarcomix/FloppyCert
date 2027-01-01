# T27.R3.8 — Offline validation

Workflow baseline: `17737209f430bec78181d31286c876ea57c659e7`.
Module Git blob verified locally: `0d9d85a8b501ff855a6df811e088539619071257`.

Executed independent Python assertions against the exact module bytes, using five simulated transport attempts: three HTTP 200 responses, one HTTP 403, one OSError.

- Counts (5 attempted, 4 completed, 2 errors): PASS.
- Reset windows (delta 5, then no delta for single sample): PASS.
- Secret exclusion: PASS.
- Missing quota count (2): PASS.

No network requests in the test. The repository unittest suite and integrated transport regression suite were not executed. Production tick and replica propagation remain unverified. Local clone unavailable due to DNS; module reconstructed and Git blob verified.
