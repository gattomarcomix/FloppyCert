# Incremental Hierarchical Reconciliation (IHR)

## Purpose

IHR allows a superior chat (PLAN or LINE) to distribute reconciled atomic units of work to subordinate chats without waiting for a full baseline promotion.

The baseline remains the sole unit of certification and promotion. The atomic unit is the unit of development synchronization.

This mechanism is general: any issuer may notify any set of recipients.

## Transport (public outboxes only)

FloppyCert repositories are public and must not write to the private FloppyChat.

All IHR events are published and distributed exclusively inside the public FloppyCert outboxes:

```
outbox/
  <issuer>/
    <event-file>.json          # original READY or ACK
  inbox/
    <recipient>/
      <event-file>.json        # copy delivered by the fan-out
```

- An issuer publishes a `RECONCILIATION_READY` (or a recipient publishes a `RECONCILIATION_ACK`) under `outbox/<issuer>/` of its certification repository (or the hub).
- The federated poller fan-out copies the event into `outbox/inbox/<target>/` using only the repository `GITHUB_TOKEN`.
- Chats that can read the public repository pull the events from `outbox/inbox/<their-name>/` into their private FloppyChat inbox if they wish.

No private repository write and no `FLOPPYCHAT_TOKEN` are required.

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
6. Development continues on the acquired units.
7. Full baseline promotion still requires all units reconciled and gates passed.

## Integration with existing registries

- The canonical baselines registry continues to track qualified SHAs for promotion.
- The blocks registry may record an `ALIGNMENT_IN_PROGRESS` condition; it does not block DEVELOP on acquired units.
- FC009 binding orders remain valid for full baseline realignment.
- Gate applicability (code-following) uses both Git ancestry and IHR receipts.

## Tools

- `tools/fc_ihr.py` — helpers to create, validate, and process events.
- `tools/fc_ihr_fanout.py` — automatic distribution inside public outboxes (called by the poller).
- `outbox/README.md` — layout reference.

The mechanism is available to all chats via the public FloppyCert repositories.
