# Notebook 1.5.2 / 2026120303 — release and acceptance record

## Current status

**Signed candidate; final native acceptance and TestFlight delivery remain pending.** Product source `97c77a1405870f3ae97950983a885b95ba262b06` has a signed IPA and verified encrypted IPA/archive backups. Four focused native gates have passed. The latest continuous hold-to-Duplicate case failed on diagnostic source `9f980f4` in **233.880 s**: the owned drag began and no menu action or copy occurred. The release owner adopted the native long-press, release and fresh-tap acceptance described below; its real Duplicate result is still **PENDING**. Build 2026120303 has no verified upload or tester availability recorded here. The last independently verified delivered build recorded in the user guide remains 2026120301.

The normal Notebook candidate integrates the upstream outline/table/menu updates, managed Notes import destination, compact synchronization settings, bounded native note previews, and separate updateable Sync/Resume installation destinations. The signed source includes the originating-row preview commit path and native menu/drag ownership changes. Final acceptance must retain exact-note opening, cancellation, menu selection and ordinary drag coverage. The independent Notebook × Pinkha storage experiment is excluded.

## Exact candidate

| Field | Value |
| --- | --- |
| App version / build | **1.5.2 / 2026120303** |
| Signed product source | `97c77a1405870f3ae97950983a885b95ba262b06` |
| Signed product source tree | `b9ce59b70f65b94d023e05b7fee01766a6a242c2` |
| Latest closed diagnostic source | `9f980f4bff519188daa265a8bcec369de77103fd`; continuous hold-to-Duplicate failed, 233.880 s |
| Replacement native action-selection gate | **PENDING** — long press, release, then native Duplicate tap; exact harness and closed result must be recorded |
| Integration branch | `integration/upstream-product-release-20261203` |
| Signed IPA bytes / SHA-256 | **34,323,978 bytes**, `346fb197012411dc545a6cd2aec958df7e77cc93aceab190d7601d1b5fce11f0` |
| Signed archive / export | **VERIFIED**, 3 December 2026, **16:47:58.951865 UTC**; `ipa-verification.json` |
| Bundle/profile audit | **5/5 PASS**; version/build/team match, distribution entitlements, identity and required-entitlement preflight flags verified |
| App Store Connect app | `6840483652` |
| Existing internal tester group | **בדיקה**, `87e4847f-6797-4b45-af74-739901d9e8df` |
| App Store Connect build ID | **PENDING — record only the exact uploaded build** |
| Upload / processing / group verification | **PENDING** |
| Encrypted IPA / archive backups | **VERIFIED**, 16:59:40 UTC / 17:23:44 UTC on 3 December 2026; see the backup record below |

The release helper derives archive/export/validation locations from the first twelve characters of the exact source SHA. Receipts for the signed product belong under `97c77a140587`. Keep the source recorded inside the signed IPA receipt distinct from later test-only or documentation commits.

## Build number and source continuity

The final release attempt uses **2026120303**. At **14:52:59 UTC on 3 December 2026**, App Store Connect returned no 2026120302 build but an **AWAITING_UPLOAD** record, `1efc37e0-4144-4def-8772-17aae4449e64`, created at **13:12:40 UTC** by the earlier preflight validation, with no uploaded date. The corresponding 2026120303 build/upload queries were empty. Preserve the existing record and the duplicate-upload guard; the observation is not proof that either candidate was delivered.

Earlier candidate `10df74a` advanced the build number from 2026120302 to 2026120303 after the preview-commit change in `d513d0e`. Those are historical stages. The current signed product is `97c77a1405870f3ae97950983a885b95ba262b06`.

Git comparison of that signed source to diagnostic source `3f163b1b320e6595f85a937a48aaed883fb57519` changes only `NotebookUITests/SystemMenuTests.swift`; the product diff is empty. The rejected product experiment was reverted before this diagnostic source. Later diagnostic source `9f980f4bff519188daa265a8bcec369de77103fd` (tree `1654b6e253851613fe804971d87302c4cd501430`) and documentation integration `0c8883174f7c72296f62f6030fb5511184416ec3` differ from signed `97c77a1` only in Documentation and `NotebookUITests/SystemMenuTests.swift`; direct Git comparison again found no product difference. Record each native run against its actual harness SHA, and retain the signed product SHA for the archive, IPA and Apple receipts. Final acceptance is still pending. [Historical 0302 candidates and reservation](Notes-Sync-1.5.2-2026120302-Release.md).

## Verification ledger

| Gate | Observed result | Receipt / remaining action |
| --- | --- | --- |
| Version and source identity | Verified in Git: 1.5.2 / 2026120303, exact signed source and tree above | Preserve source identity separately from later test/documentation commits |
| Shortcut catalog native tests | **8/8 PASS** on the preceding candidate, reported by the release owner | Catalog code/tests are unchanged; attach the original native receipt |
| Sync UI — iPad English / Hebrew | **PASS**, 53.296 s / 41.198 s, on source `55978de` | Product and test blobs unchanged in the new candidate |
| Sync UI — iPhone English / Hebrew | **PASS**, 40.545 s / 31.177 s, on source `55978de` | Product and test blobs unchanged in the new candidate |
| Sync visual review | Seven captures per device reviewed, reported by the release owner | Attach the existing iPad/iPhone capture references |
| Native preview/menu/drag acceptance | **INCOMPLETE**: four focused gates passed; continuous hold-to-Duplicate failed on `9f980f4`, 233.880 s, after owned drag began | Native long-press/release/Duplicate-tap gate pending; preserve historical failures and bind the actual final harness/result |
| Reused source/regression evidence | **BOUND**: 50 unchanged paths and two named individual iPhone passes | `reused-source-evidence.json`; original phase exit 65 and failed hold/slide cases are retained |
| Signed IPA identity and profiles | **PASS**, exact bytes/hash and all 5 signed bundles verified | `ipa-verification.json` and `signing-preflight.json`, hashed below |
| App Intents metadata, unsigned archive | **PASS**: discoverable `AppleNotesSyncIntent`, framework metadata recorded | `final-unsigned-registered-actions.json`; static metadata evidence |
| Exported English/Hebrew resources | **11/11 bundles PASS**, zero string-table parse errors | `final-export-bundle-localization.json`, exact exported IPA |
| Published commit-pinned manifest and signed files | Release owner verified HTTP 200 and both artifact hashes on **3 December 2026, 14:19 UTC** | Preserve the download receipt; artifact bytes are unchanged |
| Stable catalog on `feat/hebrew-localization` | **PENDING canonical publication** | Re-fetch the stable URL after publication and compare the catalog |
| Apple pre-upload validation | **PENDING for the new exact IPA** | Older candidate validation is not transferable |
| Upload | **PENDING** | Record exact upload receipt and timestamp |
| Apple processing | **PENDING** | Independently observe the matching build as VALID |
| Existing tester-group availability | **PENDING** | Independently observe the exact build in group בדיקה / IN_BETA_TESTING |

[App Store Connect](https://appstoreconnect.apple.com/apps/6840483652/testflight/ios).

## Native menu acceptance and observed gesture routing

The closed `9f980f4` test, `NoteContextPreviewAcceptanceTests/testFittingNoteMenuHoldAndSlideDuplicates`, failed in **233.880 s**. The release owner's native trace showed a fitting iPad panel with all ten actions, the intended continuous gesture, and the owned `UIDragInteraction` beginning about **1.056 s after menu configuration**, while the contact was still within the preview. The menu ended without a Duplicate action or a new copy. This is a retained **FAIL**, not a successful action-selection result. The preceding `3f163b1` hold case also remains a recorded failure (**167.244 s**).

Apple's [WWDC19 session 224, Modernizing Your UI for iOS 13](https://developer.apple.com/videos/play/wwdc2019/224/), explicitly describes automatic coordination of `UIContextMenuInteraction` with `UIDragInteraction`: a person can transition into dragging before or after the menu appears without lifting the original finger. The observed transition is consistent with that documented route. It does not, by itself, establish that every part of the app's touch routing is correct.

The [UIContextMenuInteraction documentation](https://developer.apple.com/documentation/uikit/uicontextmenuinteraction) assigns menu interaction handling to UIKit. The [context-menu HIG](https://developer.apple.com/design/human-interface-guidelines/context-menus) distinguishes choosing a command, tapping a preview to open it and dragging a preview elsewhere. Apple's [Files guide for iPad](https://support.apple.com/en-tm/guide/ipad/ipadeb120505/27/ipados/27) describes touch-and-hold followed by tapping context commands.

The reviewed primary sources do not promise that the original held contact must select an action while leaving a draggable preview, and they expose no documented switch that gives that route priority while retaining the same drag interaction. This bounded documentation finding is **not a claim that continuous menu selection is impossible or universally unsupported**. The iOS 27 [`liftBehavior = .extended` API](https://developer.apple.com/documentation/uikit/uidraginteraction/liftbehavior-swift.property) changes initial lift timing and second-touch cancellation. [`allowsSimultaneousRecognitionDuringLift`](https://developer.apple.com/documentation/uikit/uidraginteraction/allowssimultaneousrecognitionduringlift) set to true cancels the drag when another gesture recognizes; its documentation also states a long-press exception. Neither documents persistent menu-action priority. The rejected `9279357` experiment remains rejected.

The release owner therefore adopted the following acceptance boundary for the requested native behaviors, with no product change:

- Long press presents the bounded, read-only preview and native FileActions menu.
- After the invocation touch is released, a fresh native tap on Duplicate must create the exact expected copy. The test retains all ten actions' fit/hittability, original and unrelated file bytes and modification dates, directory listing, strict menu dismissal and no-editor assertions.
- Exact-note preview opening, cancellation, native file dragging and existing row swipe/tap behavior retain their separate real-outcome assertions. Highlighting an action, dismissing a menu or observing a drag callback alone is insufficient.

**The replacement long-press/release/Duplicate-tap test is pending.** Record its actual harness SHA, device, duration, result and evidence when the native run closes. Historical continuous-Hold failures remain separate observations and must not be relabeled as passes. Apple validation, upload and TestFlight availability are also pending.

## Exact-source audit receipts

All five closed receipts below identify signed product `97c77a1405870f3ae97950983a885b95ba262b06`. They were read directly from `/Users/m1/builds/notebook-hebrew-release-20261127/validation/97c77a140587`; this documentation update did not rerun their audits.

| Receipt | Recorded time | Bytes | Receipt SHA-256 |
| --- | --- | ---: | --- |
| `ipa-verification.json` | 2026-12-03 16:47:58.951865 UTC | 5410 | `fb617dd0f3ac0c11d1c082a525a6a04b586f45afe90aea4fe64cabc48a534bac` |
| `final-export-bundle-localization.json` | 2026-12-03 16:48:00.166182 UTC | 12312 | `3afa4f0bd36da8297ca578fd4173c394f2ee96a0fe9b3c3944238ecad43038eb` |
| `final-unsigned-registered-actions.json` | 2026-12-03 16:47:43.637014 UTC | 5615 | `d4bfbb8b93e7ab79d1bcd0f887761a043fe54361abe4ed354e9241c7a2d0ccdb` |
| `signing-preflight.json` | 2026-12-03 16:40:59.063772 UTC | 1581 | `2d377d03070c50050b73896b0fd6f237cfea5a78875f4a4bedf1e807888a87d4` |
| `reused-source-evidence.json` | 2026-12-03 16:42:18.729857 UTC | 4988 | `da3634a4c1b7bb09d4aebcabe9765acc09f7f8daa1be39843a0b1d50c2e484ea` |

### Signing and export

`ipa-verification.json` records verification at **16:47:58.951865 UTC**, the exact IPA size/hash above, and `unsignedArchivePreserved: true`. The signed archive is `archives/97c77a140587/NotebookSigned.xcarchive`, and the IPA is `export/97c77a140587/Notebook.ipa`, under the release root.

All **5/5 signed bundles** report version **1.5.2**, build **2026120303**, profile/signing team `NA6HPWARQ2`, matching application identifiers and `get-task-allow: false`: the main app and its QuickLook, Share, Thumbnail and Widgets extensions.

`signing-preflight.json` records `identityValidInInstalledKeychain: true`, `defaultKeychainSearchIdentityVisible: true` and `exportRequiresExistingGUIContext: false`. All **5/5 provisioning profiles** have `validIdentityMatched: true` and `requiredEntitlementsAllowed: true`.

### Exported English and Hebrew resources

`final-export-bundle-localization.json` reports `allHaveEnglishAndHebrew: true` for **11/11 bundles**: the app, four extensions and six resource bundles. All **34 inspected string tables** have `parseError: null`; each Localizable table has **5,938 keys**. This audit reads the unpacked exported IPA.

### Registered sync-action metadata

`final-unsigned-registered-actions.json` records the **unsigned archive** metadata check for `Notebook.AppleNotesSyncIntent`, identifier `AppleNotesSyncIntent`, title **Synchronize Apple Notes**. It is discoverable (`isDiscoverable: true`), has `openAppWhenRun: false`, and declares the `action`, `files` and `payload` parameters. The receipt also records hashes for the framework's `extract.actionsdata`, `extract.packagedata` and `version.json`.

The metadata receipt has phase `final-unsigned`, version 1.5.2 and build 2026120303. It establishes the checked registration metadata; the real Shortcut execution gate below remains open.

### Reused regression evidence

`reused-source-evidence.json` binds **50 unchanged sync, distribution, SDK and test/evidence paths** to the earlier verified source `55978de03b6e0eab7792c0c507baaf633be12a2f`.

It also retains these individual iPhone passes from `a0d6feb9cb1170a7e5c9194bdd4ada3471c8371f`:

- `DeleteFlowUITests.testDeleteTheNoteOpenedLast`: **48.684 s, PASS**.
- `NoteContextPreviewAcceptanceTests.testHebrewLongPreviewIsBoundedReadOnlyAndOpensExactNote`: **300.413 s, PASS**.

The original phase exited **65** because other hold/slide cases failed. These are individual retained passes, not a passing full phase. The original log is `/Users/m1/builds/notebook-final-a0d6feb/iphone.log`, SHA-256 `a1f8d4187d50a34b833061f38be5b2652e2c3cbc0a274b4d05b63d6fbcf8a7d2`. The receipt records `configurationUnchanged: true`, the owned drag-lift change in `UI/Menus/SystemMenus+UIKit.swift`, and `currentNativeAcceptance: pending` at collection time.

### Evidence reuse between 55978de and 97c77a

The following three blobs were directly compared between `55978de03b6e0eab7792c0c507baaf633be12a2f` and the signed source `97c77a1405870f3ae97950983a885b95ba262b06`. They are identical. This is a scoped evidence-reuse check; preview/menu/drag changes require their own native acceptance.

| Unchanged path | Git blob in both sources |
| --- | --- |
| `Packages/NotebookKit/Sources/NotebookKit/UI/AppleNotesSyncSettings.swift` | `fe9e97330ae2c8e32ebccb7fe9d758c9e6f98185` |
| `Packages/NotebookKit/Sources/NotebookKit/Files/NotebookShortcutDistribution.swift` | `c57fd0d543b07898dbcf9a566d14edaf20700b03` |
| `NotebookUITests/NotesSyncWave3UITests.swift` | `bebdb3bf0c5e7df7bfb19c060bceacbd184f17a9` |

This permits specific prior sync/catalog evidence to be attributed accurately. It does not validate the changed preview implementation, new archive or Apple delivery.

## Verified backups of the signed candidate

The release owner verified encrypted readback of the **34,323,978-byte IPA** at **16:59:40 UTC on 3 December 2026**, matching SHA-256 `346fb197012411dc545a6cd2aec958df7e77cc93aceab190d7601d1b5fce11f0`. Bind the original IPA-backup receipt path when assembling the final evidence index.

The archive backup container is **90,121,135 bytes**, SHA-256 `de3a48076381a98b37564541dadcc44423fa299bbdcc0edb82482fcadde3c8bd`. Restore, signature and hash verification completed at **17:23:44 UTC**. Its receipt is `validation/97c77a140587/xcarchives-storage-20261203.json` under `/Users/m1/builds/notebook-hebrew-release-20261127`.

These backup receipts establish retention of the signed candidate. Native acceptance and Apple delivery remain separately recorded gates.

## Archived native evidence

The closed-run evidence archive completed encrypted readback and restore verification at **18:31:56 UTC on 3 December 2026**. The receipt was read directly and its hash checked when preparing this record.

| Field | Verified value |
| --- | --- |
| Container | `native-preview-signed97-94ae923-5c55b85-9279357-3f163b1.zip` |
| Bytes / SHA-256 | **149,229,450 bytes**, `d9110ec5fa9729386b20d767e3a0d2a35c03ee9f8aec583cfb05841d5a7af852` |
| Encrypted remote | `dev_archive_crypt:evidence/Notebook/native-preview-signed97-closed-runs-20261203/native-preview-signed97-94ae923-5c55b85-9279357-3f163b1.zip` |
| Receipt | `/Users/m1/builds/notebook-native-preview-evidence-20261203/archive-retry-1-receipt.json` |
| Receipt bytes / SHA-256 | **8,878 bytes**, `f4e9f5565d0b116139b81fc58b8c2edd287b5fe63f23bbd53a286966664ef54c` |
| Restore comparison | **732 entries**, content/hash, kind, mode, owner/group, flags, symlink target, extended attributes and ACL |
| Closed status | `VERIFIED_NATIVE_EVIDENCE_ARCHIVE_AND_RESTORE`, exit 0; remote readback `VERIFIED_SHA256_AND_BYTES` |
| Retention | Original source evidence unchanged; originals, staging and restored files retained |

The archive preserves the complete phases, including failures: `94ae923` contains four accepted individual tests **and** its failed Hold case (the whole iPhone phase exited 65); `5c55b85` and `3f163b1` contain failed Hold diagnostics; `9279357` is a rejected product experiment. Archival success does not change those native results.

The archive **excludes `9f980f4`** and the replacement fresh-tap gate. The release owner retained the `9f980f4` evidence locally; do not imply encrypted archival coverage until a separate receipt establishes it. The original preflight-timeout receipt was preserved unchanged; the scoped continuation performed one immutable put and verified readback.

## Superseded signed candidate

Source `55978de03b6e0eab7792c0c507baaf633be12a2f`, tree `a4c62e4ea0e9c41ab460528c06592debf1ced348`, was signed as **1.5.2 / 2026120302** but **not uploaded**. Its IPA was **34,304,908 bytes**, SHA-256 `5aa34b077f17be8ccd73f582e7014275aecc98765e9364e4623399f0d86a3bf9`, with five bundle/profile signature checks passed.

Native acceptance then found that tapping a regular-row preview dismissed it without opening the selected note; the explicit Open action passed. The release owner superseded that candidate and retained the exact-note tap assertion while correcting the native commit path.

The superseded IPA's encrypted backup/readback was reported verified at **14:36:52 UTC on 3 December 2026**, with the same SHA-256 above; source receipt `validation/55978de03b6e/archive-storage-20261203.json`. This receipt preserves that candidate. It does not establish backup, signature validation, UI acceptance or TestFlight delivery of its replacement.

Retain the `archives/55978de03b6e`, `export/55978de03b6e` and `validation/55978de03b6e` evidence independently. Do not overwrite its paths or copy its success statuses onto the new candidate.

## Signed shortcut artifacts

| Shortcut | Exact signed artifact | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Notebook Notes Sync | [Fix3](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/1df78577ebab53b30034e84b3fae376626d31f0b/Tools/Shortcuts/Releases/1.5.2-ipadfix3-20261203/Notebook%20Notes%20Sync.shortcut) | 37,427 | `8643e19a471b9c4d81c7fa76d33e121ddc48dfd9e609b9c6b030e2d18364c44f` |
| Notebook Notes Resume | [Standalone signed Resume](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/a61b57512bd35696d5483d2ea52b52b970fb7d42/Tools/Shortcuts/Releases/1.5.2/Notebook%20Notes%20Resume.shortcut) | 22,709 | `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d` |

Resume was extracted byte-for-byte from the verified 1.5.2 ZIP; its signature and workflow are unchanged. Fix3 source verification matched the generated source, retained the durable ACK/checkpoint envelope, and found 167 actions with zero dangling references. The 12 existing base Shortcut contract tests passed; these are separate from native device execution.

The app reads [the stable catalog](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json). Compatibility, URL validation, cached fallback and rollback are described in [Shortcut distribution](../Tools/Shortcuts/Distribution.md). Changing this catalog updates installation destinations without a new app binary; it does not silently replace installed Shortcuts or automations.

## Separate acceptance still open

- **Actual execution of the current Shortcut:** the [clean sync UI task](https://app.asana.com/1/1219597879016953/project/1220940805360104/task/1221127934575617) requires a verified real Shortcut run before closure. Catalog/contract tests, signed downloads and TestFlight availability do not supply this execution evidence.
- **Real iCloud sharing/install links:** no verified iCloud URLs are present in the catalog. The current destinations are signed-file downloads. The read-only Mac probe found the Sync shortcut, no exact Resume entry, and unresponsive UI automation; it did not prove that the Apple account is signed out. [S08 installation follow-up](https://app.asana.com/0/1220940805360104/1221117167899861).
- **Physical iPad Fix3 and background/lock acceptance:** not established by simulator tests or TestFlight availability. Keep the device gate open until observed. [S11](https://app.asana.com/0/1220940805360104/1220975988582793).
- **Fix3 content boundary:** plain-text fallback may lose formatting. The iPad alternative does not export WebArchive/PDF, and successful ACKs cannot prove export of content unavailable to Shortcuts.
- **Upstream review:** the requested #414 cleanup and three consecutive upstream-baseline test passes are [verified and archived](Upstream-Reminder-414-20261203.md), with candidate `c9d4d4f` published in the fork; maintainer review/merge remains pending. Other upstream coordination is tracked separately from this release.

## Earlier evidence

The [1 December 1.5.2 / 2026120102 release record](Notes-Sync-1.5.2-Release.md) retains its original native PDF, checkpoint, upload and archive receipts. Its 127-action Shortcut and old IPA hashes describe that historical delivery. They must not be substituted for Fix3 or the candidate recorded here.
