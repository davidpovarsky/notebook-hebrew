# Notebook development instructions

## Product and source quality

Preserve Notebook's original visual language, navigation, controls, typography and spacing. Extend the existing settings instead of creating a separate competing interface. Support Hebrew and English, RTL/LTR, accessibility, light/dark appearance and system language selection.

Keep source modular and clean. Preserve the upstream remote and license. Prefer focused changes at integration boundaries. Do not copy reusable library implementation into host-specific code.

## Notes synchronization

The import/synchronization engine belongs in the reusable NotesSyncKit Swift package. It must support Notebook now and adapters for Anytype or other hosts without importing Notebook UI. The original iTorahShortcutsKit is the notification/Shortcuts trigger implementation; use its pinned package and generated host bindings.

The Shortcut is a minimal bridge to Apple's Notes actions: gather supported metadata, request one batch, convert only selected notes, hand files to Swift, persist the acknowledged checkpoint and process supported outgoing operations. Swift owns identity, scheduling, storage, retries, conflicts and progress. Default batch limit is 100 notes; smaller batches may be used for resource bounds.

The app ledger is authoritative. Only durable commit produces an ACK. Preserve journal recovery, content-addressed attachments and local conflict versions. Retry must not duplicate a logical import. Invalid/corrupt/mismatched checkpoints are recovered from verified ledger state or rejected explicitly; never silently reset. Do not infer immutable identity from list index or creation timestamp alone.

Concurrent triggers must not produce competing writers. A stale heartbeat is not proof that an external Shortcut has ended. Do not auto-release an uncertain outgoing write. Keep inbound cursor and outbound operation receipts separate. No automatic deletion or full-body replacement in Apple Notes.

Live Activity shows committed counts, current stage and last real update with supported state-transition animations. Preserve note privacy on the lock screen. Resume validates the session and lease before dispatch. A notification being queued is not proof of Shortcut execution. Provide the same status and safe controls in the app when Live Activity is unavailable.

## Execution and release

The user authorized implementation, fixes, Git publication and a new signed TestFlight build for this wave on 2026-11-29. Continue authorized work without redundant permission prompts. Do not expand this into unrelated account/security changes or public App Store submission.

Use isolated worktrees with one accountable owner per file/task. Canonical edits/Git are on Google Cloud `development-server` under `/mnt/development/projects`; the old Oracle server is retained only for its existing services and scoped recovery. Apple SDK compilation, simulator tests, signing and TestFlight use the existing Scaleway Mac. Reuse compatible source/caches and prior evidence; run each new required check once with an owner. Preserve signing material, active work and release/test evidence during any bounded storage cleanup.

Record exact source SHA, toolchain, command, tested behavior, exit status, logs and artifact hashes. Require actual App Intent discovery, focused durability/concurrency/boundary tests and signed archive validation. Verify App Store Connect upload completion, build processing VALID and existing tester-group availability independently. Preserve the framework App Intents metadata packaging fix and Siri invocation phrase guard against 90626.

Keep physical iPad/background/locked acceptance separate from simulator and upload evidence. Never mark a missing device gate passed. Update the existing Asana wave-3 tasks with concrete receipts; all completion claims must match observed evidence.

See agent.md for the entry point and Documentation/Notes-Sync-Wave3.md for the implementation contract and release record.


## Unified documents and original modular editors — 2026-12-01

Otzaria/Maktabah, Notebook and Pinkha/Anytype share one versioned document infrastructure. Editor selection and document storage are independent. Reuse the original Unified Documents SDK/store, NotesSyncKit, Hanlin MiniApps libraries and original editor implementations; do not create a parallel engine, imitation editor or copied host-specific SDK implementation.

- The shared SDK has one contract owner (PRO-02 for the current operation). Pin the exact package/schema version and dependency SHA; cross-project changes require an explicit recorded contract handoff. Notebook owns its original editor package/NotesSyncKit; Pinkha owns its original native editor/store; Otzaria owns its annotation/source adapters. PRO-03 owns coordinated integration and release for this operation.
- Preserve a stable logical document identity scoped to its authenticated account/workspace. Use original revision/CAS, durable acknowledgement, journal/outbox and consent rules. A preference change never migrates data, creates an independent unsynchronised copy, grants access or replaces a database.
- Original editors are injected providers over the same document/session. Report actual capabilities. Unsupported rich/opaque blocks, attributes, attachments, source metadata and relationships must survive edits byte-exactly where the original contract requires it. Never substitute a text preview for canonical rich content.
- Switching editors, windows or apps must retain the unsaved draft before retiring the previous owner; failure/cancellation must retain or restore it. Respect async drain/fencing and any uncertain original write. A fake UI or disabled dependency is not an implemented editor.
- Torah source links retain original stable backend/work/semantic identifiers, locator and text-selection provenance (including UTF-16 ranges and source version where available). Titles and URLs are display/transport, not source authority. Reopening must validate the original source and must not jump to unrelated content.
- Existing local/encrypted notes, IDs, history, CloudKit and Anytype links remain intact. Shared enrollment is explicit, gradual, idempotent and reversible. The managed storage experiment without E2EE stays on isolated experiment branches and data routes; production adoption and existing-data migration require the full acceptance and appropriate transition approval.
- Use one writer per worktree and one execution owner per shared check. Reuse accepted evidence only for matching code/dependencies/configuration/toolchain and tested behavior. Full-product acceptance requires the actual original built apps and real UI evidence; component tests or a detached SDK cannot establish three-app success. Keep unavailable physical-device gates open.
- Preserve each product's original design, Hebrew/RTL and LTR, accessibility, dark appearance, adaptive sizing and original supported platforms. SDK documentation must state installation/version, capabilities, lifecycle/storage contracts, migration and remaining platform gates.

Coordination master: https://app.asana.com/0/0/1221057340293893 . Shared handoffs: /mnt/development/projects/evidence/unified-documents-pro-20261201/ . Development source is on Google Cloud; Apple builds/signing use the existing Scaleway Mac. Preserve Development Archive and all other active work.
