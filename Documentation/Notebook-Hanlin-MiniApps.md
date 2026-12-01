# Notebook × original Hanlin MiniApps

The optional `Packages/NotebookHanlinMiniApps` package connects the original
Notebook editor SDK to the original `HanlinMiniAppsBridge` and
`HanlinMiniAppsPicker` products. It does not copy a renderer, register an engine,
create a widget database, or replace document storage.

## Dependency ownership

Supply an absolute path to the **pinned original** Hanlin package before resolving:

```sh
export NOTEBOOK_HANLIN_BRIDGE_PACKAGE=/path/to/hanlin-ai/Packages/HanlinMiniAppsBridge
```

The integration baseline is Hanlin commit
`2d1a67aa3f79d92c9ae7db2380827f8b01adff60`,
`Packages/HanlinMiniAppsBridge` tree
`0c403db39666eb3b669d5d17e7afd901835f22e6`.
The source package was clean when this tree was inspected. The embedding
product retains its own exact dependency lock and one native runtime owner.

Products:

- `NotebookHanlinMiniApps`: typed context, original transport result consumption,
  and durable acknowledgement sequencing.
- `NotebookEditorMiniApps`: creates that context from `NotebookEditorSession`
  and presents the actual `MiniAppPicker` view.

The existing App Group transport requires the original group entitlement in both
participating apps. The adapter accepts an already authorized `MiniAppBridgeStore`;
it does not change signing, credentials, entitlements or account authorization.

## Document and instance binding

The host supplies an authenticated scope ID, stable logical document ID, native
projection ID, revision and persistent instance UUID. Two occurrences of the same
MiniApp use different instance UUIDs. A full-window and inline presentation of the
same occurrence reuse the same UUID. These values are transient transport context;
the shared document provider remains responsible for their persistence.

The default input scope sends only the selected text. Full-projection text is sent
only with `.document`. UTF-16 selections are checked against the actual source,
including surrogate boundaries. A draft digest binds a returning result to the
same unsaved text without transporting the rest of that text for selection input.
Opaque scope, document, projection, app and revision identifiers are compared as
exact UTF-8 bytes. Canonically equivalent Unicode is not authority to consume a
different request. Selection block IDs and host receipt identities use the same rule.

Use the original picker from a sheet or panel:

```swift
let context = try NotebookMiniAppDocumentContext(
    session: session,
    scopeID: authenticatedScopeID,
    instanceID: existingInstanceID,
    sourceAppID: hostBundleID,
    sourceDisplayName: "Otzaria"
)

let picker = try NotebookEditorMiniAppsPicker(
    store: originalBridge,
    context: context,
    operation: .display,
    onOpen: openOriginalMiniAppsURL
)
```

For **inline interactive rendering**, use the editor SDK's
`NotebookEditorEmbeddedContentHost` and supply the actual existing Hanlin view
from the host's runtime owner. Activation is lazy and bound to document,
projection and instance identity. This transport adapter does not claim that
a separate MiniApps application or every Hanlin runtime is embedded inline.

## Applying a result

`NotebookMiniAppConsumer.commitResult` passes the unmodified original
`MiniAppInvocation` and `MiniAppResult` to the document authority. Unknown
JSON, file references and result metadata are not flattened to text.

The host transaction must:

1. Revalidate the current account/Space grant and the request's projection.
2. Enforce the captured revision and preserve all unsupported blocks/metadata.
3. Store the requested edit **and its request UUID receipt atomically**.
4. Return a `NotebookMiniAppCommitReceipt` only after that receipt is durable.

The adapter acknowledges the original bridge result only after this callback
succeeds and the receipt's request, scope, document and projection match. A thrown
error or mismatched receipt leaves the result pending. A queued request or an
in-memory editor draft is never a durable commit.

`.replaceDocument` refers to the captured **editable projection**, not all
opaque blocks in a shared document. An operation cannot escalate from `.display`
to an editing operation on its return.

After a process ends between host commit and bridge acknowledgement, call
`recoverCommittedResult`. Its host callback only reads the existing durable
request receipt. It never applies the edit again. This path can acknowledge a
historical receipt even if the document has subsequently advanced, without
rewinding later edits. Missing or uncertain receipts remain pending.

`presentResult` handles display, error and cancelled results. The result stays
pending if the presenter fails.

## Migration and acceptance

Notebook's current local `NoteDocument`, history, coordinated writes and
conflict handling remain unchanged. This package is optional and is not added to
the existing app's release graph automatically. PRO-03 owns the concrete host
wiring, entitlements, three-app acceptance and release.

Focused tests exercise the actual original bridge against isolated temporary
files: instance separation, selection privacy, UTF-16 rejection, rich result
preservation, commit-before-ACK recovery, identity/revision/draft fencing,
invalid receipts, display retry and operation escalation. Native test evidence
is recorded separately; typed transport acceptance is not an assertion of
full inline runtime, three-app storage, background or physical-device acceptance.
