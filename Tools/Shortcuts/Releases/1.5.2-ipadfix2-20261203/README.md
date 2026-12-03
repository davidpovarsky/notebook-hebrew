# Notebook Notes Sync — verified handoff, iPad test 2

Test candidate for Notebook 1.5.2 (2026120301). Replace only the main shortcut, retaining the exact name Notebook Notes Sync. The existing Resume shortcut does not change. Stop previous Shortcut runs; if Notebook reports an interrupted active claim, use its explicit recovery confirmation only after the old run really ended. Do not reset the ledger or delete source notes.

Changes: save each selected Markdown or image to the batch directory using its reserved filename, immediately read that exact file back, and pass only those file references to commitSync (no folder enumeration). Compare the verified Markdown count against the selected entries before commit. Blank Markdown is represented by a newline; an empty conversion with a nonempty plain body is refused. Heartbeat the original lease before export, after every ten notes, and before commit. A Shortcuts notification shows the actual acknowledged count after continuation. No app-side ledger/ACK behavior is weakened.

The earlier WebArchive/PDF limitation remains. Direct image detection and all native file actions still need real-device execution. Neither heartbeat nor saved staging files proves a commit. The app's Live Activity committed count advances after a durable ACK, not for each staged note. Do not treat this candidate as accepted for production.

Built from exact prior source using Cherri R31 commit 6bcc2dbc; all 160 action graphs matched the compiler output. Structural validation and signing service hash verification passed. Native iPad installation/sync NOT_RUN. Suggested first test: select a smaller batch of 10 in Notebook, then observe a real commit and activity.
