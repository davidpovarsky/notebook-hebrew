# Native MiniApps acquisition from the existing Notebook Application

This leaf is based on Notebook `04ff9b252d5102ab3c1ef347b150594d1cda548e`. It preserves the existing Torah contribution, displayed-source lifetimes, source association, prompt and native document contracts.

## Original APIs

On the existing `NotebookHanlinApplication.shared` owner, iOS exposes:

```swift
public func nativeMiniAppsServices() throws -> HanlinMiniAppsServices

public func nativeMiniAppsLibrary(
    catalogFilter: @escaping @MainActor (HanlinMiniAppCatalogItem) -> Bool = { _ in true },
    onSelect: @escaping @MainActor (HanlinMiniAppCatalogItem) async throws -> Void
) throws -> AnyView
```

Both use the retained, configured original `HanlinApplicationContext`. Its original initializer already installs the process runtime and registers its model container. Native acquisition therefore permits the existing ready/starting/active Application phases and does not create or wait for an AI conversation, model provider, displayed registration or `HanlinHostSession`.

The SDK still creates its own original MiniApps session through its configured producer. Notebook does not create another runtime, registry, store, credential scope or service implementation.

The library is the original `HanlinMiniAppsLibrary(services:onSelect:)`, including its real transfer screen, transfer lock, selection busy state and errors. Notebook supplies the existing Application admission check, an optional presentation-support filter, and the caller's native selection operation. The default filter keeps all original catalog items; the native document host supplies its exact supported app/runtime predicate. This projects the SAME services catalog and forwards original launch, package management and openInstance closures unchanged. The predicate is checked again when selection enters, before current Application admission is revalidated; it grants no authority. Host and NotebookApp composition belongs to Root's separate leaf.

## Exact lifetime boundary

Fresh services acquisition and each library selection entry validate the current Notebook Application phase, real bound context and actual bundle policy. They do not borrow an AI sheet's lifetime. The native host must validate its actual document/window/access before and after asynchronous acquisition and insertion, and must retain/revoke the returned original mounted handle through that native lifecycle.

**An already-issued services value is not rewritten to expire when Notebook enters a terminal phase.** It retains the original SDK's registered-context/runtime validation. If Notebook retains that context for drain recovery, an old value can remain valid under the SDK's contract. A caller must request fresh services for each new acquisition; this leaf does not claim a broader revocation contract. A successfully delivered mounted instance is document-owned and is not retired merely because a chat sheet disappears.

The configured library callback validates Application admission on entry. It forwards the actual native operation and its error unchanged; it does not manufacture an ACK or relabel an already-applied native effect through a later UI check.

## Source dependency and readiness

The additional original API is the two-file Hanlin component commit `6f1bd7c78a28053fb540edc9068ad02d0d6db56f`:

- `AI_HLY/Downstream/ProductSplitIntegration/HanlinMiniAppsProvider.swift`, Git blob `1a14fd6ab8d73fbf34825ee587e8e4d17a818b0c`.
- `Packages/HanlinPresentationSDK/Sources/HanlinMiniAppsUI/HanlinMiniAppsLibrary.swift`, Git blob `643d6807e758855fbe3bc71078ffb7045002fda3`.

This is an exact component requirement, **not a replacement full-SDK pin**. The coherent original SDK must also retain the existing displayed-lifetime, source-association and H53 Torah-contribution APIs. This leaf changes no submodule, lock or installed SDK.

The Integration package declares `HanlinMiniAppCore` and `HanlinMiniAppsUI` from the same `HanlinSDK` root as `HanlinApplication`. An installed Application subset must include those original products; incomplete installation is an explicit refusal. Bridge-only and full-source selection retain their existing contracts.

The separately recorded original Torah alias preparation/refresh migration remains required for the displayed AI contribution. These native acquisition methods do not change or bypass that callback.

## Validation scope

Four new native cases require the sole genuine Notebook Application context and check no conversation creation by acquisition/library construction, terminal admission without a displayed registration, actual Application identity revalidation, and cancellation of the real caller. They create no context, store, conversation, provider endpoint, token or native fixture grant.

All four cases are **NOT_RUN**. Constructing the original library view is not native UI selection, catalog, transfer, mounted-instance, or focus acceptance. Compilation and execution still require the coherent original Application host. The existing consumer tests are unchanged.
