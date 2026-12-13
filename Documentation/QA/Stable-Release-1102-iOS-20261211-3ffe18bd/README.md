# Notebook 1.5.2 / 2026121102: original iOS release workflow

**Preparation only. No Mac operation, compilation, test, signing, validation or upload was performed by this packet. Actual execution receipts and admissions remain unbound.**

Chosen source: `57f8ff693807700e6dc9f177a845c5f1ebc38a91`. The separate source-stage owner prepares it at `/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd/source`. The existing 710-input manifest is `inputs/SOURCE-57f8ff69.json`, SHA-256 `731751dd3fadbc3e4ab129f932c213dec6fbd05f59b82f084b03385614361007`, already tracked at `Documentation/QA/Stable-Release-1102-20261211-3ffe18bd/SOURCE-57f8ff69.json`. It is not duplicated here.

Root remains the sole Notebook integration/publication owner. Release controllers retain original executor `/root/native_quality`; callback controllers retain `/root/asana_quality_storage`. These identities confer no allocation.

## Exact reuse and changes

The three release controllers come from actual1101 QA base `40832babf573fa723c591cccbe4e6c2e34bcc09b`. Only source6f→57f8, build1101→1102 and source-scoped action-audit labels change. `CONTROLLER-REBIND.diff` and `SOURCE-AND-ORIGINALS.json` record exact inverse restoration. Original Archive launcher6242 and neutral helper6b57 are unchanged. All eight `Tools/Release/Notebook` files are byte-identical between6f and57f8.

Callback v8 remains the original real BFT producer; v9 remains the original no-build qualifier/native producer. Only prepared-plan hashes, observer source equality, source/stage paths and consequent launcher hashes change. `CALLBACK-REBIND.diff` and `CALLBACK-SOURCE-BINDINGS.json` prove exact inverse restoration. No method, assertion, selector, architecture, timeout or resource guard is rewritten.

The complete current `Packages/NotebookKit/Tests` tree equals accepted907a. Callback source4f0350, Package.swift89b156, package lock35b296, NotesSyncKit lock521ee and app lockb72ff2 remain unchanged. Definitions and dependency identities can be reused. **The old native2 PASS cannot qualify changed57f8 production.**

## Original finite bounds

All allocations are future forecasts, not current holds. Every phase needs a fresh actual peer/resource/ownership join. Retained files remain charged after future allocations return.

| Phase | Original command / whole / closure | Additional disk / RAM | Operating disk / RAM |
|---|---|---|---|
| Signing preflight | 90 / 120 seconds, one call | 64 MiB / .25 GiB | 4 / 2 GiB |
| Callback BFT v8 | 1500 / 1800 / 180 seconds | 3 / 3 GiB | 1 / 1 GiB |
| Conditional qualifier v9 | 180 / 240 / 45 seconds | 1 / .5 GiB | 1 / 1 GiB |
| Callback native | 1080 / 1500 / 60 seconds; boot240; cases240/300 | 2 / 3 GiB | 1 / 1 GiB |
| Unsigned iOS Archive | 3000 / 3180 / 180 seconds | 5 / 3 GiB | 4 / 2 GiB |
| Sign/export | 900 / 1200 / 180 seconds | 2 / .75 GiB | 4 / 2 GiB |
| Publication | 900 / 1200 / 180 seconds | .5 / 1 GiB | 4 / 2 GiB |

The unchanged Archive outer6242 retains up to15 seconds of supervisory wait/TERM/KILL grace beyond the controller deadline. Its provider envelope must retain this grace; the outer is not falsely described as a strict3180-second cap. Callback launchers retain their original five-second terminal-wait grace. Missing terminal/physical proof never releases ownership.

Callback3 GiB is the original client forecast, **not** a proved whole-CoreSimulator cap. Fresh native admission must account for owned simulator services and actual peers; original global guards remain.

## Required chain and invocation

Below, `R` means `/Users/m1/builds/notebook-stable-2026121102-57f8ff69-3ffe18bd` and `C` means `R/control-ios-release-01`. Expand them to those absolute paths. Prepared files are not executable admissions.

1. Consume the separate actual source-stage/closure and unused1102 GET. Verify710 inputs, genuine Git HEAD/clean source and original toolchain. No new GET result is claimed here.
2. Under a separate bounded metadata grant, execute exactly `SIGNING-PREFLIGHT.prepared.json` through existing normal501/Aqua and installed profiles. Old6f preflight is not57f8 preflight.
3. Obtain the actual managed plan from `PLAN.archive.prepared.json`. Stage the original exact five-pin sources through the existing cache-copy contract. Bind actual keys/effectiveXcodeArgv, independent copy manifest and source receipt. Mac QA cache output is not automatically the Archive cache receipt.
4. Seal `UNSIGNED-ARCHIVE.actual.json`, `PLAN.archive.actual.json` and fresh admission; then invoke the unchanged root launcher:

       /usr/bin/python3 C/archive_launcher.py C/PLAN.archive.actual.json R/unsigned-archive-01/ADMISSION.json

   Its original managed command uses AppStore, generic/platform=iOS, jobs2, all five shipping targets, pinned resolution and unsigned Archive. Full argv is in the plan. **Mac/native acceptance belongs before publication; it is not a newly invented barrier before unsigned Archive.**

5. After actual Archive PASS, full manifest and external closure, bind sign/export plan/admission and invoke:

       /bin/launchctl asuser 501 /usr/bin/sudo -n -H -u m1 /usr/bin/env PYTHONDONTWRITEBYTECODE=1 DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer /usr/bin/python3 C/post_archive_execution.py C/PLAN.sign-export.actual.json R/sign-export-01/ADMISSION.json

   The original independent canonical copy, unsigned audit, signing/export and exported audit remain. Original archive retained. Existing credentials/environment only; no keychain/TCC/trust changes.

6. Complete changed-source native acceptance, including the exact two callbacks below and separately owned Mac acceptance. Root binds actual result/closure/custody facts.
7. Bind actual IPA size/SHA, five bundles, audits, sign/export closure, source/merge facts and callback evidence. Under a distinct root publication grant:

       /usr/bin/python3 C/publication_execution.py C/PLAN.publication.actual.json R/publication-01/ADMISSION.json

   The original command is `validate_verified_ipa.py 57f8ff693807700e6dc9f177a845c5f1ebc38a91` through normal501/Aqua. **It uploads after validation; no validation-only switch exists.** The immediate original duplicate GET remains, even after the earlier unused-build check. Unknown upload state must be reconciled through ASC before any proposed retry.

8. Separately run the original GET observer and prove actual1102 COMPLETE / VALID / IN_BETA_TESTING, app6840483652, and reciprocal membership in internal group **בדיקה**, ID87e4847f-6797-4b45-af74-739901d9e8df. Old1101 proof does not establish1102. Its historical group receipt was ALREADY_MEMBER_NO_POST. If a new relationship is missing, root coordinates a separate exact-build action.

Before each phase, verify fresh output namespace absence, create only required owned evidence directories501:20, seal actual plans/admission and hashes. Existing ambiguous invocations are reconciled, never overwritten. Preserve the original locks and external two-sample process/device closure. The release helper is used only through its source-neutral functions; its historical f0 SOURCE literal is not the new source identity.

## Exact callback gate

Unchanged selectors:

- `NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure`
- `NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence`

`callback-build/` retains v8. It obtains actual managed keys; qualifies the existing four-pin shared cache by the original owners/leases/locks/pins/tree checks; and copies only eight owned checkout/source-repository trees. Four shared package repositories are not overwritten. It compiles observed NotebookKit-Package, Debug, generic iOS Simulator, jobs2, pinned resolution. Historical scheme discovery is supported by the byte-identical manifest; fresh actual descriptor/bundle binding remains required.

Use the existing launcher with only ROOT_FILL_CALLBACK_MODE set to bft and the fresh admission SHA substituted. It launches `callback_recovery.py bft` in normal m1 Aqua, cwd `R/source/Packages/NotebookKit`. There is no automatic native successor.

If full artifact qualification passes, separately admit its native mode. If compiler exit0 is followed by the **exact same** missing `__TESTROOT__/Debug-iphonesimulator/NotebookKit` bookkeeping entry, preserve that failure and physical closure. Do not edit the xctestrun, invent a library or compile again. The existing v9 `callback-qualification/` continuation applies only after binding new actual:

- BFT exit0/log/source/cache, failure-specific result and physical closure.
- Unchanged newly generated descriptor and actual non-UI NotebookKitTests target.
- Both architecture object/test executable identities and real link-file lists containing exact NotebookKit.o.
- Defined NotebookKit symbols in the executable and absence of a NotebookKit dynamic load.
- Real bundle/host/framework signatures and full Products custody.

Old static proof2f90 at `Documentation/QA/iOS-Recovery-20261211-3ffe18bd/Evidence/Callback-BFT-07-Terminal/STATIC-LINK-READONLY.json` supplies the existing probe recipe: lipo -archs, otool -hv, otool -L and nm -arch arm64 -gU on **new actual paths**. Its result hashes remain historical. Shipping Package.swift still declares a dynamic product; the exception is restricted to proved static object linkage of this generated non-UI target.

After qualification PASS and physical closure, v9 native mode consumes the original actual Products/descriptor hashes, not a relocated preserved-products path. One fresh owned iPhone18Pro/iOS27.0/24A434 runs exactly two cases serially, test-without-building, with no repetition/retry flag. The common `R/callback-native-01` namespace prevents two planned native invocations. Required outcome is2 passed /0 failed /0 skipped /0 expected failures, exact names/device/xcresult/source/pins/Products and independent closure.

Both original callback controllers still protect historical app/UI-runner files in `notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-bft-01`. That preservation guard is **not** new-app acceptance.

## Missing actual facts

`PENDING-RECEIPTS.json` identifies source/GET/closure, current managed keys/cache receipt, source57 signing preflight, actual callback compilation/descriptor/products/closure, conditional linkage proof, native2 result/closure, Mac acceptance, Archive/lease/manifest/closure, IPA/audits/sign closure, root merge/publication grant, and actual ASC/group state.

Publication callbackEvidence must use actual testSourceSHA=releaseSourceSHA=57f8 and root qualification of the unchanged710 source, not the old907a→6f equivalence. Current merge facts refer to the selected57f8 product inputs; their "unchanged" field never means unchanged since6f.

No1102 execution or distribution is claimed by this preparation. Existing1101 and all prior failed/partial receipts remain preserved.
