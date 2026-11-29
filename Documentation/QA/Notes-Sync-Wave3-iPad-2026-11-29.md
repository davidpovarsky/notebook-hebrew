# Notebook Notes Sync — iPad Simulator QA, 29 November 2026

## Outcome

English native UI checks passed. Hebrew dark-mode UI, the settings deep link, Advanced controls, the batch-size stepper, and the actual ActivityKit state were verified manually. The final automated Hebrew method did **not** pass: it timed out in the shared debug readiness/fixture wait before navigation. That limitation remains separate from the successful manual observations.

## Build and device

- App version: **1.5.0 (2026112904)**.
- Production source: **a3d5219a9d4a8abae0a9b34376b3913a07dbe886**.
- Final test-harness source: **824e9776ee550885a25da9d5523c25e226d16565**. The release owner verified that its six changed files were tests/documentation and that the simulator app and NotebookKit executable hashes were unchanged.
- Device: **NotebookHebrew-ipad-20261127**, iPad Pro 11-inch (M5), iOS Simulator **27.2**, arm64.
- Device identifier: **51231720-0D9C-4B0A-9B0B-26D842FB3E3F**.
- Every native run used **test-without-building** and the release owner's existing products.

## Verified results

| Check | Result | Evidence |
| --- | --- | --- |
| English/light automated method | **1 passed, 0 failed.** Paused: 100/201, batch 1, Resume. Exporting: 100/201, batch 2, Pause and no direct Resume. Completed: 1/1 and Start. | english-light-r2.xcresult; english-light-r2.summary.json; three exported attachments |
| Hebrew/dark manual UI | Hebrew labels, RTL alignment, native grouped Form, correct 100/201 saved count and Resume; no overlapping controls observed. | hebrew-dark-paused-native.png; hebrew-deep-link-accessibility.txt |
| Settings fallback link | Native system Open confirmation was accepted; the notes-sync URL opened the actual notesSync.settings screen. | native-ui-commands.txt.log; hebrew-deep-link-accessibility.txt |
| Advanced controls | Expanded Hebrew Advanced section inspected. Native stepper changed 100 → 99 → 100 without a crash; increment was disabled at 100. | hebrew-dark-advanced-native.png; native-stepper-evidence.json |
| Larger text | The Advanced interface was inspected at accessibility-large: labels wrapped and controls remained readable. This is not a claim of coverage of every screen at every text size. | hebrew-dark-large-text.png |
| Actual Live Activity | One OS activity was active at 19:38:06 UTC, then stale at 19:40:48 after its original 19:39:30 stale date. The same activity/session retained 100/201 and batch 1. Both app/system Live Activities were enabled; no publisher error was reported. | activity-paused-initial.json; activity-paused-after-stale-date.json |
| Environment restoration | Original **light** appearance and **large** content size restored and queried successfully; owned Xcode/XCTest runners stopped. | restored-ui-state.json; hebrew-dark-r3.receipt.json |

The fixtures explicitly opt into DEBUG QA and call the real prepare, commit and pause service methods against isolated synthetic folders and the durable ledger. They do not inject fabricated progress counts and do not read a personal Apple Notes collection.

## Failures and corrections retained

1. The initial English run exposed a production defect: unconditional batch-size normalization inside an Observable property observer caused recursive setter calls and a stack overflow. The service fix is included in production source a3d5219. The later English test and manual 100 → 99 → 100 control exercise confirmed the corrected behavior. The original crash, structured summary and interrupted-run receipt remain preserved.
2. The first Hebrew run tapped a row beneath the sheet navigation bar: the row midpoint was y119, within the bar's y97–151 region. The test-only correction in commit **1ec3aedeb27affe60ff172a2d7eed238f5c7bd3b** uses short drags inside the visible Form and requires an unobscured row before tapping.
3. The one corrected Hebrew retry timed out in waitForLog before reaching the navigation assertions. Existing logs confirm the intended launch arguments; no new crash or new fixture directory was found. The generic assertion does not record which marker it awaited, so readiness versus fixture completion cannot be proven conclusively. The Xcode process subsequently hung during result finalization and was interrupted; the raw failure and interruption receipt are retained. No pass is claimed for this method.

## Limits

No physical iPad test or physical locked/background notification-automation acceptance is claimed. A Lock Screen widget photograph and an actual interactive Resume tap on that system surface were not obtained. Automatic continuation was disabled in the inspected activity, so its resume capability was correctly false. Actual Apple Notes source discovery/export and the separate Shortcuts catalog checks belong to other acceptance evidence; the synthetic UI fixtures do not substitute for them.

## Evidence location

All raw logs, original screenshots, successful xcresults, partial failed results, hashes and receipts are retained at:

/Users/m1/builds/notebook-hebrew-release-20261127/validation/wave3-ipad-uiqa

The companion **Notes-Sync-Wave3-iPad-2026-11-29.json** records the exact sources, outcome and selected artifact SHA-256 values.
