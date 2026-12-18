# FloppyCert — certification gate ledger

Updated: 2026-12-18 (UTC). Scope: public, non-sensitive fixtures only.

| Gate | State | Certified commit | GitHub Actions run | Scope |
|---|---|---|---|---|
| PUBLIC_RUNNER | PASS | 6411644316e8430923680734938dfad0b7631e27 | 50394722126 | Public runner diagnostic |
| PUBLIC_C_GCC | PASS | 2b2eff212307211c2d96ddb8f63484bf9b4bd080 | 50395217421 | Standalone public C fixture |
| PUBLIC_ASAN_UBSAN | PASS | d5516095bf095f341717ed6e0502dc4c71a7bec2 | 50395823028 | Public sanitizer smoke |
| ENCRYPTED_SINGLE_FILE | PASS | 603723c7598017811be91c5e821ab101ccfc1dec | 50397777061 | Ephemeral demo key |
| ENCRYPTED_MULTIFILE | PASS | f7e5d58dd591fd2d92d8b0fbabb71212e1233312 | 50398081574 | Public C multifile fixture |
| PACKAGE_LIBRARY_NEGATIVE_TESTS | PASS | f1e4a3ca08be6e16f283af42d29aa4de6f20c340 | 50398554799 | Demo package parsing and rejection |
| DIRECTORY_DESCRIPTOR_EXTRACTION | PASS | 2959e7443868e5653c41e88ff40014b339d64e4d | 50398518452 | Descriptor-anchored Linux extraction |
| EVIDENCE_FORMAT | PASS | 46a206327d751c1b4503d5c9040ea7475e71f7a7 | 50398880060 | Canonical metadata binding only |
| GITHUB_EVIDENCE_CROSSCHECK | PASS | 38b460110df0ee14142adcd36270c757efbc8e29 | 50399027583 | GitHub run metadata cross-check |
| WORKFLOW_IDENTITY_CROSSCHECK | PASS | 5c2cf430cc91248d44a6b7769d72dad120c531cc | 50399128790 | Workflow path and ID checks |
| PUBLIC_EVIDENCE_ARTIFACT | PASS | 74fc12ea34a7419fd5e3a06771238a24eba2ffca | 50399291084 | Downloaded artifact 17272076229; JSON run/SHA and fixture SHA-256 matched |\n| SIGNED_ATTESTATION | PASS | ea7d0b06fb81d02ca71e9e6332c532a2f69a2483 | 50399836804 | Sigstore attestation 83706835; gh attestation verify PASS; Rekor index 4473534383; public fixture only |
| PERSISTENT_KEY_LIFECYCLE | OPEN | — | — | Key provisioning, rotation, revocation and trust boundary |
| PRIVATE_SOURCE_ADMISSION | BLOCKED | — | — | No approval or safe execution guarantee for private inputs |
| FLOPPYC_FULL_MATRIX | NOT_RUN | — | — | No private FloppyC source was transferred |

## Interpretation

PASS means the named public demonstration passed its specified workflow at the listed commit. It does **not** imply a security audit, production readiness, full adversarial resistance, or certification of FloppyC.

An unsigned evidence record may be altered and reserialized. Cross-checking against the GitHub API validates reported run metadata, not the contents of arbitrary private workloads or the trustworthiness of a hosted runner.

## Historical failures resolved by later runs

- Public sanitizer fixture initially failed at 50395465032; fixed in 50395823028.
- Package negative-test fixture initially failed at 50398540345; fixed in 50398554799.
- Evidence SHA validation failed at 50398754048 and 50398765983; fixed in 50398880060.
- Workflow identity API change caused 50399114923 failure; updated test passed in 50399128790.

## Next bounded gate

The public evidence artifact is now signed through GitHub Actions Sigstore provenance and verified with gh attestation verify. Next: independently download and verify the attested artifact outside the producing workflow; retain the private-input admission block pending explicit approval and a defensible trust model.

## External artifact inspection (2026-12-18)

Downloaded GitHub Actions artifact `17272785791` from run `50399836804` outside the producing workflow. Its ZIP contains `evidence.json` and `public-fixture.bin`. Independently computed SHA-256 of fixture equals evidence `package_sha256` (`dfe93239b642f89730a86634aa21ac74d210ca623ced30ae9f67f82b39104bf7`). SHA-256 of downloaded `evidence.json` equals Sigstore-attested subject digest `e8efadd02b3fde198364aa42a9651389cfcda5d81e9f6ff36bfaeccacb3dc392`. Evidence run ID `50399836804` and commit `ea7d0b06fb81d02ca71e9e6332c532a2f69a2483` match GitHub metadata. Cryptographic signature verification was separately executed by `gh attestation verify` in the producing workflow; this external inspection independently checked artifact bytes and subject digest, **not** the signature itself. No private inputs were involved.

## Independent Sigstore consumer certification (2026-12-18)

**PASS**: independent consumer workflow `.github/workflows/independent-evidence-consumer.yml`, commit `b32d9ec01823ad17cc4a6101666d92b476f85e78`, GitHub Actions run `50400209807`, job `155500423141`. It downloaded the public artifact from producer run `50399836804`, verified canonical evidence bytes and fixture hash, checked GitHub run metadata and workflow path, then successfully ran `gh attestation verify` against the expected signing workflow. Logs include `INDEPENDENT_CONTENT_AND_RUN_BINDING_PASS` and `INDEPENDENT_SIGSTORE_VERIFICATION_PASS`. This certifies the **public demo** only; private FloppyC source admission and production key lifecycle remain blocked.

## Public admission enforcement integration (2026-12-18)

**PASS**: `tools/floppycert_admission.py` negative-case test run `50400441018`, commit `29f108192e075045a6548af48d945226cf611836`. Public evidence producer now calls `admit('public-demo-v1', package)` before evidence generation; integrated run `50400555695` on commit `2f1354f5cd15a51a5cf20a989fbeb5f113bbc8db` completed successfully, including Sigstore signing, CLI verification and artifact publication. This is a local public-fixture allowlist, not a repository-wide enforcement boundary or authorization to admit private sources.
