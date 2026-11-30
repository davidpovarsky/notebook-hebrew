# Managed documents: isolated shared-folder feasibility spike

**Status:** portable experimental source only. This is not wired into either production application. The Linux test uses independent probe processes, not Notebook/Pinkha app instances. The Apple NSFileCoordinator path is unbuilt. The shared folder is assumed trusted and already authorized; no server ACL, login, App Group entitlement, cloud sync, hostile filesystem race safety, attachments, rich-block conversion, rename-stable ID, durable version history or existing-user migration is proved. Do not enable this with real notes.

Asana: https://app.asana.com/1/1219597879016953/project/1220940805360104/task/1221023840458267

## Reproduce

From this folder on Linux with Swift 6 and Python 3:

    swiftc -swift-version 6 SharedDocumentKit.swift Probe.swift -o /tmp/shared-document-probe
    python3 acceptance.py /tmp/shared-document-probe

Run 2026-11-30, Swift 6.2.1, x86_64 Linux sandbox: 8/8 controls PASS. Exact source SHA-256:
- SharedDocumentKit.swift c741a84129b3f83efb27242913801b194f8be5b1ec9438a64439327ef08d15fc
- Probe.swift 7741537fd3b2fb05267d96e2afea7e21db3a1a31844ee7656c4fb652f0b789f6
- acceptance.py b3ff74164402ccba77a920ac439c7b236a35d9d47dd4e3f334869c10e89e75db

This adapter reads/writes a single ordinary UTF-8 Markdown/AsciiDoc file; it does not introduce a second database or sync engine. It refuses stale byte snapshots and unsupported paths within its trusted-folder model. It is solely a local interoperability spike. Do not mistake Base64 probe arguments for encryption.

## Production investigation

Notebook source baseline 0d8d8a24062318feb566ea2f75668fa7c734773d already uses NSFilePresenter/NSFileCoordinator (NoteDocument.swift) and NotesSyncKit. Pinkha baseline e8d6a83ef292b31a9f3c5de7efff3bbb87860393 has AnyEditorDocumentStore with authenticated workspace, lease, conditional block write and version readback. Keep those existing mechanisms.

A retained local native SDK checkout at eb32b03f4e7549a8e5859529955e4592b2d12129 (dirty worktree; not proof of current Pinkha release pin) has internal object.PlaintextSpec and validateEncryptionClass. Its registered plaintext class is payloads.ChangeType only. Ordinary space.CreateObjectOpts has no plaintext flag. A safe new managed-document root class and explicit dataset allowlist need a source-pinned implementation and authorization checks through the existing Any runtime, not a global flip of ShouldBeEncrypted. Confirm actual SDK pin, create/derive, replay, signed change validation, metadata, attachments and server read access on disposable spaces. No changes to existing native encryption or runtime have been made.

Next: qualify Apple build and App Group rights; use Notebook's existing coordinated file storage for local proof; map common document identity/versions to the existing Any native store, prove actual plaintext native roundtrip and account isolation, keep normal secure transport and identity/signatures. Use one authoritative store for production, no uncoordinated mirror or silent conversion. Test real app create/edit/read in both directions, conflicts, offline/reconnect, crash/replay, attachment integrity and regression of encrypted spaces. Preserve the original formats and unsupported rich blocks.

Remote disk at initial inspection: Oracle ~227 MB, Windows C ~405 MB/G ~385 MB, Mac ~810 MB free. No heavy worktrees/builds, production data migration, TestFlight or merges attempted. All app and native engine acceptance gates remain OPEN.
