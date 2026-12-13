# Attachment picker ownership

Base: `2a19b71c9c79ff0c0b416a2ff10ca5c07b7b8001`.
Owner: Daniel / Notebook PRO-01, authorized by Gilad. Only the original
`UI/iOS/Attachments.swift` and a new focused fixture are in scope.
FolderAccess, FileOpener, the editor APIs, asset store and renderer are unchanged.

## Original failure established by source readback

The original `AttachmentPicker.shared.present` assigns its `editor` and
`note = editor.loadCount` on every presentation. All four system controllers
hold a weak delegate pointing to that same singleton. If editor A opens picker A
and editor B opens picker B at equal load counts, A's callback reads B and B's
count. The existing fence therefore admits A's selected bytes to B's original
`insertFiles` / `insertPictures` path. An image callback also reads that mutable
destination after awaiting its item provider. Reopening the original editor
does not help if another picker has overwritten the singleton destination.

This is a source-proven failure path, **not an executed baseline Native failure**.
The fixture is committed first and uses only original APIs available at the base.
There is no fake picker, extracted delegate model, substitute editor or store.

## Candidate behavior

The shared entry point remains a presenter factory. Every original system picker
now retains a separate AttachmentPicker delegate using the same Objective-C
association pattern already used by the original FileOpener. That delegate keeps
a weak reference to its exact editor and the original loadCount captured at
presentation. The original post-await loadCount fence and asset-write path remain.
Each delegate accepts only its first completion, cancellation or failure. This
prevents callbacks retained during dismissal from importing the same selection twice.
The presenting-window selection and every picker configuration are unchanged.

## Required Native cases

1. `AttachmentPickerTests/testOverlappingPickersKeepTheirOwnEditorAndCompleteOnce`
   mounts two original editors in actual windows of the foreground host scene,
   invokes the original `.shared.present(.files, for:)`, and retains both actual
   UIDocumentPickers. Equal load counts must not equate their authority. Explicit
   native delegate delivery must copy the first file only beside A and the second
   only beside B; a repeated callback must not add another asset. Source and copied
   bytes are read back. Both source files must remain unchanged.
2. `AttachmentPickerTests/testReloadAndCancellationCannotRetargetLateCallbacks`
   opens a picker, reloads its editor, then opens a second picker in another editor.
   The original controller's incremented loadCount must reject the old callback.
   Cancellation must be terminal even while that native picker/delegate is retained.
   Neither the replacement document nor the second editor may receive late bytes.

These are control/delegate/editor/file-copy Native cases. They do not drive the
Files provider UI, Photos permission, camera, scanner hardware, physical iPad,
multiple foreground scenes or synchronization. The negative callbacks are observed
for 200 ms after explicit delivery. The existing original host must bind this new
test file; no host/controller change is included here.

## Validation state

Swift 6.4.3 iOS parse and `git diff --check` are recorded separately.
Apple typecheck/build/Native: **NOT_RUN** until the original host executes the
frozen source and the two selectors above. A parser or source readback is not
runtime acceptance. No simulator or Mac allocation is held by this work.
