# Notebook Hebrew 1.4.1 — Shortcuts discovery

- Build: 2026112902.
- Tested simulator source: `1cf1363697e8e82302a81df19929d496d3697cf3`.
- Device archive/IPA source: `aa9af6754eb8c3adaab0b4ca6198547a20113db7`. Changes from the UI-tested source: shortcut tooling/artifacts and the archive metadata path; no Swift behavior changes.
- Simulator build passed; actual system Shortcuts search and insertion test passed 1/1 with no skips. Previous failures retained. The prior repeated text in the system search field was identified by screenshot and corrected in the test.
- System linkd logs identified missing embedded framework metadata; after correction, indexing completed. The archive and signed IPA contain generated NotebookKit framework metadata and the discoverable AppleNotesSyncIntent.
- Signed IPA: 32,820,065 bytes; SHA-256 `2ec78b1fe35d558732c0c3641f0c127c2f83a3763b306c7684e83c81cbaf41c8`.
- New signed 25-/85-action workflows and SHA-256 manifests are in the [private draft](https://github.com/davidpovarsky/notebook-hebrew/releases/tag/untagged-cec3806c6bf228a2a276).
- The complete execution of a signed workflow against the owner's Apple Notes account and the physical iPad remains unverified. Neither a signed envelope nor successful action discovery proves an end-to-end sync.

## Actual system UI evidence

![Search finds Notebook's Synchronize Apple Notes](shortcuts-discovery-evidence/shortcuts-discovery-search.png)

![Action inserted into Shortcuts editor](shortcuts-discovery-evidence/shortcuts-discovery-inserted.png)
