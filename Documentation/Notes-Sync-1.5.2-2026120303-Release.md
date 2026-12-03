# Notebook 1.5.2 / 2026120303 — release and acceptance record

## Current status

**Candidate source prepared; final native preview acceptance, archive/signing and TestFlight delivery are pending.** This record does not claim that build 2026120303 has been uploaded or made available to testers. The last independently verified delivered build recorded in the user guide is 2026120301.

The normal Notebook candidate integrates the upstream outline/table/menu updates, managed Notes import destination, compact synchronization settings, bounded native note previews, and separate updateable Sync/Resume installation destinations. Source `d513d0e` adds the native preview commit path through the originating row menu. The explicit regression that taps the preview and verifies the exact note remains required. The independent Notebook × Pinkha storage experiment is excluded.

## Exact candidate

| Field | Value |
| --- | --- |
| App version / build | **1.5.2 / 2026120303** |
| Candidate product source | `10df74a0b2e0f919d2d32057720a1ab2febf3386` |
| Candidate source tree | `640975bd49431eda27c6c72506754329035a5b11` |
| Integration branch | `integration/upstream-product-release-20261203` |
| Signed IPA source, bytes and SHA-256 | **PENDING — fill from the new exact-source export receipt** |
| Signed archive and export verification time | **PENDING** |
| Bundle/profile signature checks | **PENDING for this candidate** |
| App Store Connect app | `6840483652` |
| Existing internal tester group | **בדיקה**, `87e4847f-6797-4b45-af74-739901d9e8df` |
| App Store Connect build ID | **PENDING — record only the exact uploaded build** |
| Upload / processing / group verification | **PENDING** |
| Final encrypted IPA/archive readback receipt | **PENDING — the superseded IPA backup below is a separate artifact** |

The release helper derives archive/export/validation locations from the first twelve characters of the exact source SHA. Final receipts belong under `10df74a0b2e0` when this candidate remains the product source. Keep the source recorded inside the signed IPA receipt distinct from later test-only or documentation commits.

## Build number and source continuity

The final release attempt uses **2026120303**. At **14:52:59 UTC on 3 December 2026**, App Store Connect returned no 2026120302 build but an **AWAITING_UPLOAD** record, `1efc37e0-4144-4def-8772-17aae4449e64`, created at **13:12:40 UTC** by the earlier preflight validation, with no uploaded date. The corresponding 2026120303 build/upload queries were empty. Preserve the existing record and the duplicate-upload guard; the observation is not proof that either candidate was delivered.

Git comparison of `d513d0e` to `10df74a` is empty after excluding documentation and `Config/Shared.xcconfig`. That configuration changes exactly `CURRENT_PROJECT_VERSION = 2026120302` to `2026120303`; `MARKETING_VERSION = 1.5.2` is unchanged. Native behavior tests remain attributed to `d513d0e`, while the new archive, IPA and Apple receipts must identify `10df74a`. [Historical 0302 candidates and reservation](Notes-Sync-1.5.2-2026120302-Release.md).

## Verification ledger

| Gate | Observed result | Receipt / remaining action |
| --- | --- | --- |
| Version and source identity | Verified in Git: 1.5.2 / 2026120303, exact source and tree above | Bind the new archive and IPA to that source |
| Shortcut catalog native tests | **8/8 PASS** on the preceding candidate, reported by the release owner | Catalog code/tests are unchanged; attach the original native receipt |
| Sync UI — iPad English / Hebrew | **PASS**, 53.296 s / 41.198 s, on source `55978de` | Product and test blobs unchanged in the new candidate |
| Sync UI — iPhone English / Hebrew | **PASS**, 40.545 s / 31.177 s, on source `55978de` | Product and test blobs unchanged in the new candidate |
| Sync visual review | Seven captures per device reviewed, reported by the release owner | Attach the existing iPad/iPhone capture references |
| Native preview tap, exact-note commit and Open action | **PENDING on corrected source `d513d0e`** | Preserve the prior failure; record final test source, destinations and results |
| Other reused native engine/regression evidence | **PENDING final evidence binding** | Identify unchanged product paths and original runs; selective reruns are not a clean full-suite pass |
| New signed IPA identity, profiles and signatures | **PENDING** | Fill from `ipa-verification.json` for the final product source |
| App Intents and English/Hebrew exported resources | **PENDING for the new export** | Bind both audits to the new archive/IPA |
| Published commit-pinned manifest and signed files | Release owner verified HTTP 200 and both artifact hashes on **3 December 2026, 14:19 UTC** | Preserve the download receipt; artifact bytes are unchanged |
| Stable catalog on `feat/hebrew-localization` | **PENDING canonical publication** | Re-fetch the stable URL after publication and compare the catalog |
| Apple pre-upload validation | **PENDING for the new exact IPA** | Older candidate validation is not transferable |
| Upload | **PENDING** | Record exact upload receipt and timestamp |
| Apple processing | **PENDING** | Independently observe the matching build as VALID |
| Existing tester-group availability | **PENDING** | Independently observe the exact build in group בדיקה / IN_BETA_TESTING |

[App Store Connect](https://appstoreconnect.apple.com/apps/6840483652/testflight/ios).

### Evidence reuse between 55978de and d513d0e

The complete source difference contains two product files, `UI/Menus/SystemMenus+UIKit.swift` and `UI/iOS/NoteContextPreview.swift`, plus `NotebookUITests/SystemMenuTests.swift`. Synchronization UI and catalog behavior were not modified by this preview fix.

| Unchanged path | Git blob in both sources |
| --- | --- |
| `Packages/NotebookKit/Sources/NotebookKit/UI/AppleNotesSyncSettings.swift` | `fe9e97330ae2c8e32ebccb7fe9d758c9e6f98185` |
| `Packages/NotebookKit/Sources/NotebookKit/Files/NotebookShortcutDistribution.swift` | `c57fd0d543b07898dbcf9a566d14edaf20700b03` |
| `NotebookUITests/NotesSyncWave3UITests.swift` | `bebdb3bf0c5e7df7bfb19c060bceacbd184f17a9` |

This permits specific prior sync/catalog evidence to be attributed accurately. It does not validate the changed preview implementation, new archive or Apple delivery.

## Superseded signed candidate

Source `55978de03b6e0eab7792c0c507baaf633be12a2f`, tree `a4c62e4ea0e9c41ab460528c06592debf1ced348`, was signed as **1.5.2 / 2026120302** but **not uploaded**. Its IPA was **34,304,908 bytes**, SHA-256 `5aa34b077f17be8ccd73f582e7014275aecc98765e9364e4623399f0d86a3bf9`, with five bundle/profile signature checks passed.

Native acceptance then found that tapping a regular-row preview dismissed it without opening the selected note; the explicit Open action passed. The release owner superseded that candidate and retained the exact-note tap assertion while correcting the native commit path.

The superseded IPA's encrypted backup/readback was reported verified at **14:36:52 UTC on 3 December 2026**, with the same SHA-256 above; source receipt `559archive-storage-20261203.json`. This receipt preserves that candidate. It does not establish backup, signature validation, UI acceptance or TestFlight delivery of its replacement.

Retain the `archives/55978de03b6e`, `export/55978de03b6e` and `validation/55978de03b6e` evidence independently. Do not overwrite its paths or copy its success statuses onto the new candidate.

## Shortcuts delivered with this candidate

| Shortcut | Exact signed artifact | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Notebook Notes Sync | [Fix3](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/1df78577ebab53b30034e84b3fae376626d31f0b/Tools/Shortcuts/Releases/1.5.2-ipadfix3-20261203/Notebook%20Notes%20Sync.shortcut) | 37,427 | `8643e19a471b9c4d81c7fa76d33e121ddc48dfd9e609b9c6b030e2d18364c44f` |
| Notebook Notes Resume | [Standalone signed Resume](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/a61b57512bd35696d5483d2ea52b52b970fb7d42/Tools/Shortcuts/Releases/1.5.2/Notebook%20Notes%20Resume.shortcut) | 22,709 | `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d` |

Resume was extracted byte-for-byte from the verified 1.5.2 ZIP; its signature and workflow are unchanged. Fix3 source verification matched the generated source, retained the durable ACK/checkpoint envelope, and found 167 actions with zero dangling references. The 12 existing base Shortcut contract tests passed; these are separate from native device execution.

The app reads [the stable catalog](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json). Compatibility, URL validation, cached fallback and rollback are described in [Shortcut distribution](../Tools/Shortcuts/Distribution.md). Changing this catalog updates installation destinations without a new app binary; it does not silently replace installed Shortcuts or automations.

## Separate acceptance still open

- **Real iCloud sharing/install links:** no verified iCloud URLs are present in the catalog. The current destinations are signed-file downloads. The read-only Mac probe found the Sync shortcut, no exact Resume entry, and unresponsive UI automation; it did not prove that the Apple account is signed out. [S08 installation follow-up](https://app.asana.com/0/1220940805360104/1221117167899861).
- **Physical iPad Fix3 and background/lock acceptance:** not established by simulator tests or TestFlight availability. Keep the device gate open until observed. [S11](https://app.asana.com/0/1220940805360104/1220975988582793).
- **Fix3 content boundary:** plain-text fallback may lose formatting. The iPad alternative does not export WebArchive/PDF, and successful ACKs cannot prove export of content unavailable to Shortcuts.
- **Upstream contributions awaiting maintainer feedback:** tracked independently; this fork release is not proof of upstream acceptance.

## Earlier evidence

The [1 December 1.5.2 / 2026120102 release record](Notes-Sync-1.5.2-Release.md) retains its original native PDF, checkpoint, upload and archive receipts. Its 127-action Shortcut and old IPA hashes describe that historical delivery. They must not be substituted for Fix3 or the candidate recorded here.
