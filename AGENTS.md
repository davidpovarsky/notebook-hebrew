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
