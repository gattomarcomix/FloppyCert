# Independent native transactional provider — minimum static contract
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / NO_RUNTIME_CERTIFICATION

A provider may be treated as transaction-capable only if a pre-effect authority can bind a live allocation and allowed byte range, retain a complete preimage or isolated shadow, and guarantee recovery across ordinary errors, partial writes and relevant nonlocal exits. Declared write capability and successful native return are not proof of actual byte effects.

A complete effect receipt must bind invocation identity, owner/allocation generation, permitted and observed byte ranges, outcome (including partial effects), transaction/savepoint identity, initialization metadata publication, and rollback/retirement authority. Commit publishes exact verified effects atomically; abort restores both bytes and metadata and invalidates the receipt. Unknown aliases, escaped pointers, uncontrolled callbacks, unbounded effects or unprovable recovery require refusal before invocation.

Suggested independent negative controls: partial write then ordinary failure; partial write then nonlocal failure; out-of-range/aliased write; successful return without actual full write; escaped callback/retained pointer; retry after abort. Positive control: exact successful write and bounded map publication.

This is a generic non-certifying design note. No private repository identifiers, source paths, SHAs, branch mappings, fixtures, logs, code or test results are included. No CI executed, no private-source PASS or promotion is claimed.
