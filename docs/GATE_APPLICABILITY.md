# Gate Applicability

Blocks follow the code that contains the regression, not the chat hierarchy.

## Rule

| Situation | Behaviour |
|-----------|-----------|
| Own certification fails | HOLD mandatory |
| Other certification fails and the responsible modifications were received (Git ancestry or IHR) | HOLD mandatory |
| Other certification fails and the responsible modifications were not received | Development allowed |
| Unknown whether the modifications were received | Applicability check and targeted certification |
| Integrator promotes a candidate containing an unresolved regression | Promotion forbidden |

## Determination

FloppyCert determines applicability. Chats do not interpret foreign failures themselves.

A failure on SHA `C` applies to LINE `L` when any of the following is true:

1. `L` requested the certification of `C` (OWN).
2. `C` is an ancestor of the current tip of `L` (RECEIVED via Git).
3. `L` has published a `RECONCILIATION_ACK` for an IHR unit whose `source_commit` is `C` (RECEIVED via IHR).

Otherwise the failure does not block `L`.

## Notification content

Every applicability decision includes:

- Owner of the certification
- SHA certified
- Applicability result (OWN / RECEIVED / NOT_RECEIVED / UNKNOWN)
- Lines actually subject to the block
- Reason

## Tools

`tools/fc_applicability.py` implements the checks.

The 5% PERF threshold is unchanged. Only the scope of the resulting HOLD is limited to the code that actually contains the regression.
