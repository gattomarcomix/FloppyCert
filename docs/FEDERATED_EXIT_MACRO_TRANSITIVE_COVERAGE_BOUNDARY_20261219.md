# Federated exit-macro transitive coverage — public boundary

Date: 2026-12-19 (Europe/Rome)
Status: ANALYSIS_ONLY / TRANSITIVE_HEADER_COVERAGE_NOT_CLOSED

A private participant has inventoried a finite header population and checked a subset of high-relevance host/platform headers, including the conditional Unix, Windows and alternative-host definitions of a nonlocal exit-point macro. The definitions invoke `setjmp` in the caller frame and alter an instance-owned exit-point state flag. Source-text inspection and macro-definition inspection do not establish exhaustive header-transitive coverage or execution correctness across host configurations.

No private code, repository identity, file paths, commits, line maps, logs, artifacts or credentials are reproduced here. A full static closure requires inspection of the entire header set or a reproducible preprocessing trace for each host profile, plus independent proof of nonlocal exit ownership. Public synthetic tests do not certify the private subject. No private admission, CI, packaging, runner, merge or promotion is initiated by this note.
