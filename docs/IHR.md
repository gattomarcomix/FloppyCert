# Incremental Hierarchical Reconciliation (IHR)

## Purpose

IHR allows a superior chat (PLAN or LINE) to distribute reconciled atomic units of work to subordinate chats without waiting for a full baseline promotion.

The baseline remains the sole unit of certification and promotion. The atomic unit is the unit of development synchronization.

This mechanism is general: any issuer may notify any set of recipients.

## Atomic unit

An atomic unit is a coherent set of files that must be acquired together:

- a single source file
- a `.c` / `.h` pair
- a structural group of files that share a modification

The issuer declares the unit complete. Recipients must acquire the entire unit or none of it.

## Events

### RECONCILIATION_READY

Published by the issuer in its outbox and copied into the inboxes of the recipients.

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

Published by each recipient after successful acquisition.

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
2. Issuer publishes `RECONCILIATION_READY` (outbox + recipient inboxes).
3. Recipients fetch the commit, verify sha256 of each file, apply the unit to their branch, and publish `RECONCILIATION_ACK`.
4. Development continues on the acquired units.
5. Full baseline promotion still requires all units reconciled and gates passed.

## Integration with existing registries

- The canonical baselines registry continues to track qualified SHAs for promotion.
- The blocks registry may record an `ALIGNMENT_IN_PROGRESS` condition; it does not block DEVELOP on acquired units.
- FC009 binding orders remain valid for full baseline realignment.

## Tools

`tools/fc_ihr.py` provides helpers to create, validate, and process these events. The mechanism is available to all chats via FloppyChat messaging.
