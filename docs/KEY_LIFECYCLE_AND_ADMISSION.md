# FloppyCert — key lifecycle and private-input admission gates

Status: **PUBLIC DESIGN / NO PRIVATE INPUTS AUTHORIZED**

## Threat model

The current public demos generate a fresh random AES-256-GCM key inside a GitHub-hosted runner and destroy it with the job. This is a functional cryptographic test, **not** confidential processing of customer sources.

For a real encrypted package, the runner must access the decryption key and the plaintext. Encryption at rest does not hide plaintext from a compromised runner, workflow maintainer, build tool, or privileged platform operator.

## Key lifecycle contract

1. **Generate locally in a trusted environment.** Generate a 256-bit key using a cryptographically secure random source. Never derive it from a password without an audited password-based KDF and documented parameters.
2. **Encrypt before upload.** Use a fresh 96-bit nonce for every package encrypted under the same key. Prefer a unique key per package. Authenticate a versioned profile and package metadata.
3. **Transport independently.** Do not commit keys to repositories or package them with ciphertext. GitHub Actions secrets are a delivery mechanism, not a proof of runner confidentiality.
4. **Limit workflow authority.** Use manual approval and reviewed, pinned workflow code; avoid forked PRs and untrusted code paths. Use read-only repository permissions by default.
5. **Minimize exposure.** Avoid printing plaintext, keys, archive paths or sensitive metadata; do not upload artifacts/caches containing decrypted material. Remove temporary files at job completion, understanding that deletion does not guarantee erasure.
6. **Rotate and revoke.** Issue new keys per certification request. If exposure is suspected, revoke the affected key and treat all packages decrypted under it as potentially disclosed.
7. **Bind evidence.** Record ciphertext digest, public profile version, workflow commit SHA, run ID, compiler identity and outcome. Never include secret key material or plaintext digests in public evidence without disclosure review.

## Remaining admission blockers

- The security and confidentiality requirements for a private FloppyC build on a public runner have **not** been satisfied by the demos.
- No verified trusted external packaging/key-provisioning channel is implemented.
- No audited process isolation, workspace lifetime guarantee, or adversarial runner threat mitigation is in place.
- No legal/terms review or explicit approval for uploading encrypted private FloppyC code to this public repository has been recorded.
- Real FULL/LIGHT/ABI/SQLite/sanitizer certification and corresponding signed or verifiable evidence have not been implemented.

## Acceptance

Only public, non-sensitive fixtures are allowed in the current repository workflows. A production private-input gate stays **BLOCKED** until the trust boundary and approval requirements are resolved. A PASS on a public fixture cannot close that gate.
