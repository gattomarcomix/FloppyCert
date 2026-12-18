# Public certification evidence — 2026-12-18

## Verified GitHub Actions results

| Scope | Public commit | Run ID | GitHub conclusion |
|---|---|---:|---|
| Runner allocation and basic tool availability | 6411644316e8430923680734938dfad0b7631e27 | 50394722126 | success |
| Runner allocation and basic tool availability | 6411644316e8430923680734938dfad0b7631e27 | 50394851401 | success |
| Independent C compilation and execution | 2b2eff212307211c2d96ddb8f63484bf9b4bd080 | 50395114954 | success |
| Independent C compilation and execution | 2b2eff212307211c2d96ddb8f63484bf9b4bd080 | 50395217421 | success |

These results certify only the public workflows and their self-contained test inputs. They are **not** evidence of FloppyC compilation or functional correctness.

## Future acceptance criteria

A candidate may be marked PUBLIC_TEST_CERTIFIED only if:

1. All tested source and dependencies are explicitly authorized for public release.
2. The exact test input and expected output are public and reproducible.
3. The workflow run is linked to its public commit and completed successfully.
4. The runner, compiler version, relevant flags, and test scope are recorded.
5. The public workflow does not fetch private source, artifacts or credentials.
6. No conclusion is made about private-source FULL, LIGHT, SQLite, ABI/FFI or sanitizer gates.

## Status

- Public runner diagnostics: 2 PASS.
- Independent public C smoke test: 2 PASS.
- Private FloppyC certification: NOT RUN.
- Confidentiality review for future test material: REQUIRED.
