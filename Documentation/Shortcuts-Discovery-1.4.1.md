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

## TestFlight processing rejection and replacement

Build 2026112902 (delivery ee8563e4-49ce-47cb-bfe8-bc602cdfa5c2) uploaded successfully but the buildUploads record later reported FAILED with two 90626 Invalid Siri Support errors. Siri phrase keys containing Apple are prohibited by the server; the action's name and identifier did not cause the reported rejection. The replacement build 2026112903 removes Apple from both invocation phrases and their localization keys while retaining the action title, ID, parameters, and framework packaging fix. Source: `2964570f0d29d0cfd75580cc708cc73be7cb727f`.

The final-device delivery gate must check the actual buildUploads state and errors, not only successful altool transfer or the builds collection. Build 2026112903 availability is not established until App Store Connect returns a VALID build and confirms internal testing access. Existing signed shortcut artifacts keep the same intent contract.
