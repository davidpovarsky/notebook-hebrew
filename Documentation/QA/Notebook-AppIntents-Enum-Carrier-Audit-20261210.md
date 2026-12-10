# App Intents enum and native carrier audit — 10 December 2026

## Finding and correction

The f0 source and actual generated metadata contain14 cases. The closed native picker evidence establishes **12 visible choices**, not the complete menu cardinality or global absence of two cases. The earlier wording “12-case native enum” was too strong and is superseded by this qualification.

The native copied checkpoint action has an original-product prefix in its outer WFWorkflowActionIdentifier and a QA BundleIdentifier in its descriptor. That is an observed serialization difference, **not proof of a wrongly dispatched app**. No dispatch was performed by this audit. No product source fix is justified from these two observations alone.

## Exact source and metadata checks

Frozen source f0b1de974750e5430bdfc747a3568e60aaba4f57 was compared with product8cd13b0615b518b6c94afe83f7ff478a07c76187, whose Config/Shared.xcconfig specifies2026120702.

| File | SHA256 at both source revisions |
|---|---|
| Packages/NotebookKit/Sources/NotebookKit/Files/AppleNotesSyncIntent.swift | ade29e27d6b2c1de2a4c40893a01d1accecb1af48bd3e802045f06405b723bd5 |
| Notebook/AppleNotesSyncIntent.swift | 3d869d13e4be03ad8bd0ab468ae8c2191ebc532b737571c3bc2994932b2bbd3b |
| Notebook/NotebookShortcuts.swift | 2395a4d9e54754ab655885438415096d0a32b1f4cb7b3991534a676a24b50253 |

Recovered0606 source997af1f0590eb7270d240acdee2674bf586817f5 also has the identical14-case enum file. It cannot be assigned a12-case definition just from its version label. A historical pre-checkpoint source368710373f4616058a188ae465591cc17f16db91 has12 cases, but this does not identify a currently registered app.

The two cases not observed in the captured picker are checkpointSync and finishNotification. checkpointSync entered af4c492682e087b69b5b7a9abed8e29a5c11d0b7; finishNotification entered62bd20c8fc79ccbc7b09bb46ca760bf1b70ade2a. Both declarations and display entries are unconditional. checkpointSync bridges to batchCheckpointJSON. finishNotification execution is handled by the iOS host; the non-iOS bridge throws invalidManifest, while its enum case and display metadata remain present.

No custom allCases/manual CaseIterable override, enum extension, options provider, resolver override, persistentIdentifier or intent migration mapping was found in the inspected Swift source. The action uses the ordinary Parameter default.importFiles and a summary of action with files/payload. This is a source inspection, not a runtime invocation of allCases.

Actual app metadata is /mnt/development/projects/notebook-native-evidence-d2f85ca0/mac-qa-prepared/actual-app-extract.actionsdata,12072B, SHA256a6b3fcd2023a5c2bf67a8cae7315ccfbb92887c8452e073b0f58f5a7c05d4c80. It contains14 cases in declaration order: checkpointSync ninth, finishNotification fourteenth. Their entries contain identifier and nonempty displayRepresentation only, with no per-case hidden/availability fields. The enum/action are discoverable, assistantOnly=false, with wildcard availability. The action parameter references AppleNotesSyncAction and records dynamicOptionsSupport0.

Both English and Hebrew display keys occur once in the main app and NotebookKit source resources. These selected entries match0702. Whole localization files have other changes; the audit does not claim full-file equality or a fresh native localization lookup.

## Package, type and action identity

The actual intent identity is AppleNotesSyncIntent / Notebook.AppleNotesSyncIntent /8Notebook20AppleNotesSyncIntentV. The enum is AppleNotesSyncAction / NotebookKit.AppleNotesSyncAction /11NotebookKit20AppleNotesSyncActionO. effectiveBundleIdentifiers and bundle-specific mangling maps are empty in the captured metadata; the literal original product bundle prefix does not occur there.

The original package chain is NotebookIntents → NotebookKitIntents → NotebookCaptureIntents. NotebookShortcuts provides NewNoteIntent and AppleNotesSyncIntent(action:.importFolder). Its generated auto-shortcut action identifier is the bare AppleNotesSyncIntent. No original-product bundle alias is hardcoded by these source mappings.

Compiled manual175 SHA256e02ab29522da9a658f0c2565c1fcc9fbd8a4b81ebd07236c10edcc2fd364f410 has11 sync actions with the exact QA descriptor bundle. The copied native checkpoint534B SHA2568038bb0b8f433b79de1958bbc068e1bd615136aca7005da822499c48e18a066d differs only at WFWorkflowActionIdentifier. All parameters are semantically identical, including UUID9395A055-C1D9-5DB5-90BE-FD7736A0C064, QA bundle descriptor, TeamIdentifier and literal checkpointSync.

A native-authored Apple Create carrier SHA2567a4451b7866608c8f0121e82f95cc5e1f536ff0872a5cf6f3b62c79b596dc80f has outer identifier com.apple.mobilenotes.SharingExtension and descriptor bundle com.apple.Notes. Thus matching the outer prefix to the descriptor bundle is not a universal routing invariant. This counterexample does not prove Notebook alias correctness or its dispatched host.

## Limits of the native picker receipt

Closed capture CHECKPOINT-PICKER-LATER.json at18:02:58.764249 UTC has SHA256142adb3ab7cc3cdb15175e711019af06c1638ca53f3b0d4b7fe8853bb7d37029. It records frontmost Shortcuts, eight windows, MENUS0 and SHEETS0. It does not enumerate picker items or prove scroll extent.

Its screenshot SHA256e595e5e458658d06866b407939143f06b7d24024d1dd63062feb9fdbae52d1f8 shows12 visible action rows below Variables according to the native owner's closed-image review; menu outlines and absence of a visible scroll arrow are not a complete enumeration proof. The captured14-case metadata remains a separate, verified fact.

A version-only diagnostic with constant definitions can test copy/registration selection. It cannot alone resolve viewport limitations or imported-carrier interpretation. Actual0702 IPA metadata and the new2026121001 copy were not independently extracted in this audit. No additional native query, run, cache reset, service change or GUI action occurred.

## Machine receipt and primary references

The complete machine receipt is Evidence/AppIntents-Enum-Carrier-Audit-20261210/SOURCE-AUDIT.json, SHA256af982afbdd0c28bba45904d5e9a4cda200360e16ca8675b640c4a9d525fefe16. It retains full source comparisons, metadata case flags/order, localization entries, native carrier comparison and exact closed evidence paths/hashes.

Apple documents AppEnum as static values, with CaseIterable and display representations; it separately identifies an intent type and its containing bundle, and describes AppIntentsPackage dependencies for shared definitions. The retrieved public documentation does not define the required serialized Notebook WFWorkflowActionIdentifier prefix.

- https://developer.apple.com/documentation/appintents/appenum.md
- https://developer.apple.com/documentation/appintents/persistentlyidentifiable.md
- https://developer.apple.com/documentation/appintents/appintentspackage.md
- https://developer.apple.com/documentation/appintentstesting/anyappintent.md
- https://developer.apple.com/documentation/appintents/configuring-the-runtime-behavior-of-your-app-intents.md
