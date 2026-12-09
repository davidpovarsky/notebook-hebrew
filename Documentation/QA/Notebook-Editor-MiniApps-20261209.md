# Original Editor SDK and native inline-content acceptance — 9 December 2026

Conversation: conv-f19b6fc77c8943949985c2d70c6f8cf0. Root owns the combined native gate; A restored the original SDK, B implemented the native inline seam, and A independently reviewed the generic factory boundary.

## Executed result

**EXECUTED_PASS: 36/36 on bab26b4a8d7166270ee3d31d9c63f0d2411ca879.** This consists of the original EditorSDKTests17, EditorSDKDraftLifecycleTests6 and NotebookEmbeddedContentTests13. The 403 source inputs matched their pre-run manifest after execution. XCTest reported zero failures; test execution took about2.46seconds, the complete native job36.42seconds. Mac1, Apple Swift6.4, Xcode27.0 build27A266a, macOS27 arm64.

The new cases exercise the actual original TextKit geometry and NoteDocument coordinated persistence, including disk close/reopen, held native writes without a durability receipt, two independent instances, CAS/replay, exact Unicode byte identity, invalid/foreign/duplicate identities, code-literal inertness, limits, opaque fallback and old callbacks after authoritative Undo/document switch. Test payloads are fixtures. They do **not** qualify the Hanlin interpreter, AI, full app UI, physical devices or deployment.

Raw accepted log SHA256: f5e2f88fd387ea4025218e242117c0d85a14fbd83edf0023df8c4b20d0b9de36. Original command, all exact test names, source hashes, environment and before/after result are in Notebook-Editor-MiniApps-20261209-Evidence/evidence-02/. The accepted source manifest is retained in inputs/SOURCE-02.json.

## Preserved initial failure

The first run on3aa1959c970eaa3f9ddb384279db12e92628ae9d compiled NotebookKit but failed compiling one new test because it called endMove() instead of the existing endMove(to:). Zero tests executed. Its full original log SHA256 is6cb0a0588a7b30b130fe388fccc3f959fa75c9c943eaf35c823e69527659f901 and the failed run is retained in evidence/. B's f5ac2d483fed2ff79f15551074d23febb595f4de changed only that call to endMove(to:nil). The same36 tests ran again; the held-write/no-ACK assertions were not weakened.

## Archived and independently restored

The closed packet includes both original source tarballs, both source manifests, original runners, raw failed and passing logs, result files and storage plans. It is5,513,723bytes, SHA256:

0b0ea6f5692e6b07803c5c0d3da756e9c56bc7ae0174bcce8817ae1f10595c8f

Encrypted object:

dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/editor-sdk-bab26b4/notebook-editor-bab26b4-native-evidence.tar.gz

The original archive helper completed upload. A separate fresh restore matched the full archive SHA and all17 payload hashes/modes across18members at2026-12-08T23:00:49Z. A subsequent GCP transfer independently verified the archive and every payload. ARCHIVE-VERIFIED.json, GCP-VERIFIED.json and PAYLOAD.json preserve this evidence. The Git evidence folder compresses raw logs without changing their original provenance; the source tarballs remain in the encrypted packet and both native/GCP evidence locations. No active source or evidence was deleted.

## Later changes and open gates

This is a source-bound component receipt, not a pass for every later integration commit. Independent review identified synchronous factory reentry; fix6201ce5be52adcdf89972ec56c48fbb971e0c724 adds post-factory revocation and a new regression. That new14th case and later pending-input/conflict/navigation/copy work require their own affected acceptance. The original36 result must not be relabelled as execution on a later source.

The original public Hanlin SDK is pinned separately ate3a9e1f656647fb6c3f9608617e90df87569188a. The live rich-document API currently lacks an explicit network/media acquisition boundary, despite accepting a capability profile; the original owner question is1221302992104434/story1221303713110845. The first consumer must remain guarded until the original library provides and qualifies that boundary. Actual renderer input, multiple mounted instances, seven user-requested examples, full-screen transitions, UI screenshots, original AI/shared-store assembly and TestFlight remain open.

No new full-app archive, IPA or upload is implied by this component result. The last independently verified TestFlight version remains1.5.2/2026120702.
