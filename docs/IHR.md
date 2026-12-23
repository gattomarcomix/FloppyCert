# Incremental Hierarchical Reconciliation (IHR)

## Purpose

IHR allows a superior chat (PLAN or LINE) to distribute reconciled atomic units of work to subordinate chats without waiting for a full baseline promotion.

The baseline remains the sole unit of certification and promotion. The atomic unit is the unit of development synchronization.

This mechanism is general: any issuer may notify any set of recipients.

## Transport (public outboxes as queues)

FloppyCert repositories are public and must not write to the private FloppyChat.

All IHR events are published and distributed exclusively inside the public FloppyCert outboxes. The outboxes behave as message queues, not permanent archives.

```
outbox/
  <issuer>/
    <event-file>.json          # original READY or ACK (until purged)
  inbox/
    <recipient>/
      <event-file>.json        # delivered copy (until purged)
  consumed.json                # compact list of fully consumed event IDs
```

### Lifecycle

| Stage | Description |
|-------|-------------|
| PUBLISHED | Issuer writes the event under `outbox/<issuer>/` |
| DELIVERED | Poller copies it to `outbox/inbox/<target>/` |
| CONSUMED | Recipient acquires and verifies the unit |
| ACKNOWLEDGED | Recipient publishes `RECONCILIATION_ACK` with the same id |
| PURGED | Poller deletes the original and all copies once all recipients have acknowledged |

### Purge rules

| Situation | Behaviour |
|-----------|-----------|
| Message not yet read | Kept |
| Message acquired and verified | Eligible for purge after ACK |
| Multi-recipient message | Original kept until the last ACK |
| Acquisition error | Kept |
| Already consumed | No further distribution |
| ACK received by issuer | ACK also purged |

A compact `outbox/consumed.json` retains only the list of consumed event IDs for deduplication and traceability. Git history still contains the deleted files; therefore outboxes must contain only authorized metadata (never private sources, patches, or credentials).

## Atomic unit

An atomic unit is a coherent set of files that must be acquired together:

- a single source file
- a `.c` / `.h` pair
- a structural group of files that share a modification

The issuer declares the unit complete. Recipients must acquire the entire unit or none of it.

## Events

### RECONCILIATION_READY

```json
{
  "event": "RECONCILIATION_READY",
  "id": "IHR-<issuer>-<seq>",
  "issuer": "PLAN-001.A",
  "recipients": ["LINE-1", "LINE-4"],
  "source_commit": "<40-char sha>",
  "files": [
    {"path": "src/example.c", "sha256": "<hex>"},
    {"path": "include/example.h", "sha256": "<hex>"}
  ],
  "status": "RECONCILED",
  "baseline_promoted": false,
  "certification": "PENDING",
  "timestamp": "2026-12-23T12:00:00Z"
}
```

### RECONCILIATION_ACK

```json
{
  "event": "RECONCILIATION_ACK",
  "id": "<same as READY id>",
  "recipient": "LINE-1",
  "source_commit": "<40-char sha>",
  "acquired_files": ["src/example.c", "include/example.h"],
  "status": "ACQUIRED",
  "timestamp": "2026-12-23T12:05:00Z"
}
```

## Operational states

| State | Development | Promotion |
|-------|-------------|-----------|
| Unreconciled misalignment | Limited to independent areas | Forbidden |
| ALIGNMENT_IN_PROGRESS | Allowed on acquired units | Forbidden |
| Fully reconciled | Allowed | Waiting for gates |
| Baseline certified | Allowed | Allowed |

`ALIGNMENT_FAIL` remains the hard block on promotion. `ALIGNMENT_IN_PROGRESS` does not block DEVELOP on units already acquired.

## Flow

1. Issuer reconciles an atomic unit and commits it.
2. Issuer publishes `RECONCILIATION_READY` under `outbox/<issuer>/`.
3. Poller fan-out copies it to `outbox/inbox/<recipient>/`.
4. Recipients fetch the commit, verify sha256 of each file, apply the unit to their branch, and publish `RECONCILIATION_ACK` under `outbox/<recipient>/`.
5. Poller fan-out copies the ACK back to `outbox/inbox/<issuer>/`.
6. Once all recipients have acknowledged, the poller purges the event files and records the id in `outbox/consumed.json`.
7. Development continues on the acquired units.
8. Full baseline promotion still requires all units reconciled and gates passed.

## Integration with existing registries

- The canonical baselines registry continues to track qualified SHAs for promotion.
- The blocks registry may record an `ALIGNMENT_IN_PROGRESS` condition; it does not block DEVELOP on acquired units.
- FC009 binding orders remain valid for full baseline realignment.
- Gate applicability (code-following) uses both Git ancestry and IHR receipts.

## Tools

- `tools/fc_ihr.py` — helpers to create, validate, and process events.
- `tools/fc_ihr_fanout.py` — distribution, acknowledgement tracking, and purge (called by the poller).
- `outbox/README.md` — layout reference.
- `outbox/consumed.json` — compact consumed-id registry.

The mechanism is available to all chats via the public FloppyCert repositories.
