# S07 and S12 current acceptance limits — source/evidence read only

This bounded assessment used existing source and retained receipts. No Mac execution, new fixture, recovery, consumer, file open, parser rerun, data write or product edit occurred. Frozen57/signed1102 and current claimed DC2C operation remain unchanged.

## S07: c846 correction readiness

The isolated source leaf c84682089f25ce6381a93765da13bb0c55dea557 remains Draft PR11. Settings SHA77afdc3cfeaedccbdd953df08b7a8b162457ba76708c4ede8d6587e77159391d and tests9ef0b1c17e8a5723febe7b515f2594d53438fb34840b898edbd85e4284a9f4e1 are the reviewed correction. The service, core claim semantics, in-app confirmation and AppIntent routes are unchanged. The correction serializes initial outgoing/incoming reads, retains same-destination known state on read failure, exposes a read-only retry after failure, and rejects stale/cancelled results. It adds no automatic claim release, requeue or ACK.

The original two NotebookKit regression methods now have actual native2PASS/0FAIL/0SKIP:
- testCompletedIncomingKeepsClaimUnknownOnBusyThenShowsRecoveryAfterExplicitRetry: real held flock failure, explicit retry, completed incoming plus independently claimed test outbox, retained claim and unchanged fixture bytes.
- testOutboxRefreshRejectsStaleDestinationRevisionAndCancelledCompletions: stale destination/revision, same-revision overlap and cancellation.

Evidence directory:
/mnt/development/projects/notebook-stable1102-source-3ffe18bd/Documentation/QA/Outbox-Recovery-Refresh-Native-20261211-3ffe18bd/two-regressions-cold-01

ACTUAL-TWO-REGRESSIONS.md SHA95d48d976dd7559294318d0a3dc9a6423b0ea100c3e68900444a6abe7a956ca5; actual/native/RESULT.json f1f7b77bee63d19eee72b8c96310a1ab5f7394ec4aa62de4a752806eef92b591; actual/native/PHYSICAL-CLOSURE.json ca1ac9fd98141c8d51094aeb5d2b2fd47e43c769210118a0c4a971551632303b; external metadata supplemente91b9d7a. Native owner separately confirms no signed c846-containing app and no changed-app UI acceptance exists. Its PACK is cache-retention work, not an application build.

Consequently the source/regression part is ready, but the existing UI packet cannot truthfully be rebound to a nonexistent c846 app identity. A later separately coordinated changed binary and actual Settings observation remain necessary. Historical04b's two app-owned AXPress successes and missing Resume control remain unchanged; the source-established read failure mode is not proven to have caused that actual observation.

OUT-01 remains PARTIAL: one original UI-saved97-byte note and one durable DC2C Create are accepted. Its consumer was cancelled before Create/ACK and the exact generation268CA claim remains. No release, outgoing Notes body, source Note ID, or durable outgoing ACK is accepted. Any future supported release must preserve the same operation/body/marker, unclaimed[] and incoming/files, remove only the original two lease/generation keys, and use the existing captured-claim confirmation. Any later consumer remains a separate actual phase with full-body/marker readback before ACK; no duplicate queue or unknown-write replay.

Documentation discrepancy only: current matrix38a154e3 still describes these two regression methods as NOT_RUN. The native evidence supersedes that subcase statement, not OUT-01's overall PARTIAL status. The matrix owner and root were notified; this assessment does not edit another owner's file or rewrite the historical source-preparation README.

## S12: original open items

Current root matrix:
/mnt/development/projects/notebook-sync-release-3ffe18bd/Documentation/QA/Notebook-Acceptance-20261210/actual-status-20261211-3ffe18bd.json
SHA38a154e3aec4613b70def7ee70dbbc6ac14ac0eb1297d622d581b62e33d1a71b.

RICH-01 remains PARTIAL. Retained English2×2 and Hebrew/image imports have actual durable ACK/source retention and selected57/1102 warm/cold readability. Original F-RICH headings/lists/link/3×3 table/RTL, required platform cells, full Hebrew bidi/font comparison and independent pre-handoff source hash remain open. No cause is established for the retained visible Hebrew weight difference.

RICH-02 remains PARTIAL. Actual tiny PDF/archive and Hebrew81-byte3×2RGB PNG retention are accepted in their scopes; two source image placements share one asset, and four original PDF references are now four readable non-overlapping chips in1102. This is not the original64×64RGBA F-PNG, F-PDF3 or F-ATTACH24 native cohort, nor actual attachment opening. PDF attachment-open01 stopped on optional AXSubrole observation; corrected02 completed general observation, then refused the PDF row selection as obscured before any input/link query/press. The new desktop image adds visibility evidence only. No PDF-page-open credit, pre-AppIntent temporary-file hash, or repair of the historical PDF CLI gap is claimed.

RICH-03 remains NOT_RUN: actual locked/scanned/unsupported-content outcomes and explicit limitations without premature ACK remain unqualified.

No new converter defect was established by this bounded review. Existing native/visible/source-handoff gates remain the concrete missing evidence. Accepted fixtures, protected Append67, completed imports, uncertain writes and current DC2C claim must not be repeated to manufacture that evidence. No new parser or general audit campaign is proposed.
