# FloppyCert encrypted certification package — draft v0.1

Status: **DESIGN ONLY**. No private project has been packaged or uploaded.

## Purpose

Define a generic, project-neutral format for authenticated encrypted source packages and a reproducible certification evidence contract. The first implementation remains a public, self-contained demonstration.

## Proposed format

- Magic: `FLCERT01` (8 ASCII bytes).
- Format version: 1 (one unsigned byte).
- Nonce: 12 cryptographically random bytes, unique per encryption key.
- Ciphertext: AES-256-GCM ciphertext including its 16-byte authentication tag.
- Associated authenticated data (AAD): exact byte concatenation of magic, version, and an independently defined public profile identifier.
- The plaintext is a deterministic archive containing a manifest and files. Archive entries must use relative paths only, must not contain symlinks or device nodes, and must be size-limited before extraction.
- Manifest fields: profile version, intended compiler/test matrix, input SHA-256 digests, expected outputs, and disclosure classification. All manifest fields inside the encrypted archive are authenticated.

This is a **proposed** contract; no compatibility or security certification is claimed yet.

## Key handling and trust boundary

- Encryption and key creation must occur in a trusted environment **before** any upload to a public repository.
- Never put a decryption key, plaintext, unencrypted archive, or derived sensitive metadata in public commits, workflow logs, caches, artifacts, or commit history.
- A public hosted runner must receive a decryption key to compile plaintext. GitHub Actions secrets are not a guarantee of confidentiality against runner compromise, malicious workflow changes, or privileged platform access.
- Treat all decrypted content as exposed to the execution environment, even if a temporary directory is deleted afterwards.
- Do not use pull-request workflows from untrusted forks to process secrets.
- Use minimal permissions and pin reviewed workflow dependencies. Disable artifact/cache uploads of decrypted files.
- Cryptographic integrity does **not** attest to the trustworthiness of the execution environment or the correctness of a compiler.

## Prototype evidence

- Workflow: `.github/workflows/encrypted-package-prototype.yml`
- Public commit: `603723c7598017811be91c5e821ab101ccfc1dec`
- Run: `50397777061`
- Conclusion: `success`
- Scope: ephemeral demo-only key and demo-only C source, tamper rejection, decrypt/compile/run.
- Not covered: external encrypted package ingestion, persistent key lifecycle, multi-file archives, private projects, full regression matrices, hostile runner threats.

## Acceptance gates for real inputs

1. Written disclosure approval and legal/terms review for the actual workload.
2. Independent, repeatable encryption tool and deterministic manifest with bounded archive extraction.
3. Negative tests: wrong key, altered nonce, altered ciphertext/tag, altered AAD, traversal, symlinks, oversized archive, and malformed manifest.
4. Evidence binding exact encrypted-package digest, certification profile, toolchain, run ID and result.
5. Controlled secret lifecycle and verified absence of plaintext in published output.
6. A documented threat model, including the unavoidable plaintext exposure to the runner.

**No real private source package may be admitted solely on the basis of the prototype PASS.**
