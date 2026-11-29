# Notebook 1.5 native Shortcuts evidence

App source: `a3d5219a9d4a8abae0a9b34376b3913a07dbe886`  
Version/build: **1.5.0 / 2026112904**  
Device: **Notebook iPhone simulator, iOS 27.2**, `CB658514-C3F0-46F4-8B01-F9815A496CBB`  
Date: **2026-11-29**

The installed app executable matched the corrected build product byte for byte:
`ecd1e16c2d6ad106debe17021a7ce2991ce0a6ebccbc1716cd1cbfac40f1217a`.

## Observed results

| Check | Result and scope |
| --- | --- |
| Main signed workflow | Added through the system import UI as **Notebook Notes Sync**. Manual editor displays the checkpoint folder/file actions and metadata flow. |
| Import-only signed workflow | Added as **Notebook Notes Import**. Manual editor displays the checkpoint/metadata actions. |
| Notification dispatcher | Added as **Notebook Notes Resume**. Original native **Receive request → Run Notebook Notes Sync → Return result** actions render without a missing host action. |
| Actual app action execution | Separate signed QA shortcut executes `syncStatus`. After the normal per-shortcut Notebook permission, Show Result displays literal JSON **null**, as expected with no destination configured. |
| System action catalog | `ShortcutsDiscoveryUITests/testSyncActionIsDiscoverableInSystemEditor` passes: **1 test, 0 failures**. Actual search finds and inserts **Synchronize Apple Notes**, without an unknown/missing host action. |
| Delivery packaging | Deterministic ZIP verified after transfer; each signed entry retains its original SHA-256. Space-separated filenames install the exact routing names without a manual rename. |

The QA fixture is separate from the three shipping workflows. Its installed name is
`Notebook-QA-Sync-Status`; its signed SHA-256 is
`8c72407420dffe8819533d95cb8f24c241d64c1ac843d8aa09ebea5151fd2698`.

## Remaining device gate

This simulator does not include Apple Notes. The imported Notes actions explicitly show
**“This action requires Notes to be installed.”** Settings showed a signed-out Apple Account.
No personal Notes content was accessed.

Consequently this evidence **does not establish** full native Notes export/import,
checkpoint persistence, notification-trigger execution, or physical locked/background
continuation. Those require a device with Notes and the intended personal automation.
The successful status-only run must not be used as a substitute for those results.

## Signed shipping artifacts

| Installed filename | Signed SHA-256 |
| --- | --- |
| Notebook Notes Sync.shortcut | `c7e6c74d0b6493ebc5f12267aa392e2f858c6d07cf8de0aba318ddd67ecf2d75` |
| Notebook Notes Import.shortcut | `e9e675ba4e7cb6215850cb191da4b1d8bc535f0d8f5532144bfa0840a04b004a` |
| Notebook Notes Resume.shortcut | `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d` |

ZIP: **96,070 bytes**  
ZIP SHA-256: `6201b1aa0861f1146ac8b4b6a05b1bb919ecc62631342fd0d1acd43005a070c1`

Oracle ZIP:
`/mnt/development/projects/notebook-wave3-shortcuts-20261129/Tools/Shortcuts/batched-1.5.0/Notebook-Notes-Shortcuts-1.5.0.zip`

Mac ZIP:
`/Users/m1/builds/notebook-hebrew-release-20261127/validation/wave3-shortcut-system-qa/Notebook-Notes-Shortcuts-1.5.0.zip`

## Evidence and harness boundaries

Mac evidence folder:
`/Users/m1/builds/notebook-hebrew-release-20261127/validation/wave3-shortcut-system-qa/`

- `native-shortcut-validation.json`: complete structured receipt and screenshot hashes.
- `qa-status-native-result.png`: actual **null** result; `qa-status-two-native-actions.png`: actual two-action editor.
- `main-space-name-add-sheet.png`, `main-native-editor.png`, `resume-native-editor.png`, `import-native-editor.png`: native import/editor evidence.
- `CatalogDiscovery-a3d5219.xcresult` and matching log/JSON: passing searchable catalog test.
- `SystemRemote-r4.xcresult` and matching log/JSON: interactive completion harness, clean exit 0.
- Earlier interactive r3 reached its bounded 850-second deadline after collecting main, dispatcher and status evidence. It is not presented as a passing automated test. Initial preflight/harness failures remain in their original logs.

The iOS 27 Library initially reports “No actions” for imported files. Their manual
editors render the actual payload, and the QA fixture executes successfully. Independent
unsigned/XML/signed hash review found no signing payload loss. Screenshots and xcresult
bundles stay in the Mac evidence folder; only reports/receipt metadata are committed.
