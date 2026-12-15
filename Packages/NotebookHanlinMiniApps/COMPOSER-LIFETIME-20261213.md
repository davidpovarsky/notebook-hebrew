# Original MiniApp composer lifetime

## Source scope

Base: `10028f5698cd0defde4ad71c44065c994e36f585`.
Writer: Yoav / Notebook PRO-01 MiniApps, conversation
`conv-3ebed39c804c4c5e8b9c540ddfb68003`.

This change is confined to the Notebook consumer. It preserves the original
Hanlin authoring/controller, native selection capability, embedded content
identity, insertion, Workspace lifecycle queue and coordinated native writer.

## Concrete defect

After a successful insertion, the composer has consumed its one-use selection
binding. Its existing Retry path intentionally does not insert a second block.
Previously that path checked only the NoteDocument object before awaiting
`Workspace.flushEmbeddedContent()`. It did not record presentation retirement
or the editor's original load generation, and it did not revalidate either
condition after that await.

Consequently a retired composer, or an old composer after the same NoteDocument
was loaded again, could return a successful save acknowledgement. A retirement
during a queued native flush could also acknowledge the retired presentation.
These are source-level findings; no execution of the three new regressions is
claimed here.

## Change

The composer captures the existing read-only `EditorController.loadCount`.
It retains an idempotent retirement flag and validates the original note/load
before and after each original native flush, including the UIKit catalog
insertion path. A retired presentation cannot start a Retry, publish a new save
error, or return another successful completion.

The already applied native draft remains `inserted`. An in-flight original
renderer or file write is neither cancelled nor replaced when the presentation
retires. Failure after insertion still belongs to the original note's recovery
path. No payload, persistence protocol, SDK pin, renderer, permission decision,
or accepted test assertion changes.

The composer type changes from fileprivate to internal only so the native test
target can reach the real implementation through `@testable`. No public API is
added. Its UIKit library presentation methods remain fileprivate.

The original `EditorController.restore(text:actionName:)` was read at the base
revision: it uses the existing replace/Undo route and does not increment
loadCount. A valid insertion therefore remains within its original load.
`EditorController.load` increments the same original counter and retires the
previous embedded-content binding.

## New native regressions

`NotebookMiniAppComposerLifecycleTests.swift` contains exactly three cases:

1. A real original insertion/flush succeeds, then retirement makes a further
   Retry return false without inserting or changing the saved native document.
2. The same original NoteDocument is loaded again and rebound through Workspace.
   Its new editor load cannot be acknowledged by the old inserted composer.
3. A test gate delays the original Workspace lifecycle queue. The composer
   inserts once, retires while its actual flush is queued, then the gate opens.
   The original native write completes and retains exactly one instance, while
   the old presentation receives no successful acknowledgement or new error.

The native window, app lifecycle, Workspace, selection and presentation-scope
fixture is derived from the unchanged original
`NotebookMiniAppActionOwnershipTests.swift`
(SHA-256 `85c8367c` prefix at the base revision). The new fixture still requires
the original running regular AppKit application, or an active UIKit scene.
It does not manufacture that lifecycle. Its scheduling gate is not a replacement
store, renderer, permission capability or mocked durability receipt.

All three cases read the actual native file, verify exactly one embedded
instance, compare its original document/instance identities and rich document,
and require the native staged queue to be empty. The pending-save case joins
its gate and original queue tasks during teardown before closing its own windows.

## Validation state and next acceptance

- `git diff --check`: passed.
- Source and original contracts read; peer source review is tracked separately.
- Swift was not found in the GCP PATH or the inspected standard locations.
- Apple compilation: **NOT_RUN**.
- New Native3: **NOT_RUN**.
- Original ActionOwnership5: remains pending its real app-host acceptance.
- Accepted Native15, current adapter14, Native2 and the other20 cases are not
  rerun or relabelled by this source change.
- Original13dc Native59 and UIKit mounted14 retain their distinct source,
  controls, prerequisites and receipts.

A fresh original app-host build is required for this changed consumer and the
three new tests. The frozen AppHost04 attempt is unchanged; its provider-only
failure and prepared same-head retry remain historical and separate until a
reviewed successor is selected.
