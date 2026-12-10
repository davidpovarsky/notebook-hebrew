# Notebook Live Activity controls — 10 December 2026

## Source and ownership

Product base: `8cd13b0615b518b6c94afe83f7ff478a07c76187` (1.5.2 / 2026120702).
Control implementation: `8cb99a527f953c692b0e07be3405430bc0f23348`.
Branch: `fix/notebook-live-controls-20261210-d2f85ca0`.
Owner: `agent-9ade895c0cc846f6b4cd4ac2ead6b799`, parent conversation `conv-d2f85ca0a5224cbe89f6598b3ced21cc`.

The original Live Activity exposed Resume and a link to Notebook, but no Pause or Cancel control. This change uses the existing NotebookCapture intent pattern, original NotesSyncKit ledger, and existing app host callbacks. It does not alter iTorahShortcutsKit, the 172-action Shortcut, distribution catalog, signing, or release settings.

## Behavior

- Pause carries the activity's exact session and lease. NotesSyncKit validates both under the same durable lock as the state change. A control from another session or an older lease fails without modifying the ledger.
- An active writer keeps its claim. Pause becomes final only after the current batch commits and produces its durable ACK. No stale timestamp or button tap implies that Shortcuts ended.
- The optional `pauseRequested` field tells the app and activity that a pause is pending without advancing the committed count. Older ledger receipts and activity payloads still decode; immutable earlier ACKs retain their own fields.
- Cancel uses the existing fenced `requestCancellation` operation. It never calls interrupted-run confirmation, clears an uncertain claim, or changes the independent outbox. Confirmation that a prior run ended remains in Notebook's existing recovery UI.
- Resume retains the original notification automation and lease validation. The same safe in-app controls remain available when Live Activity is unavailable.
- The compact original widget layout uses native controls. The pending pause label is localized in English and Hebrew; existing Pause/Cancel labels use the original widget translations.

## Validation

The focused NotesSyncKit lane passed **10/10 native XCTest cases** on Mac1, using the frozen combined candidate `4a4ac82fa4177f6df64256035cff1f815b4dfd34`. This includes the three new control tests, all five existing cancellation tests, and the two existing active-pause/stale-claim interaction tests. The source files were verified unchanged before and after the run. `git diff --check` also passed.

Job `job_778012723423` exited 0 in 21.77 seconds (17.63 seconds build, 0.50 seconds XCTest). Its original runner and child PIDs were absent at closure, and the shared operation lock was reacquired and released before the cache transferred to the root integration lane. Peak RSS and per-job incremental disk were not measured; the current shared-volume free-space snapshot is not attributed to this job.

The six-file native evidence bundle is mirrored on GCP and retained in the encrypted Development Archive. Both offload and a restore into a separate local path were verified with the same SHA-256. Exact test names, invocation, source, log hash, closure hash and archive receipt are in [the native SDK receipt](Notebook-Live-Controls-20261210-Receipt.json).

The combined macOS NotebookKit lane subsequently passed **10/10 tests with zero failures or skips** at source `f0b1de974750e5430bdfc747a3568e60aaba4f57`. This includes both live-control host tests, two activity-publication tests, two Nextcloud tests and four file/location tests. The actual service → adapter → NotesSyncKit pause/commit path passed. The first host compile failure exposed a missing adapter overload; the narrow forwarding fix is `17f465d8c915a048148ba4a9de8406d4800bcdae`, and that failed log is retained.

The host run lasted 86.35 seconds on Xcode 27.0 / 27A266a; all 710 frozen source files remained unchanged, its controller/child processes closed, and the operation lock was released. Result SHA-256: `a352f4708bd95635197f16282d4de944c1c05dd895216b6a40f6e751f5d7bbb9`; native log: `c7df9ed63e27dd17404c62be85224e39c1c03a875ac5062e4a511ec695c9acb7`; physical closure: `7154cd07d5269bb4ae75577bebb716c7537244d98ffe1172a20b0589f842c205`. Root owns its separate native archive.

The two iOS-only intent callback bodies were compiled out of this macOS run and are **not credited**. App/widget compilation, live surface rendering and interaction, iOS callbacks and physical-device acceptance require their own root integration receipts; these SDK/host results do not close those gates.

Focused test coverage:

| Suite | Methods | Scope |
| --- | ---: | --- |
| NotesSyncControlTests — native PASS | 3 | Foreign/old fence rejection; active claim and ACK boundary; cancellation retention; old progress decoding |
| NotesSyncLiveControlTests on macOS — native PASS | 2 | Real host/service pause and committed count; activity control state and old payload decoding |
| NotesSyncLiveControlTests on iOS | 2 additional | Actual intent callbacks preserve exact fence and propagate missing handler/rejection |

Root owns the single combined candidate app/widget compilation and GUI/native matrix. The SDK run followed the NotesRichImport worker's explicit native cache release; that cache is now explicitly transferred to root. Existing valid tests are reused except where this model/control interaction requires regression checks.

The pending-pause translation is also retained in `Tools/Localization/notes-sync-live-controls-he.json` at `d1212ea356b3e7aad0d5edbe42acaa9f25d4fc75`. The actual generator was exercised with a temporary output root: all 14 English/Hebrew tables contained the key and format validation passed. No product localization table was regenerated by that check.

## Retained Shortcut artifacts

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Notebook Notes Sync | 37,370 | `7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794` |
| Notebook Notes Resume | 22,709 | `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d` |

Both stored signed files still have the AEA1 header. No genuine iCloud share URL has been established by this work. The recorded two-note native QA0606 pass/replay and the incomplete 132-action Mac manual QA remain separate from current full-workflow and physical-device acceptance.

The subsequent native signed-file installation, canonical workflow identities, iOS-only Resume boundary, verified public catalog and retained iCloud block are documented in [the Shortcuts installation report](Notebook-Shortcuts-Installation-20261210.md).
