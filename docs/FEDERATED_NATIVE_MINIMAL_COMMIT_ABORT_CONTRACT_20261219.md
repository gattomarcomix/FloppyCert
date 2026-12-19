# Native isolated transaction — minimum commit/abort contract
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / NO_IMPLEMENTATION_OR_CERTIFICATION

A transaction-capable native effect path requires five distinct obligations: prepare a bounded live owner and complete byte/metadata preimage; validate actual effects and absence of unconfined aliases; commit verified bytes and initialization metadata as one recoverable logical operation; abort by restoring both on every failure, including partial commit and relevant nonlocal exits; and retire single-use authority to prevent replay or stale publication.

These are conceptual operations, not claims about existing APIs. Ordinary byte copies and specialized kernel savepoints do not establish a general native atomic commit. Hardware-atomic copying is not implied. If recovery, owner lifetime, or effect geometry cannot be proved, admission must refuse before invocation.

This is a generic, public-safe static rule. It contains no private repository names, paths, branch identifiers, SHAs, source, fixtures, logs or mappings. No CI executed, no private-source PASS or promotion is claimed.
