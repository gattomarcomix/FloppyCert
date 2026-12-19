# Generic public attestation admission boundary
Date 2026-12-19; ANALYSIS ONLY / PUBLIC GENERIC GUIDANCE.
A successful public workflow and its own verification step do not independently certify a submitted workload. Acceptance requires independently obtained artifact bytes, Sigstore bundle, verified signing certificate and authorized workflow identity, signed subject digest match, authenticated run identity and distinct execution records.
If an interface cannot expose bundle and original artifact bytes, report NOT_VERIFIABLE with exact access limitation, not signature failure. Do not approve a new producer workflow or mark EXECUTED/GROUP_CERTIFIED based solely on a successful demo run.
For public test workflows: manual-only triggers, explicit subject identity, fail-closed exit codes, approved sanitized metadata, no private source, paths, revision mapping, secrets, binaries or raw logs. Any private-source admission requires a separate authorized security boundary and execution decision.
No source, private repository mapping, CI, workflow implementation, test run, certification, or artifact is included.
