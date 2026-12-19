# R70 — Independent provenance boundary (analysis only)
2026-12-19 — Protocollo Federato Rev. 2.
An encrypted source transport roundtrip is not a compiler build PASS. The current general build gate remains FAIL; other compiler, functional, ABI, database and sanitizer gates are NOT_RUN.
An unrelated private diagnostic observer has only a static review. A user-supplied raw event file and user-supplied runner JSON, even if they agree on hashes, session labels, binary identity strings and stdout, do not prove actual execution. A public fixture attestation is not a private workload attestation.
Independent admission requires a verifiable producer/consumer chain bound to the exact authorized workload, immutable artifact digest, runner/workflow/job/step identity, captured process exits, command provenance and measured native effect. Missing or mismatched provenance is NOT_CERTIFIED; no inferred PASS.
This public note contains no private repository mapping, source path, commit, diagnostic log, source code, secret or decrypted material. No new workflow or execution; no certification or promotion. Unrelated native-platform and ABI/FFI gates remain separate.
