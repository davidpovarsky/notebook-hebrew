# Original AppKit print request and completion ownership

## Source candidate

This change is based on 00bbf358cfa5ea62ce10aeeb3e7e46bf3834c8d5. It changes only the original AppKit NoteExporter.print ownership path and adds three focused native fixtures. The public print API, renderer, original NSPrintInfo, layout and resolver protocols remain in use. The existing SaveRequest and UIKit Context9 sources and tests remain byte-identical.

## Concrete original failures

The public print method previously captured the editor inside a main-actor Task. A subsequent document load before that Task ran could therefore create a copy of a later document under the earlier request's title. The request now captures the existing ResolvingDelegate ownership context before scheduling the Task. Its existing load/folder/delegate identity check runs before layout and after any layout suspension or reentrant host callback, and once more before entering the print operation.

The previous keepAlive helper registered the copy after runModal returned and released it after a fixed 600 seconds. That duration did not represent an operation's actual lifetime. The new internal PrintSession registers itself and the original copy before invoking AppKit. Blocking run() releases the copy when its actual result returns. runModal uses AppKit's original didRun callback; the callback transfers only the operation identity and native success flag back to the main actor. An operation can enter only once. A refusal before native entry is recorded separately from a native false result.

The session registry supports callers dropping their local session while AppKit is still using the original view. Completion releases the copy and the exact corresponding registry entry. It neither closes another operation nor changes printing-thread policy.

## Focused native fixture

NoteExporterPrintRequestTests uses the original EditorHarness, editor load, resolver, render path, and real NSPrintOperation. Its three methods cover:

- Same-byte load, another document, source delegate and folder retirement, plus a real resolver callback that reenters the original load during layout.
- Blocking NSPrintOperation.run() writing a private PDF, actual native completion, copy release, duplicate refusal, preserved live editor state, and a prepared request retired before entry leaving destination bytes unchanged.
- runModal writing private PDFs through AppKit's actual completion callback, including release after the caller drops its local session.

PDF fixtures mutate the operation's actual copied printInfo, disable its panels, and validate real PDF bytes and a readable PDF document. They are not evidence of an automated user-facing Save or Print panel.

## Validation state and preserved boundaries

SOURCE-PRESERVATION.json verifies unchanged original sections and selected coupled source/test files against the immutable base. git diff --check passed for the draft. Apple compilation and all three native methods are **NOT_RUN**. The former Linux Swift 6.4.3 path was archived by infrastructure; no replacement compiler was installed, and this candidate is not reported as parsed.

The resolver already preserves first exact-UTF8 target results, including unresolved results, and refuses a new query when its original owner is retired. This print change does not establish that all late preview queries can complete after retirement. A completion callback cannot undo already printed pages. Late preview/output consistency, real printer behavior, user cancellation, window closure, object deallocation coverage beyond the copy lifecycle, and externally changed file contents remain outside this candidate's acceptance claim.

The ownership request is not a promise to freeze every edit made to the same live document before rendering; it prevents a later owner/load/folder/delegate from using an earlier print request.

## Primary API references

- https://developer.apple.com/documentation/appkit/nsprintoperation/runmodal(for:delegate:didrun:contextinfo:)
- https://developer.apple.com/documentation/appkit/nsprintoperation/run()
- https://developer.apple.com/documentation/appkit/nsprintoperation/printinfo

The use of actual completion to retain the rendering copy is a source design conclusion from these APIs and the original Notebook lifetime. Native results remain required.
