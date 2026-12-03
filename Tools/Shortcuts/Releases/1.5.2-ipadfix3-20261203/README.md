# Notebook Notes Sync — Markdown fallback (Fix 3)

The physical iPad displayed the Fix2 guard: Notebook could not convert a nonempty note to Markdown. Nothing from this batch was acknowledged.

Fix3 materializes the Markdown result and tests its character count. When empty, it uses the original note Body text instead of terminating the batch. Both paths supply a newline-backed text carrier. A batch notification after durable ACK/continuation reports the actual saved count and the number of plain-text fallback or blank-note cases. Plain-text fallback may lose formatting; the earlier WebArchive/PDF limitation remains. It cannot prove that all attachment-only or inaccessible bodies have been exported. Keep the source Notes and do not infer lossless synchronization.

The verified per-file staging/readback, expected Markdown count, heartbeats and authoritative SDK checkpoint are unchanged. The current app 1.5.2/2026120301 is unchanged. Stop the prior run, replace only Notebook Notes Sync (same name), keep Notebook Notes Resume, and use confirmed interrupted-run recovery if requested; do not reset the ledger. Try a small batch first.

Cherri R31 compiled 167 actions with zero action-graph semantic differences or dangling references. Signature and download hashes are recorded. Physical iPad end-to-end execution is not yet verified; this is a retry candidate, not a completed product gate.
