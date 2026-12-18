# Generic evidence-state separation for federated certification
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS ONLY / PUBLIC POLICY / NO PRIVATE WORKLOAD ADMITTED

Federated certification must maintain five independently evidenced states:
1. SOURCE_PUBLISHED: immutable revision and bounded change manifest recorded in an authorized private ledger.
2. STATIC_REVIEWED: exact source, dependencies, guards, workflow triggers and error propagation checked; unresolved findings explicitly recorded.
3. EXECUTED: verifiable run, job, runner, timestamps, steps, result codes and artifact integrity evidence exist for the exact subject revision.
4. GROUP_CERTIFIED: the designated independent group has validated every mandatory gate on the same candidate and documented its decision.
5. CENTRALLY_PROMOTED: the authorized integration owner has explicitly promoted that certified candidate.

No state automatically implies the next. A commit-filtered query returning no run is not proof of global run absence. A workflow conclusion of success without case-level logs and failure propagation is not certification. An incomplete source/static proof must not be relabeled as an execution result.

This is generic public governance only. No private repository, revision, branch, code, source-to-revision mapping, build trace, secret or artifact is reproduced; no CI is launched and no certification is claimed.
