# Notebook embedded lifecycle — native acceptance, 9 December 2026

## Result and scope

**190/190 actual XCTest cases passed** at exact Notebook source `d91f55cab59ba972492dd8bd9f3e0a00154107c3`, tree `2a02dd20af138243c4d5e5bd365ada05d9f94dc1`. Native Swift test exit was 0. All 409 exported source files retained their expected bytes and modes. No test was skipped, missing, retried inside this result, or replaced by a weaker assertion.

The job ran 2026-12-08 23:43:28–23:45:33 UTC (9 December 01:43–01:45 Asia/Hebron), using Xcode 27.0 (27A266a) / Swift 6.4. Test execution took 73.593 seconds after one build and actual XCTest discovery. Discovery identified the original `VersionCopyTests` class in `VersionHistoryTests.swift`; filenames were not used as a substitute for registered class names.

| Actual suite | Passed |
| --- | ---: |
| CopyFileTests | 20 |
| EditorSDKDraftLifecycleTests | 6 |
| EditorSDKTests | 17 |
| FileChangeTests | 18 |
| FileUndoTests | 14 |
| NoteDocumentTests | 47 |
| NotebookEmbeddedContentDuplicateTests | 3 |
| NotebookEmbeddedContentLifecycleTests | 8 |
| NotebookEmbeddedContentPendingInputTests | 1 |
| NotebookEmbeddedContentTests | 14 |
| VersionChangesTests | 12 |
| VersionCopyTests | 12 |
| VersionHistoryTests | 18 |
| **Total** | **190** |

This qualifies the native component paths for original document persistence, conflict snapshot ownership, delayed input, navigation/close admission, copy identity remapping, atomic save/reopen, version history, and the editor SDK tests at this exact source. The original Hanlin renderer, full Notebook application, iOS background lifecycle/Undo gestures, seven interactive MiniApps scenarios, cross-application acceptance, physical devices, signing and TestFlight remain separate gates. Later native Undo changes are not covered by this result and have their own targeted gate.

## Earlier failure retained and explained

The earlier run at `2a49ce0a59645da2131a9e6e91725f01be434021` compiled but failed in original CopyFileTests: nil private-pasteboard reads, paste refusal/sidebar timeouts, then SIGTRAP at CopyFileTests.swift:347. Exit 1 and the original failure log are retained. Remaining suites were not reached; this was not a claim that every requested case failed.

Independent diagnosis showed that the Sentinel command was uid 501 in the **System** launchd bootstrap, while the existing pasteboard service belonged to **gui/501**. The CopyFileTests and Workspace+CopyFile implementation blobs were unchanged from product `8cd13b0615b518b6c94afe83f7ff478a07c76187`. The correction used the existing, byte-identical GUI job helper (SHA-256 `14a1b02176d8cfeaab8f7cad00691ac52f6c89ff1a9c0334a29745b8780c95ca`) to submit an isolated ordinary-user LaunchAgent. The successful process verified Aqua / manager UID 501. No TCC, ACL, credentials, OS limits, original assertion or failure log was changed.

The failed run and passing run have different exact source identities; their manifests and change-impact receipt are retained separately. The passing run executes the same failed original CopyFile cases together with the current affected source closure.

## Evidence and recoverability

Raw failure log SHA-256: `2b95aa51ad52eee03ba48c9421c8698d763d2acfe299ed03bc86bb5b02222ce3`.

Raw passing native log SHA-256: `6b6f16d7ff6c0966e15c910ea940e83ae6588724a9aa149dc89ea192b5ecdea4`.

Closed immutable packet: `notebook-native-lifecycle-d91f55c-evidence.tar.gz`, 5,588,011 bytes; SHA-256 `c206f57d2fdbd964715742967ef64452615b4ee9773f2e400e327acb80d1dcc5`.

Encrypted location: `dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/native-lifecycle-d91f55c/notebook-native-lifecycle-d91f55c-evidence.tar.gz`.

Upload/readback and fresh restore completed at 23:59:46 UTC. All 29 indexed payloads were verified for SHA-256, size and permissions after restore. They include both original source packets/manifests, both raw results, build/discovery/native logs, original GUI helper, launch receipts, terminal readback, the independent diagnosis, and the exact failing process crash report. A second independent packet/payload verification succeeded on the development server. Source trees and active build caches were retained.

The adjacent Evidence directory contains the reviewable native results, actual test inventory, raw logs, runners and archive receipt. The full crash and source packets remain in the immutable archive.

## Coordination and release status

Conversation `conv-f19b6fc77c8943949985c2d70c6f8cf0`; root owns the integration worktree and this native cache. These changes are isolated on `integration/notebook-final-recovery-20261209-f19b6fc7`. Product/main and release ownership have not been taken over. Latest independently verified internal TestFlight remains Notebook 1.5.2 / 2026120702; this gate does not claim a new upload.

Timestamp correction for Asana QA comment `1221320161434583`: its server timestamp was 2026-12-08 23:21:15 UTC, corresponding to 9 December 01:21 Asia/Hebron. The hand-written 01:35 header was incorrect. Its source/log/archive facts are unaffected.

## Follow-up: original native Undo — 116/116 PASS

At exact source `eb753bf2230500b0a0ccc12a8179f482f590b941`, the targeted follow-up executed **116 distinct cases, all passing**, native exit 0, with all 410 exported files/modes unchanged. The job ran 2026-12-09 00:01:59–00:03:33 UTC (02:01–02:03 Asia/Hebron) in the same verified original Aqua/501 route. Tests took 20.363 seconds after one incremental build and runtime discovery.

The scope adds the original native Undo admission before text/file replay, first-pending-input menu availability, and SDK post-replay document/delegate/load/manager fencing. The existing NoteDocument draft is updated only if it still matches the pre-replay source or already matches the editor; a callback that changes the document or independent draft cannot be overwritten/rebound by retired authority. The native UndoManager, reciprocal registrations, original SDK saved baseline, provider save/ACK and current storage authority remain original.

The 14 lifecycle cases include six new actual UndoManager/custom-delegate regressions. The other affected suites are CopyFile20, EditorSDKDraftLifecycle6, EditorSDK17, FileUndo14, embedded-content14, pending-input1, VersionCopy12 and VersionHistory18. Their total is116. These are a targeted rerun, not116 additional unique cases on top of190. The unchanged NoteDocument47, FileChange18, duplication3 and pure VersionChanges12 cases reuse the earlier acceptance. iOS-specific code, gestures and scene-phase execution still require the iOS/full-application gate.

Passing native log SHA-256: `47748cc2073e6f509b40dfb25c0030d15658cc582e70ee83377c73ad115b8e6d`. The immutable evidence packet is2,846,896 bytes, SHA-256 `58dc9f952472335b0092eec5815f7e5aa340e893d6bd061155f05c826d2e731a`. Its19 payloads and raw native result were independently reverified on the development server. It includes the complete new410-file source export and the exact previous-source manifest, with the original190 archive referenced for reproducing the baseline. Encrypted offload and fresh nested restore completed at 2026-12-09 00:09:55 UTC. The follow-up packet and the exact recovered original Hanlin dependency share the closed immutable envelope below; local replicas remain preserved. Existing raw logs keep compiler whitespace unchanged.

### Closed original dependency and Undo evidence archive

Outer packet `notebook-native-undo-and-original-dependency-wave01.tar.gz`:3,538,181 bytes; SHA-256 `616ce19e1789aca686d30416ea10cc3b5bf6c426abb7af8d738415409fe86d1b`. Encrypted URI: `dev_archive_crypt:evidence/Notebook/conv-f19b6fc77c8943949985c2d70c6f8cf0/native-undo-eb753bf-original-dependency/notebook-native-undo-and-original-dependency-wave01.tar.gz`.

The original archive helper uploaded/read back the envelope and downloaded a fresh separate copy. Both inner packet hashes/modes, all19 native evidence payloads and the recovered original dependency were checked after fresh extraction. The dependency container hash is `c9ea5e0efcd5182793e8eef6cbc11b053e0d5a295c6475f00d172905577329fb`; its original Git bundle hash is `c698789c7187e613ce5bb9bea2f889d541767bac771e848038aa73be0e7c9dbf`. A fresh bare clone and git-bundle verification resolved exact original commit `c43082ca764fae39e3b4ebae644d93aa23a5070b`, tree `33cb36966d39a76f6e2e16db8d3f9adba75f77dd`, and the three original manifest/Button/Input hashes in its provenance. No other source/version replaced the unavailable original upstream URL. Earlier rate-limit failure receipts remain with the component owner and were not relabeled.
