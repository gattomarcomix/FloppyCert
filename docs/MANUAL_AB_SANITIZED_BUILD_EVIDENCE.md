# Generic manual A/B sanitized build evidence policy

Date: 2026-12-19. Scope: public generic policy, not private workload evidence.

- Quote YAML event key 'on' for YAML 1.1 lint portability; allow only workflow_dispatch for manually approved test workflows.
- Record compiler version without piping gcc --version into head under pipefail, avoiding SIGPIPE.
- For each isolated build, retain raw compiler output only in ephemeral runner workspace; derive sanitized JSON with build return code, raw-log SHA-256, byte length, warning-line count and error-line count. Delete raw logs before artifact upload.
- Check every build exit code explicitly, and fail closed on nonzero. A sanitized summary alone is not proof of a successful build.
- Artifacts may include only approved environment metadata, binary hashes and sanitized structured test results. Review result fields for sensitive content, apply minimal retention and access controls.
- Avoid private source, paths, internal commit mappings, compiler diagnostics, binaries and credentials in public repositories. No public workflow may acquire private inputs without a separate approved security boundary.
- A manual-only workflow committed to a nondefault branch is not independently dispatchable until the workflow file is present on the default branch. Publication and execution require separate authorization.
- Static review does not certify runtime behavior or runner availability.

STATUS=GENERIC_POLICY_DOCUMENTED; NO_PRIVATE_CODE; NO_TEST_RUN.
