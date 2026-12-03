# Notebook 1.5.2 / 2026120303 — release and acceptance record

## Current status

**Notebook 1.5.2 / 2026120303 is available in the existing internal TestFlight group בדיקה.** App Store Connect independently reported the exact upload **COMPLETE**, build **VALID** and internal beta state **IN_BETA_TESTING**, with exact group membership, at **19:18:08.128086 UTC on 3 December 2026**. A direct upload-detail check confirmed COMPLETE again at **19:19:22.151397 UTC**. [Public delivery receipt](QA/Notebook-TestFlight-2026120303-Receipt.json) · [App Store Connect](https://appstoreconnect.apple.com/apps/6840483652/testflight/ios).

The delivered signed product is `97c77a1405870f3ae97950983a885b95ba262b06`, with verified IPA identity, signatures and encrypted backups. Five individual native cases were accepted: four on harness `94ae923`, plus the native long-press, release and fresh-tap Duplicate case on `3d0f7fd` (**223.277 s**, phase exit 0, one test, zero failures/skips). Visual review is complete, and `native-acceptance.json` records `accepted: true` at **18:57:03 UTC**.

These are individually accepted cases across two harnesses, not a claim that one complete suite passed. Historical continuous-Hold failures and earlier PROCESSING observations remain recorded below. Physical-device, real Shortcut execution and genuine iCloud sharing acceptance remain separate open tasks.

The normal Notebook candidate integrates the upstream outline/table/menu updates, managed Notes import destination, compact synchronization settings, bounded native note previews, and separate updateable Sync/Resume installation destinations. The signed source includes the originating-row preview commit path and native menu/drag ownership changes. Final acceptance must retain exact-note opening, cancellation, menu selection and ordinary drag coverage. The independent Notebook × Pinkha storage experiment is excluded.

## Exact release

| Field | Value |
| --- | --- |
| App version / build | **1.5.2 / 2026120303** |
| Signed product source | `97c77a1405870f3ae97950983a885b95ba262b06` |
| Signed product source tree | `b9ce59b70f65b94d023e05b7fee01766a6a242c2` |
| Latest closed diagnostic source | `9f980f4bff519188daa265a8bcec369de77103fd`; continuous hold-to-Duplicate failed, 233.880 s |
| Native action-selection gate | **PASS**, `3d0f7fd82d17baa52a52edda30b2a96b47787f3a`; long press, release and native Duplicate tap, 223.277 s; one test, zero failures/skips, phase exit 0 |
| Integration branch | `integration/upstream-product-release-20261203` |
| Signed IPA bytes / SHA-256 | **34,323,978 bytes**, `346fb197012411dc545a6cd2aec958df7e77cc93aceab190d7601d1b5fce11f0` |
| Signed archive / export | **VERIFIED**, 3 December 2026, **16:47:58.951865 UTC**; `ipa-verification.json` |
| Bundle/profile audit | **5/5 PASS**; version/build/team match, distribution entitlements, identity and required-entitlement preflight flags verified |
| App Store Connect app | `6840483652` |
| Existing internal tester group | **בדיקה**, `87e4847f-6797-4b45-af74-739901d9e8df` |
| Apple upload/delivery UUID | `73891e4b-4380-42b8-b80f-798cc0695e27` |
| App Store Connect build ID | `73891e4b-4380-42b8-b80f-798cc0695e27` — observed build **VALID**, `expired: false`, `usesNonExemptEncryption: false` |
| Upload / build / group verification | **COMPLETE / VALID / IN_BETA_TESTING**, exact existing-group membership independently verified at **19:18:08.128086 UTC**; direct upload detail confirmed COMPLETE at **19:19:22.151397 UTC** |
| Encrypted IPA / archive backups | **VERIFIED**, 16:59:40 UTC / 17:23:44 UTC on 3 December 2026; see the backup record below |

The release helper derives archive/export/validation locations from the first twelve characters of the exact source SHA. Receipts for the signed product belong under `97c77a140587`. Keep the source recorded inside the signed IPA receipt distinct from later test-only or documentation commits.

## Build number and source continuity

The final release attempt uses **2026120303**. At **14:52:59 UTC on 3 December 2026**, App Store Connect returned no 2026120302 build but an **AWAITING_UPLOAD** record, `1efc37e0-4144-4def-8772-17aae4449e64`, created at **13:12:40 UTC** by the earlier preflight validation, with no uploaded date. The corresponding 2026120303 build/upload queries were empty. Preserve the existing record and the duplicate-upload guard; the observation is not proof that either candidate was delivered.

Earlier candidate `10df74a` advanced the build number from 2026120302 to 2026120303 after the preview-commit change in `d513d0e`. Those are historical stages. The current signed product is `97c77a1405870f3ae97950983a885b95ba262b06`.

Git comparison of that signed source to diagnostic source `3f163b1b320e6595f85a937a48aaed883fb57519` changes only `NotebookUITests/SystemMenuTests.swift`; the product diff is empty. The rejected product experiment was reverted before this diagnostic source. Later diagnostic source `9f980f4bff519188daa265a8bcec369de77103fd` (tree `1654b6e253851613fe804971d87302c4cd501430`), documentation integration `0c8883174f7c72296f62f6030fb5511184416ec3` and passing action harness `3d0f7fd82d17baa52a52edda30b2a96b47787f3a` (tree `1033971ceba2433c8f89112ba0b1cf7f85cdbdc9`) differ from signed `97c77a1` only in Documentation and `NotebookUITests/SystemMenuTests.swift`; direct Git comparison found no product difference. Passing harness `94ae923a3eec12ecb10d1dfe5489c33d1dc22f70` differs only in that test file. Record each native run against its actual harness SHA, and retain the signed product SHA for the archive, IPA and Apple receipts. The consolidated delivery receipt binds the signed product to the completed Apple upload and existing tester group. [Historical 0302 candidates and reservation](Notes-Sync-1.5.2-2026120302-Release.md).

## Verification ledger

| Gate | Observed result | Receipt / remaining action |
| --- | --- | --- |
| Version and source identity | Verified in Git: 1.5.2 / 2026120303, exact signed source and tree above | Preserve source identity separately from later test/documentation commits |
| Shortcut catalog native tests | **8/8 PASS** on the preceding candidate, reported by the release owner | Catalog code/tests are unchanged; attach the original native receipt |
| Sync UI — iPad English / Hebrew | **PASS**, 53.296 s / 41.198 s, on source `55978de` | Product and test blobs unchanged in the new candidate |
| Sync UI — iPhone English / Hebrew | **PASS**, 40.545 s / 31.177 s, on source `55978de` | Product and test blobs unchanged in the new candidate |
| Sync visual review | Seven captures per device reviewed, reported by the release owner | Attach the existing iPad/iPhone capture references |
| Native preview/menu/drag acceptance | **ACCEPTED — FIVE INDIVIDUAL PASSES**: four cases on `94ae923` plus native long-press/release/Duplicate tap on `3d0f7fd`, 223.277 s | `native-acceptance.json`, `accepted: true`, `singleCleanSuite: false`; historical failed phases retained |
| Reused source/regression evidence | **BOUND**: 50 unchanged paths and two named individual iPhone passes | `reused-source-evidence.json`; original phase exit 65 and failed hold/slide cases are retained |
| Signed IPA identity and profiles | **PASS**, exact bytes/hash and all 5 signed bundles verified | `ipa-verification.json` and `signing-preflight.json`, hashed below |
| App Intents metadata, unsigned archive | **PASS**: discoverable `AppleNotesSyncIntent`, framework metadata recorded | `final-unsigned-registered-actions.json`; static metadata evidence |
| Exported English/Hebrew resources | **11/11 bundles PASS**, zero string-table parse errors | `final-export-bundle-localization.json`, exact exported IPA |
| Published commit-pinned manifest and signed files | **VERIFIED**, all three HTTP 200; exact Git bytes, hashes and both AEA1 containers checked **3 December 2026, 19:00:30–31 UTC** | [Public distribution receipt](QA/Shortcut-Distribution-84920172-20261203.json) |
| Stable catalog on `feat/hebrew-localization` | **VERIFIED**, byte-identical to exact published source `84920172ee178e0f2daf44eaab82172b33689aba` | Canonical/integration normal atomic fast-forward and HTTP receipt recorded below |
| Apple pre-upload validation | **PASS**, `VERIFY SUCCEEDED`, no errors, for the exact signed IPA | `altool-validate-r1.log`, hashed below |
| Upload | **SUCCEEDED**, UUID `73891e4b-4380-42b8-b80f-798cc0695e27`, uploaded **19:00:36 UTC** | Validation/upload invoked together once; both altool steps and wrapper exited 0; exact logs/ASC observation below |
| Apple build processing | **VALID**, exact version/build and non-expired build independently verified | Final `asc-observation-20261203T191808Z.json`, checked **19:18:08.128086 UTC** |
| Existing tester-group availability | **VERIFIED**, exact build in group **בדיקה**, internal state **IN_BETA_TESTING** | Existing group is internal, has all-build access, and its build list includes the exact build ID |
| Upload-ledger final state | **COMPLETE**, empty errors/warnings/infos | Final list observation plus independent upload-detail confirmation at **19:19:22.151397 UTC** |

[App Store Connect](https://appstoreconnect.apple.com/apps/6840483652/testflight/ios).

## Individually verified native results

The acceptance matrix contains five passing cases against unchanged signed product `97c77a1`. All five used dark appearance. Their source receipts and closed logs were read directly; the `3d0f7fd` structured result exports were also read and hashed.

| Harness | Device | Exact case | Result / duration |
| --- | --- | --- | --- |
| `94ae923a3eec12ecb10d1dfe5489c33d1dc22f70` | iPad | `NoteContextPreviewAcceptanceTests/testDraggingNoteIntoFolderMovesOnlySource` | **PASS**, 80.503 s |
| `94ae923a3eec12ecb10d1dfe5489c33d1dc22f70` | iPad | `NoteContextPreviewAcceptanceTests/testHebrewLongPreviewIsBoundedReadOnlyAndOpensExactNote` | **PASS**, 279.914 s |
| `94ae923a3eec12ecb10d1dfe5489c33d1dc22f70` | iPhone | `SystemMenuTests/testPhoneRichNoteMenuScrollsToLowerActionsAndDuplicates` | **PASS**, 274.471 s |
| `94ae923a3eec12ecb10d1dfe5489c33d1dc22f70` | iPhone | `SystemMenuTests/testSlideOverAnOpenMenu` | **PASS**, 24.664 s |
| `3d0f7fd82d17baa52a52edda30b2a96b47787f3a` | iPad | `NoteContextPreviewAcceptanceTests/testFittingNoteMenuLongPressThenTapDuplicates` | **PASS**, 223.277 s (structured duration 223.276516914 s) |

The `94ae923` iPad phase exited 0 with two passing tests. Its iPhone phase exited **65**: the two cases listed above passed, while the historical `SystemMenuTests/testHoldAndSlideToPick` failed in **206.922 s**. Preserve that complete phase. The separate `3d0f7fd` iPad phase exited **0** and its structured summary reports **one total, one passed, zero failed, zero skipped, zero expected failures**, with no runtime warnings. It finished at **18:49:39 UTC on 3 December 2026**. No whole-suite pass is inferred from the combined individual results.

The iPad UUID is `A1A3E5E4-C028-4E3B-9AC4-7593445D115C`; the fresh-tap structured receipt identifies iPad Pro 11-inch (M5), arm64 Simulator, iOS **27.0 / 24A434**. The iPhone UUID is `364F7B85-B69C-4134-9F56-9E61AD83FDA6`. The retained simulator display name does not change the exact source SHA in each run receipt.

### Native evidence bindings

The earlier run root is `/Users/m1/builds/notebook-final-94ae923`:

| Evidence | Bytes | SHA-256 |
| --- | ---: | --- |
| `ipad-receipt.json` | 1153 | `cbf718586f11e36313cdd7575c90c594b0f655e6a8dc1ef7b66dc7bf9239b2e9` |
| `ipad.log` | 23437 | `537137f13fba1daefe0604bd229a08a1b1c72db526a4cb061a4e1699ecc6c15f` |
| `iphone-receipt.json` | 1188 | `e3c4b0349a4dcae466b80966f6214b46278c867e8ef0b6ad583802725b1e78c8` |
| `iphone.log` | 21943 | `f711238204989fccc4f3dce82da72229c0e8b15ad232c8e1298b12311b9be02a` |

The final action run root is `/Users/m1/builds/notebook-final-3d0f7fd`; structured exports are in its `preview-trace-review` directory:

| Evidence | Bytes | SHA-256 |
| --- | ---: | --- |
| `ipad-receipt.json` | 921 | `8260d0f1ce8951adba9e80913bebc1b194e8db5c2b1f6ff220352d766b0588f7` |
| `ipad-test-results-summary.json` | 1036 | `acf467b3d74bcb342e7d8e651a2e241d257add464157862399edc52038cd430b` |
| `ipad-test-results-tests.json` | 1779 | `8cebcb51d93c9a5123cae00d89a377fc87409d6520250c159b17b753457e84bd` |
| `ipad-structured-export-receipt.json` | 1287 | `3c529091936733f063ad0432be91993b65791a9d1d4bb4ba6eea860922c4291e` |
| `ipad-artifact-hashes.json` | 3319 | `29c9c07fd337bf2505cde5808ddd0842948396668024d8852273a1dc6e7cd87d` |

The export receipt completed at **18:50:55 UTC**, binding 14 artifacts. The acceptance owner reviewed both the menu and final-state captures: all ten actions fit and were hittable; the final listing contained exactly the original, its copy and the unrelated note, with no open editor, menu, preview card or keyboard. Exact bytes, modification dates, listing and dismissal assertions completed before the final verified capture. The log records a native Duplicate tap; no binary synthesized-event attachment was retained for this passing result. A narrow Welcome/empty-launch recovery occurred before the ready state; its original attempt capture was retained.

The final-state capture `CAC7DA34-E8CC-4E57-A088-12D95200E8A1.png` is **173,016 bytes**, SHA-256 `b17ee1520602aacf2480965835d728755123df909f9b21665e4ec71a2a6a5df8`. The menu capture `FE3AB67E-3715-4A81-9728-6DFAA805B451.png` is **214,391 bytes**, SHA-256 `b6b4e88c9fd6a820cdc3f4def2801486139cbcdd14e7a77f7b8c90dc55163d6b`; their relative locations are recorded in the artifact manifest.

**Consolidated native acceptance is bound:** `/Users/m1/builds/notebook-hebrew-release-20261127/validation/97c77a140587/native-acceptance.json`, **10,161 bytes**, SHA-256 `eddd724bff77a52402198fe661345f2d6182d76bf473fb148ed9615bbb782f36`. Direct reading confirmed `accepted: true`, `acceptedIndividualCaseCount: 5`, `singleCleanSuite: false`, signed source/tree/version/build identity, and acceptance time **2026-12-03 18:57:03.819145 UTC**. It preserves historical failures and the physical/external gates. Its `appleDeliveryAtAcceptance: NOT_STARTED` value describes that snapshot; Apple delivery is tracked separately below.

The acceptance receipt also binds `native-harness-source-proof.json` (**539 bytes**, SHA-256 `04b6db011a2b0679f35870dd5adf9b7c8ab825e2792fedd5ab1a066f96b83807`) and `native-action-harness-source-proof.json` (**1,029 bytes**, SHA-256 `bfaa5bc45e498d3fad233321d95e09510aaa87f2ec93c00c961a89cc11df4e5e`) in the same validation directory. Apple validation/upload, final COMPLETE/VALID observations and tester-group availability are independently bound below. Native acceptance alone does not establish Apple delivery.

## Native menu acceptance and observed gesture routing

The closed `9f980f4` test, `NoteContextPreviewAcceptanceTests/testFittingNoteMenuHoldAndSlideDuplicates`, failed in **233.880 s**. The release owner's native trace showed a fitting iPad panel with all ten actions, the intended continuous gesture, and the owned `UIDragInteraction` beginning about **1.056 s after menu configuration**, while the contact was still within the preview. The menu ended without a Duplicate action or a new copy. This is a retained **FAIL**, not a successful action-selection result. The preceding `3f163b1` hold case also remains a recorded failure (**167.244 s**).

Apple's [WWDC19 session 224, Modernizing Your UI for iOS 13](https://developer.apple.com/videos/play/wwdc2019/224/), explicitly describes automatic coordination of `UIContextMenuInteraction` with `UIDragInteraction`: a person can transition into dragging before or after the menu appears without lifting the original finger. The observed transition is consistent with that documented route. It does not, by itself, establish that every part of the app's touch routing is correct.

The [UIContextMenuInteraction documentation](https://developer.apple.com/documentation/uikit/uicontextmenuinteraction) assigns menu interaction handling to UIKit. The [context-menu HIG](https://developer.apple.com/design/human-interface-guidelines/context-menus) distinguishes choosing a command, tapping a preview to open it and dragging a preview elsewhere. Apple's [Files guide for iPad](https://support.apple.com/en-tm/guide/ipad/ipadeb120505/27/ipados/27) describes touch-and-hold followed by tapping context commands.

The reviewed primary sources do not promise that the original held contact must select an action while leaving a draggable preview, and they expose no documented switch that gives that route priority while retaining the same drag interaction. This bounded documentation finding is **not a claim that continuous menu selection is impossible or universally unsupported**. The iOS 27 [`liftBehavior = .extended` API](https://developer.apple.com/documentation/uikit/uidraginteraction/liftbehavior-swift.property) changes initial lift timing and second-touch cancellation. [`allowsSimultaneousRecognitionDuringLift`](https://developer.apple.com/documentation/uikit/uidraginteraction/allowssimultaneousrecognitionduringlift) set to true cancels the drag when another gesture recognizes; its documentation also states a long-press exception. Neither documents persistent menu-action priority. The rejected `9279357` experiment remains rejected.

The release owner therefore adopted the following acceptance boundary for the requested native behaviors, with no product change:

- Long press presents the bounded, read-only preview and native FileActions menu.
- After the invocation touch is released, a fresh native tap on Duplicate must create the exact expected copy. The test retains all ten actions' fit/hittability, original and unrelated file bytes and modification dates, directory listing, strict menu dismissal and no-editor assertions.
- Exact-note preview opening, cancellation, native file dragging and existing row swipe/tap behavior retain their separate real-outcome assertions. Highlighting an action, dismissing a menu or observing a drag callback alone is insufficient.

**The replacement long-press/release/Duplicate-tap test passed on `3d0f7fd`**, with the closed native and visual evidence above. Historical continuous-Hold failures remain separate observations and must not be relabeled as passes. Apple validation/upload and final COMPLETE/VALID/IN_BETA_TESTING verification are recorded independently below.

## Apple validation and upload

The release owner invoked the exact signed IPA's validation and upload together once at **18:57:11.532124 UTC on 3 December 2026**, after consolidated native acceptance. Both altool operations and the wrapper exited **0**. Direct reading of the closed logs confirmed **VERIFY SUCCEEDED** and **UPLOAD SUCCEEDED**, with no errors, for `export/97c77a140587/Notebook.ipa`.

The upload/delivery UUID is `73891e4b-4380-42b8-b80f-798cc0695e27`, for the **34,323,978-byte** IPA already identified above. The first App Store Connect observation, checked at **19:00:40.596495 UTC**, records version **1.5.2**, build **2026120303**, uploaded at **2026-12-03T11:00:36-08:00** (**19:00:36 UTC**), state **PROCESSING**, empty error/warning/info arrays and `builds: []`. This establishes successful upload, while completed processing and tester availability remain unverified at that observation.

The following files are under `/Users/m1/builds/notebook-hebrew-release-20261127/validation/97c77a140587` and were read directly:

| Evidence | Bytes | SHA-256 |
| --- | ---: | --- |
| `apple-upload-launch.json` | 339 | `527ade5d693a550f17b2c0e9cc9a7e6811c6c2ab91256d412e8d5f10f342b06c` |
| `altool-validate-r1.log` | 666 | `8c748d330b3226d96a7b4892ea389d7cce001c59b69152e080e57419e3c12d88` |
| `altool-upload-r1.log` | 920 | `79d8faecd7440fbbaf7fde016841ec952fe8ebf3aa4e76c01e80546549336813` |
| `apple-upload.log` | 4067 | `bec53cf2a8583a463f795bde36c12395fe69fea77110a828e4586d0d9e6f22a1` |
| `asc-observation-20261203T190040Z.json` | 462 | `83e2f632c19b34f5d95587e1aed05f860809897a5ddaa7cc20f2f81b1dea5379` |

### Processed build and internal group

A subsequent direct observation at **19:15:40.947137 UTC**, `asc-observation-20261203T191540Z.json` (**8,625 bytes**, SHA-256 `20c3d48bfeffd79c2a3f753be872a8bcbd809d1000e4275b47f1a76253954349`), confirms the exact processed build and tester availability:

- Build ID `73891e4b-4380-42b8-b80f-798cc0695e27`, version **1.5.2**, build **2026120303**, processing state **VALID**, `expired: false`, `usesNonExemptEncryption: false`.
- Beta detail `internalBuildState: IN_BETA_TESTING`.
- Existing group **בדיקה**, ID `87e4847f-6797-4b45-af74-739901d9e8df`, `isInternalGroup: true`, `hasAccessToAllBuilds: true`; its returned build list contains that exact build ID.

The processed build records its uploaded date as **2026-12-03T11:09:33-08:00** (**19:09:33 UTC**); the upload-ledger timestamp remains **19:00:36 UTC**. The two fields are preserved separately. The upload and build IDs happen to have the same observed UUID for this release.

At that **19:15:40 UTC** observation, the upload ledger still reported **PROCESSING**, with empty errors, warnings and infos. This historical state is retained without inferring a cause. The subsequent final observations establish completion.

### Final verified delivery

The observation at **19:18:08.128086 UTC**, `asc-observation-20261203T191808Z.json` (**8,623 bytes**, SHA-256 `0ee388d2eb084c57c0131faa83291c25dd8c6decff2dadce83703b1ed1265412`), records the exact upload as **COMPLETE**, the exact build as **VALID**, beta state **IN_BETA_TESTING**, and membership in the existing internal **בדיקה** group. Errors, warnings and infos are empty. The build is not expired and has `usesNonExemptEncryption: false`.

An independent read of the observed upload's self link at **19:19:22.151397 UTC** confirmed **COMPLETE** in both the list entry and individual response. Its receipt, `asc-upload-detail-20261203T191922Z.json`, is **2,367 bytes**, SHA-256 `1ea828b8cb126386e6a423907f7539e2b75dc2b88ba15a88ed8a83d7d57835e3`. Both final raw observations were read directly and their hashes checked.

The consolidated [public TestFlight delivery receipt](QA/Notebook-TestFlight-2026120303-Receipt.json) is an exact byte-for-byte copy of `validation/97c77a140587/testflight-delivery.json`: **6,171 bytes**, SHA-256 `7396cc686335e925d1447f01469141192130f71b5b88b0e44615915e4b855de1`, recorded at **19:21:08.947174 UTC**. It binds source/tree, version/build, IPA bytes/hash and five signed bundles, native acceptance, both Apple observations, upload/build IDs and exact existing-group membership. It records `delivered: true`, upload/validation/wrapper exits 0, and the remaining physical/external gates explicitly.

Upload and processed-build IDs are both `73891e4b-4380-42b8-b80f-798cc0695e27` in the verified responses. Existing group **בדיקה** is `87e4847f-6797-4b45-af74-739901d9e8df`. This receipt certifies the internal TestFlight delivery; the open runtime and device acceptance below is unchanged.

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

## Verified backups of the signed release

Encrypted readback of the **34,323,978-byte IPA** completed at **16:59:40 UTC on 3 December 2026**, matching SHA-256 `346fb197012411dc545a6cd2aec958df7e77cc93aceab190d7601d1b5fce11f0`. The directly read receipt is `validation/97c77a140587/archive-storage-20261203.json` (**1,367 bytes**, SHA-256 `a0d08278445f97b3a2cb8e2c36ec87151a6fb109788accef472d10146116ff59`) under the release root. It records exit 0 and retention of the source. Encrypted remote: `dev_archive_crypt:IPA/Notebook/97c77a1405870f3ae97950983a885b95ba262b06/Notebook-1.5.2-2026120303.ipa/Notebook.ipa`.

The archive backup container is **90,121,135 bytes**, SHA-256 `de3a48076381a98b37564541dadcc44423fa299bbdcc0edb82482fcadde3c8bd`. Restore, signature and hash verification completed at **17:23:44 UTC**. Its directly read receipt is `validation/97c77a140587/xcarchives-storage-20261203.json` under `/Users/m1/builds/notebook-hebrew-release-20261127` (**2,652 bytes**, SHA-256 `0422fddf2732baec77e1820455f8c0d801f478356d7bd49280b73d369d97deb6`), with 490 manifest entries, `restoreVerified: true`, `restoredSignatureVerified: true` and exit 0. Encrypted remote: `dev_archive_crypt:archives/Notebook/97c77a1405870f3ae97950983a885b95ba262b06/Notebook-1.5.2-2026120303-97c77a140587.xcarchives.zip`.

These backup receipts establish retention of the signed release. Native acceptance and Apple delivery have their own independently bound receipts above.

## Archived final delivery receipts

The complete frozen set of **72 regular top-level validation files**, **264,867 bytes** before compression, was archived after the final Apple observations and delivery receipt closed. The archive completed at **19:27:35.653927 UTC on 3 December 2026**. Direct reading and hashing of its closed receipt confirmed source `97c77a1405870f3ae97950983a885b95ba262b06`, restore verification and streamed encrypted-remote readback.

| Field | Verified value |
| --- | --- |
| Container | `Notebook-1.5.2-2026120303-validation-97c77a140587.zip` |
| Bytes / SHA-256 | **82,049 bytes**, `ec0af55d343f29cd3d38624789cda1a1ee193fcc963515f4600bbff71ab59888` |
| Encrypted remote | `dev_archive_crypt:evidence/Notebook/97c77a1405870f3ae97950983a885b95ba262b06/testflight-delivery-2026120303/Notebook-1.5.2-2026120303-validation-97c77a140587.zip` |
| Receipt | `/Users/m1/builds/notebook-delivery-evidence-20261203/archive-receipt.json` |
| Receipt bytes / SHA-256 | **7,266 bytes**, `a14197607a0df9250907d292e2dc0122515b549fc024fd49d4f7471963e8f0db` |
| Closed status | `VERIFIED_DELIVERY_EVIDENCE_ARCHIVE_AND_RESTORE`, exit 0 |
| Restore / readback | All 72 files matched content/hash and metadata; one encrypted put; remote bytes/hash verified |
| Retention | Original file manifests unchanged; originals, staging and restored files retained |

The source scope is the frozen regular top-level files in `validation/97c77a140587`. Historical PROCESSING observations and earlier failed archive logs/scripts/receipts remain preserved. Environment/credential files, IPA contents, source worktrees, caches and recursive directories are excluded; the IPA and archive backups are bound separately above.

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

The archive above **excludes `9f980f4` and `3d0f7fd`**. Their separate final-gates archive below establishes encrypted coverage without changing the first archive. The original preflight-timeout receipt was preserved unchanged; the scoped continuation performed one immutable put and verified readback.

### Final continuous-Hold and fresh-tap evidence

The separate final-gates archive closed at **18:58:54.824824 UTC on 3 December 2026**. Its receipt was read directly and its hash checked. It preserves `9f980f4` as **FAIL, 233.880 s**, and `3d0f7fd` as **PASS, 223.277 s, one of one tests**.

| Field | Verified value |
| --- | --- |
| Container | `native-preview-signed97-9f980f4-3d0f7fd.zip` |
| Bytes / SHA-256 | **46,166,312 bytes**, `2460612e877efa70d17c92ca0ffd722f7d2e81f8d8578c619aba796319413dc0` |
| Encrypted remote | `dev_archive_crypt:evidence/Notebook/native-preview-signed97-final-gates-20261203/native-preview-signed97-9f980f4-3d0f7fd.zip` |
| Receipt | `/Users/m1/builds/notebook-native-preview-final-gates-evidence-20261203/archive-receipt.json` |
| Receipt bytes / SHA-256 | **5,493 bytes**, `456b6657a96674405a9cc9ab30fe108c638213dc6c5d298b07f89801da2e2552` |
| Restore | **214 entries** (196 files, 18 directories); content/hash and metadata comparison verified |
| Readback / retention | One encrypted put; streamed readback verified bytes/hash; originals unchanged and retained |

The archive's signed-product reference is `97c77a1`, with no product changes between the accepted harnesses. Source `97c77a1` validation files, caches and signing material are excluded from this evidence container. Native result status and artifact-retention status remain separate.

## Superseded signed candidate

Source `55978de03b6e0eab7792c0c507baaf633be12a2f`, tree `a4c62e4ea0e9c41ab460528c06592debf1ced348`, was signed as **1.5.2 / 2026120302** but **not uploaded**. Its IPA was **34,304,908 bytes**, SHA-256 `5aa34b077f17be8ccd73f582e7014275aecc98765e9364e4623399f0d86a3bf9`, with five bundle/profile signature checks passed.

Native acceptance then found that tapping a regular-row preview dismissed it without opening the selected note; the explicit Open action passed. The release owner superseded that candidate and retained the exact-note tap assertion while correcting the native commit path.

The superseded IPA's encrypted backup/readback was reported verified at **14:36:52 UTC on 3 December 2026**, with the same SHA-256 above; source receipt `validation/55978de03b6e/archive-storage-20261203.json`. This receipt preserves that candidate. It does not establish backup, signature validation, UI acceptance or TestFlight delivery of its replacement.

Retain the `archives/55978de03b6e`, `export/55978de03b6e` and `validation/55978de03b6e` evidence independently. Do not overwrite its paths or copy its success statuses onto the new candidate.

## Published source and public shortcut verification

The release owner verified a normal atomic fast-forward at **18:58:25.5251638 UTC on 3 December 2026** from canonical `3bde4f34` to `84920172ee178e0f2daf44eaab82172b33689aba`. Both canonical `feat/hebrew-localization` and integration `integration/upstream-product-release-20261203` were independently observed at that exact remote SHA; no force push was used. Publication receipt: `C:\Users\DAVID\AppData\Local\Temp\notebook-final-accepted-publication-20261203.json`. The consolidated delivery receipt also binds the retained `canonical-publication-84920172.json` copy (**609 bytes**, SHA-256 `b3a07a3c9bb8988661448e7dcb3cb8376bb371792e6b5b10ad1aa3b5a3583489`) in the signed source validation directory.

An independent check made **one HTTP request per URL** between **19:00:30.645324 and 19:00:31.143472 UTC**. The [stable catalog](https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json) returned **HTTP 200**, **893 bytes**, SHA-256 `3f0406c59bfca70bd624de78cf3ec5d12ee3e43a66d9b4ea2bd93d706c332861`, byte-for-byte identical to `Tools/Shortcuts/distribution.json` in exact source `84920172`.

Both referenced commit-pinned Shortcut URLs also returned **HTTP 200**. Sync and Resume matched the exact byte sizes and hashes in the artifact table below, matched their pinned Git blobs, and each began with the `AEA1` container marker. The catalog declares schema 1, bridge contract 2 and minimum app build 2026120301.

The [HTTP verification receipt](QA/Shortcut-Distribution-84920172-20261203.json) is **4,220 bytes**, SHA-256 `174b716efa5e0c566d86479c2f0a7865f53e60616b23955c93b819bb5023f525`, status `VERIFIED_HTTP_BYTES_AND_AEA1`. This check establishes public download availability and exact bytes. The container marker is not a new cryptographic signature verification, and neither downloads nor publication establish iCloud sharing, native installation or physical Shortcut execution.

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
- **Physical iPad Fix3 and background/lock acceptance:** not established by simulator tests or TestFlight availability. The 19:07:28 UTC device inventory found 74 simulators and no physical iOS device; the 26 physical-device scenarios remain **NOT_RUN**. Keep the device gate open until observed. [S11](https://app.asana.com/0/1220940805360104/1220975988582793).
- **Fix3 content boundary:** plain-text fallback may lose formatting. The iPad alternative does not export WebArchive/PDF, and successful ACKs cannot prove export of content unavailable to Shortcuts.
- **Upstream review:** the requested #414 cleanup and three consecutive upstream-baseline test passes are [verified and archived](Upstream-Reminder-414-20261203.md), with candidate `c9d4d4f` published in the fork; maintainer review/merge remains pending. Other upstream coordination is tracked separately from this release.

## Earlier evidence

The [1 December 1.5.2 / 2026120102 release record](Notes-Sync-1.5.2-Release.md) retains its original native PDF, checkpoint, upload and archive receipts. Its 127-action Shortcut and old IPA hashes describe that historical delivery. They must not be substituted for Fix3 or the candidate recorded here.
