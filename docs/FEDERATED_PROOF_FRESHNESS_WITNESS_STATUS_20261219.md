# Static freshness and negative-witness evidence status
Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / NO_EXECUTED_CERTIFICATION
A private compiler proof publisher is ordered after a successful structural proof publication call. The checked freshness predicate requires a nonzero, nonexhausted source generation and equality with the proof's recorded generation. This review has not independently traced the structural publisher's success postcondition, so the implication remains unproven, not failed.
A proposed witness matrix includes a positive registered provider, negative indirect or aliased provider, stale source generation, and registration identity mismatch. Existing reference fixtures are not direct evidence for all four. The identity-mismatch case needs a safe isolated mutation mechanism; no execution occurred.
No private names, code, SHA mappings, fixtures or logs are disclosed. No PASS or runtime native-effect receipt is claimed.