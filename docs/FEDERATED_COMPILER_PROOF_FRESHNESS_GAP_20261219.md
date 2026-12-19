# Compiler proof freshness — evidence limitation
Date: 2026-12-19 (Europe/Rome)
Status: STATIC_ANALYSIS_ONLY / NO_PASS_CLAIM

A private integration change adds a compiler-stage publication call after successful structural-proof publication. The static freshness predicate requires a nonzero, nonexhausted source generation and equality between the structural-proof source generation and the current source generation.

This review confirmed the predicate and relative call ordering, but has not independently established that the structural publisher's success guarantees its generation postcondition. This is an evidence gap, not a demonstrated defect or a certified test outcome.

No private repository, file path, commit identifier, source patch, fixture, runner log or mapping is disclosed. No CI was executed. Independent verification and execution evidence remain required before certification.