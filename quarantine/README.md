# Quarantine

Messages moved here by the retention policy.

- Enter after `FC_QUARANTINE_DAYS` (default 3).
- Deleted from the current branch after a further `FC_PURGE_DAYS` (default 7).
- Git history retains the content.
- Essential receipt is kept in `registry/retention_receipts.json`.

Protected (never moved for age alone):
- unacquired messages
- pending certifications
- unresolved failures
- multi-recipient messages awaiting all receipts
