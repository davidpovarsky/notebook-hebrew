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

## Validation status at source handoff

`git diff --check` passed. Native compilation, native test execution, live surface rendering and physical-device acceptance are **pending** at this checkpoint. Source inspection is not credited as a native pass.

New focused tests:

| Suite | Methods | Scope |
| --- | ---: | --- |
| NotesSyncControlTests | 3 | Foreign/old fence rejection; active claim and ACK boundary; cancellation retention; old progress decoding |
| NotesSyncLiveControlTests on macOS | 2 | Real host/service pause and committed count; activity control state and old payload decoding |
| NotesSyncLiveControlTests on iOS | 2 additional | Actual intent callbacks preserve exact fence and propagate missing handler/rejection |

Root owns the single combined candidate app/widget compilation and GUI/native matrix. Focused SDK tests run after the prior NotesRichImport worker explicitly releases the shared native source/cache. Existing valid tests are reused except where this model/control interaction requires regression checks.

## Retained Shortcut artifacts

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Notebook Notes Sync | 37,370 | `7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794` |
| Notebook Notes Resume | 22,709 | `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d` |

Both stored signed files still have the AEA1 header. No genuine iCloud share URL has been established by this work. The recorded two-note native QA0606 pass/replay and the incomplete 132-action Mac manual QA remain separate from current full-workflow and physical-device acceptance.
