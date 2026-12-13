# Original UIKit writing accessibility action lifetime

Source base: 24c011fd9f495fba5f60da7911351469b16dfce0.

The original text view exposes a checkbox action for the current writing
selection. Its former closure retained only the editor and the old task label:
calling a retained action after another selection or document load used
toggleChecked on the new selection. The current source check keeps the action
within its original loadCount, inspectionGeneration and exact selected range,
and requires the original text view to remain focused and editable. All state
already belongs to EditorController. No new editor state, text snapshot,
replacement implementation or alternate action API is added.

The original localized label, toggleChecked implementation, undo registration,
announcement and reading-mode accessibility actions are unchanged. The closure
returns false before any mutation or announcement when its context is stale.

## Original Native host scope

Three additive methods use the existing NotebookEditorSession, NoteEditorHost,
foreground UIWindow, actual textView.accessibilityCustomActions and the public
UIAccessibilityCustomAction.actionHandler API:

- A current action toggles only its own task, retires after editing, and keeps
  the original undo/redo and fresh reverse action working.
- A retained action refuses a different selection and still refuses when the
  caret later returns to the original range; a fresh action works.
- Same-byte and different-byte public loads both retire an earlier action even
  after original SDK selection and focus are restored to the identical range;
  the freshly exposed action remains usable.

All21 prior host methods and their helpers are byte-preserved. Removing the
single new section reconstructs the entire previous fixture exactly. The
SOURCE-PRESERVATION receipt records the hashes and all24 method names.

These are native custom-action handler and lifecycle checks, not a claim that
the system VoiceOver service or its spoken output has been exercised.

## Validation state

Swift6.4.3 on Linux parsed the two changed files for the iOS and macOS target
triples without diagnostics. This is syntax only: Apple SDK type checking,
fresh BFT and the selected Native3 methods are NOT_RUN at this source commit.
No accepted Native9, Workspace4, reading-mode XCUI or other cohort is replayed.

Primary API references used for the unchanged original custom-action surface:

- https://developer.apple.com/documentation/uikit/uiaccessibilitycustomaction/actionhandler
- https://developer.apple.com/documentation/uikit/uiaccessibilitycustomaction/init(name:actionhandler:)
