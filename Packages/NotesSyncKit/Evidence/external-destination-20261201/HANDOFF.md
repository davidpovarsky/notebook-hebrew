# PRO-01 — NotesSyncKit external native destination

## Exact source and ownership

- Base: `5a9436712a945fd3437b9f3b967fa4f559df2980`.
- Feature: `5351d5c6fca28207906757d40f28210ff282afac`.
- Final code: `8b56f848117f6cb5d540922a0e42cabfb8b7a694`.
- Final package tree before evidence-only changes: `ceed8df68dbffbeb435bac7a2202f5be36cd187d`.
- Branch: `agent/pro-01-notes-shared-destination-20261201`.
- Google worktree: `/mnt/development/projects/notebook-pro01-notes-destination-20261201`.
- Reporter: `PRO-01-notes-destination`, conversation `conv-3b3f1c5888e048daa80dd707b6a202fc`, Heartbeat run `chat-43a65f26b3f648a19fb912ff2ef6fbd6`.

The parent PRO-01 integrates and publishes these commits. PRO-03 owns final merge/release. No TestFlight upload or deployment was performed by this worker.

## Implemented boundary

`NotesSyncExternalDestination` adapts the existing native document authority. `NotesSyncEngine.init(externalDestination:stateFolder:)`, `commitExternalBatch`, `recoverExternalBatch`, and `sourceID(forDocumentID:)` reuse the existing scheduler, claim fences, controls, outbox and ACK ledger. The native provider owns atomic source binding, logical/native/projection IDs, CAS, opaque blocks, assets and durable operation recovery. No native runtime, importer, document body cache or storage format was copied.

External state and session schemas are 3, explicitly bound to provider/account/workspace/space/source namespace. Local state-v1 and performance journal-v2 are unchanged. The same normal local initializer remains source-compatible. The `destination` property is now optional (`nil` externally), with `localDestinationURL` as an explicit accessor. The sole repository property consumer, `NotesSyncBatchTests.testConcurrentPrepareCannotIssueSecondWriteLease`, now unwraps it; no NotebookKit or Pinkha property consumer was found.

Prepared operation metadata persists ID/hash, prior native CAS references and asset digests before dispatch. No await holds flock. Verified native receipt persists before the reference cache and final ACK. A lost ACK or crash can recover without another mutation; unknown results keep the lease. Retrying an authoritatively absent operation needs the existing explicit previous-run-ended confirmation and identical original input/ID/hash. Cancellation cannot retire uncertain native writes. Separate `localDurable`, `verifiedReadback`, and `remoteReplicated` levels are enforced without upgrading a receipt's meaning.

The existing outbound create/append engine uses verified logical references and remembered timestamp ambiguity instead of file paths. No source deletion, whole-body replacement or outbound attachments are introduced. External checkpoint metadata is capped at the existing 32 MiB read bound before writing; oversized intent metadata never reaches the provider.

## Native evidence

All runs used Scaleway Mac, user m1, Xcode 27.0 build 27A266a, Apple Swift 6.4 (`swiftlang-6.4.0.34.1`), arm64 macOS 27.0. They used `--jobs 2`, one isolated mutable SwiftPM cache, exact source manifests and no simulator. The 10,000-note writer was not rerun.

| Candidate | Scope | Result | Total elapsed | Log SHA256 |
| --- | --- | --- | --- | --- |
| `5351d5c6fca28207906757d40f28210ff282afac` | 12 new external destination cases + 11 relevant local batch/cancel/journal regressions | 23 tests, 0 failures, exit 0 | 216.093338333 s, including initial module build under observed host load | `4d2d185c205b830e3c51174f0523571fd6b7084c0cd215bb7e6e64d5d9a54708` |
| `8b56f848117f6cb5d540922a0e42cabfb8b7a694` | 13 external cases including encoded-metadata bound + 2 local serialization/replay cases | 15 tests, 0 failures, exit 0 | 18.010291542 s with reused compatible cache | `e00121633406d40d34e85f5c6abb54157a8c795f60a25146e2ce4d77e1fa3a33` |

The first run's unchanged local finisher/control/journal evidence was reused after the narrow external-only size guard; the second run verifies the final code. The totals overlap and must not be advertised as 38 unique tests. The test authority is a deterministic fixture, not the Unified Documents native runtime. These are component acceptance results, not full shared sync or physical-device acceptance.

The 13 external cases cover native IDs/assets/UTF8/existing outbox, exact ACK replay and cold reopen, native commit followed by lost response, durable receipt before local ACK failure, suspended native await without flock, reentry and uncertain cancellation, unchanged operation IDs/hashes/CAS bases on explicit retry, capability and ACK-level refusal, missing asset receipts, local/scope fallback rejection, session revocation, identity-preserving update, corrupted prepared hash, timestamp collision before the next import commits, and oversized checkpoint metadata. Some cases cover multiple boundaries.

Raw commands, source SHA/tree, toolchain, timestamps, status, source manifests and unedited logs are under `5351d5c/` and `8b56f84/`. File hashes were verified after transfer to Google. `transfer-receipt.json` identifies the 5,812-byte immutable evidence archive, SHA256 `7e03d20105090e44a0e3ac571e1597192dda35ea5744d90423ef5db1a0f0f60e`.

## Integration requirements and open gates

1. PRO-02 must supply verified atomic `(scope, sourceNamespace, sourceID)` binding and recovery by the exact operation ID/hash in the native authority. Current creation recovery in one persisted SDKDB is not a general cross-host source-binding guarantee. The new route remains capability-gated until this exists; never emulate it with a process-local dictionary or another import store.
2. The host reuses Notebook's existing export parser/converter. `AppleNotesSyncEngine.batchNotes` is still host-internal; expose/reuse that implementation through an owner-approved bridge rather than copying it into another app. This worker did not change NotebookKit-owned files.
3. The provider must preserve rich/unknown blocks and handle imports as targeted projections. Unsupported title/body/asset operations must refuse before ACK. The current shared native asset ceiling is 4 MiB per upload; no silent truncation/fallback is allowed.
4. Engine/session authorization must be checked by the provider at native mutation time and revalidated on return. A changed authenticated generation must not produce local success from a late callback.
5. No physical iPad/background/locked/network or three-app mounted acceptance was performed by this worker. PRO-03 owns those gates and final release. Legacy local storage remains independently available with its original state folder.

## Archive outcome

An existing archive-helper status attempt timed out after 10 seconds. One bounded encrypted `put` attempt then failed with Google Drive HTTP 403 `RATE_LIMIT_EXCEEDED` / `rateLimitExceeded` (helper exit 2, 2026-12-01T15:03:09Z). No remote readback or archive success is claimed. `archive-run.json` and `archive-put.log` preserve the exact failure. Evidence remains on Mac and verified Google/Git paths; no source, caches, artifacts, permissions or credentials were deleted or changed to work around the quota.
