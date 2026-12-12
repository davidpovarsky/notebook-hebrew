# Original inline MiniApp web links

This component follows Notebook source `7fce2d093d0596d3c016c7aeaecb40bc642e7717`.
It is separate from PRO-02's frozen `57f8ff693807700e6dc9f177a845c5f1ebc38a91`
release. No final integration target has been selected by this change.

## App behavior

The Notebook app explicitly installs `NotebookMiniAppsHost.webLinkActions(in:)`
with the same real `Workspace.shared` used by its original native scenes.
An original Hanlin `open_url` event may request opening an absolute HTTP or
HTTPS address with a nonempty host. Its address is passed unchanged to the
original `Workspace.editor(_:open:)` URL path and original system opener.
Relative addresses, opaque HTTP addresses, other schemes, generic saved action
IDs, file/note navigation and other operations remain outside this supplier.

The supplier captures the real Workspace weakly. It calls the original
per-invocation native-context validator immediately before its synchronous
dispatch, with no suspension between validation and the effect. The existing
route's identity, root, window, mount, note, generation, cancellation,
configuration and post-await checks remain unchanged. The supplier does not
await the renderer's own pending-input barrier from within that callback.

A `null` result acknowledges dispatch only. The original native URL callback
returns no browser acceptance result. Opening another app may change the
foreground/key-window state; the unchanged post-await validation can then reject
the returned action. That check cannot reverse a dispatched link.

## Ownership and dependencies

This adds one focused helper to the existing NotebookMiniAppsHost target and
uses it from NotebookApp. The target already declares NotebookKit,
NotebookInlineMiniApps and the original HanlinPresentationKit. No package
reference, product graph, runtime, persistence layer, native writer, external
AI principal or shared storage permission is added.

Existing Host/Route/Inline source and the original consumer14 plus ownership5
fixtures remain byte-identical. The current consumer19 source-stage and all
previous acceptance receipts keep their original input vectors.

## Validation status

Five additional focused XCTest methods exercise the actual supplier using a
recorded synchronous dispatch port, without opening a browser. They cover
preserved addresses and effect order, invalid addresses, unsupported events and
saved action IDs, repeated native validation and stale denial, and propagation
of a dispatch failure.

At source creation, compilation and these five native test methods are NOT_RUN.
The original real-window ownership tests are separate; these injected-dispatch
checks cannot establish physical browser behavior or a multi-window run.
Actual results must be attached before this follow-on is accepted.

README and the Unreleased changelog describe this development integration.
There is no new visible control or changed existing README picture. No release
version, frozen product, upstream pull request or repository metadata changes.

## Composition with the original editor reload fix

The component now also includes the exact original four-path delta from
`9a8fc8d973b914e39f4260fd369c66adcfe5c80d` to the accepted editor component
`2a3ad789e022124a1b7ff75d588f42dbda95638d`. All four current preimages were
byte-identical to that original preimage before applying it. Three production
leaves publish the original controller load completion, mirror its existing
loadCount in NotebookEditorSession, and retire embedded activation on a changed
load epoch. The original callback reentrancy guard prevents a replacement load
from receiving a stale scroll mapping. No independent document generation,
storage acknowledgement or writer is introduced.

The fourth leaf is the original EditorSDKPresentationRetirementTests fixture.
Its original five cases and five added cases are carried unchanged. Original
AppKit5 execution belongs to source2a3 (RESULT9d790 / FULLc6f65447); it is not a
new execution or a full acceptance claim for this composition. The independent
file-chip presentation and native root/scope additions from the MiniApps branch
remain intact. UIKit4 remains pending on its exact existing fixture.

The current inline target still selects only its explicit14 +5 +5 =24 methods.
The separate SDK fixture is not silently counted in those24. No package pin,
Hanlin source, current app graph, original14/ownership5/web-link5 body, frozen
release57f8, or final merge is changed by this composition.
