# FC012 — Comment Queue v1.0

Date: 2026-12-24
Authority: LINE 0
Applicability: FloppyCert, FloppyCert-A, FloppyCert-B, FloppyCert-C.

## Binding rules

1. A consumed comment is deleted only after a persistent receipt is saved.
2. Pending, unprocessed, or receipt-less comments are kept.
3. Deduplication is by comment ID, stored in `registry/comment_queue.json`.
4. `BUILD_FAIL`, `SAN_FAIL` and `PERF_FAIL` are archived in full before deletion. They are not lost.
5. Historical consumed comments are cleaned immediately, without waiting for saturation.
6. The same tool runs on all four repositories.
7. FloppyChat inbox and outbox keep the temporal quarantine. This directive does not change that.

## Consumed types

| Type | Receipt | Action |
|------|---------|--------|
| `/fc008 poll` older than the newest | comment ID and timestamp | delete after receipt |
| `WORKFLOW_FAIL` | gate, branch, sha, run_id | delete after receipt |
| `BUILD_FAIL`, `SAN_FAIL`, `PERF_FAIL` | full body | delete only after full archive |
| `FC009` binding orders, LINE requests, corrections | none | keep |

## Tool

`tools/fc_comment_queue.py` implements these rules. The federated poller calls it on every run.
