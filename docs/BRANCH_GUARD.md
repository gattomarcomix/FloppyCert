# BG001 — BRANCH GUARD v1.0

Date: 2026-12-23
Authority: LINE 0
Applicability: all LINEs, PLANs, integration chats and authorized automations.

## 1. Objective

Prevent accidental writes to Git branches other than the one assigned to the chat, preserving line isolation and integrator authority.

## 2. Binding rules

### BG001.1 — Branch identity
Every chat must know the repository and the canonical branch assigned to its mission.

### BG001.2 — Mandatory preflight
Before any write:
- verify repository, authorized branch and HEAD;
- verify correspondence with the canonical mission;
- abort on any mismatch.

### BG001.3 — No implicit branch
Every GitHub create, update or delete must name the destination branch explicitly.
Using the default branch by omitting the `branch` parameter is forbidden.

### BG001.4 — Fail-closed
If the tool cannot specify or verify the destination branch unambiguously, the operation is forbidden. No automatic fallback.

### BG001.5 — Branch protection
`main`, `integration` and other reserved branches must be protected against unauthorized direct writes. Promotions follow the FCI hierarchy through authorized procedures. No force push.

### BG001.6 — Post-commit verification
After every commit verify:
- the SHA actually produced;
- that the commit belongs to the authorized branch;
- that the modified files match the intent;
- that no accidental changes landed on foreign branches.

Manifest publication and FC008 activation are allowed only after a positive result.

## 3. Violation handling

A write on an unauthorized branch is `BRANCH_GUARD_FAIL`.

The responsible chat must:
1. Suspend further development writes immediately.
2. Notify LINE 0 via FloppyChat.
3. Identify SHA, branch and files involved.
4. Agree the restoration with the authority of the affected branch.
5. Verify the restored tree identity, accounting for concurrent legitimate changes.
6. Verify any intermediate acquisitions by other lines.
7. Record the incident in the turn report JSON.

Deleting or rewriting Git history to conceal the incident is forbidden.

## 4. Block applicability

`BRANCH_GUARD_FAIL` blocks the responsible chat and any recipients actually involved. It does not impose a general HOLD on unrelated lines. Resumption is allowed after verified restoration and closure by the competent authority.

## 5. Mandatory turn report

Every CODE turn must report a `branch_guard` section:

- `repository`
- `authorized_branch`
- `target_branch`
- `head_before`
- `head_after`
- `preflight`
- `postflight`
- `incident`
- `status`

Allowed statuses: `PASS`, `FAIL`, `BLOCKED`, `NOT_APPLICABLE`.
`NOT_APPLICABLE` is allowed only in turns with no Git write operations.

## 6. Implementation

- Canonical directive: `docs/BRANCH_GUARD.md`
- Association registry: `registry/authorized_branches.json`
- Helper: `tools/fc_branch_guard.py`
- Persistent violation reports in the public outbox
- Distribution via FloppyChat broadcast

## 7. Acceptance

BG001 is operational when:
- a write on the authorized branch succeeds;
- a write without an explicit branch is rejected by the controlled path;
- an unauthorized write on a protected branch is rejected;
- a manifest with inconsistent branch or SHA is rejected;
- every detected violation produces a persistent report.

No changes to BUILD, SAN or PERF gates. No additional cost authorized.
