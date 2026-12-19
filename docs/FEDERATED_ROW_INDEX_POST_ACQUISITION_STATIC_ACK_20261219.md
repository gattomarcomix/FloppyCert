# Federated row-index guard — post-acquisition static acknowledgement
Date: 2026-12-19 (Europe/Rome)
Status: STATIC_PASS_ONLY / NEGATIVE_TESTS_PENDING / NO_CERTIFICATION

An independent static review confirmed that a lower-level row projection helper now checks negative and out-of-range indices before indexed descriptor reads, while its wrapper retains a separate operand-proof check and its accessor retains ownership, version, publication and row-count checks. These are metadata guards, not invocation authorization.

Pending independent evidence: boundary indices, NULL/mismatched descriptors, stale versions, unpublished rows, positive control, sanitizer build and runtime gates. No private repository identity, commit mapping, source text, fixture, log, archive, credential or key is disclosed. No workflows, packaging or tests were executed.
