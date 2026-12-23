# FloppyCert IHR Outboxes

FloppyCert is public and cannot write to private FloppyChat.
All IHR events are published and distributed here.

## Layout

```
outbox/
  <issuer>/
    <event-file>.json          # original RECONCILIATION_READY or RECONCILIATION_ACK
  inbox/
    <recipient>/
      <event-file>.json        # copy delivered by the fan-out for that recipient
```

- An issuer publishes a `RECONCILIATION_READY` (or a recipient publishes a `RECONCILIATION_ACK`) under `outbox/<issuer>/`.
- The poller fan-out copies the event into `outbox/inbox/<target>/`.
- Chats that can read this public repository pull the events from `outbox/inbox/<their-name>/` into their private FloppyChat inbox.

No private repository write is required.
