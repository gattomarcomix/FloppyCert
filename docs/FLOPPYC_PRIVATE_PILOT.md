# FloppyC private-source pilot — execution contract

Status: **PREFLIGHT READY; EXECUTION BLOCKED ON SECURE DELIVERY**.

## Source pin
- Private repository: `gattomarcomix/FloppyC`
- Branch: `integration`
- Commit: `021fc6f3054b` (resolve full immutable SHA before packaging).
- Makefile is present on that branch; main is not the build branch.

## First test
1. Create a minimal encrypted package from this pinned private revision **outside the public repository**; exclude .git, credentials, private tokens, generated artifacts and unrelated files.
2. Keep the ciphertext in an access-controlled transient transfer location; never commit it to FloppyCert. Use a short-lived URL or equivalent authenticated transfer.
3. Provision a one-run decryption key separately via an approved secret mechanism; never place it in workflow_dispatch inputs, command arguments, workflow YAML, logs, artifacts or a repository commit.
4. On an explicitly authorized GitHub-hosted runner, download, authenticate/decrypt, verify the pinned source tree and compile with GCC. Run a small LIGHT smoke before broader FULL/SQLite/sanitizer certification.
5. Produce only sanitized PASS/FAIL, runner/run IDs, commit and test-profile metadata. Do not publish compiler logs or traces without redaction and review.
6. Delete plaintext, key and transient workspace at job end; cleanup is best effort, not a confidentiality guarantee.

## Security and cost boundaries
- The owner's consent permits private code execution on a GitHub-hosted runner, but does **not** imply consent to publish the code or ciphertext in a public GitHub repository.
- The runner and GitHub infrastructure can access plaintext during compilation. AES-GCM only protects the package before decryption.
- A public-repository workflow is not yet a safe delivery channel: authorization, secret injection, artifact transport and retention must be configured and tested before any private upload.
- Check GitHub's applicable Actions billing/usage rules before relying on public-repository free runner capacity.
- No private FloppyC content is included in this document.
