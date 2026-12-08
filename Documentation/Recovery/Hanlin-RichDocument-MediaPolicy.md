# Original Hanlin live media policy contribution

## Exact base and ownership

Original repository: https://github.com/davidpovarsky/hanlin-ai
Base: e3a9e1f656647fb6c3f9608617e90df87569188a
Owner mailbox: https://app.asana.com/0/0/1221302992104434

This reviewable patch targets the original PresentationSDK. It was constructed from the exact original source without modifying the active Hanlin checkout, its owner branches, runtime JavaScript, catalogs, persistence or compiler. The Notebook integration owner may apply it to a separate original contribution branch for review and the coordinated native gate. It is not an approved new product pin or an acceptance receipt. The existing Notebook public adapter continues to refuse mounting until the original boundary qualifies.

## Frozen API

- OpenUIMediaPolicy: Sendable, Hashable, with inherited and bundledOnly cases.
- OpenUIRendererConfiguration: existing initializer parameters retain their order and defaults. Append mediaPolicy: OpenUIMediaPolicy = .inherited, then bundledImages: [String: Image] = [:].
- HanlinRichDocumentView initializer order: document, controller = nil, configuration: OpenUIRendererConfiguration = .bundled, onChange, perform.
- HanlinRichDocumentEditor initializer order: document: Binding<HanlinRichDocument>, controller = nil, configuration: OpenUIRendererConfiguration = .bundled, actions = [], perform.
- HanlinMarkdownView appends mediaPolicy: OpenUIMediaPolicy = .inherited after retentionID.

Notebook must pass OpenUIRendererConfiguration(mediaPolicy: .bundledOnly) to both the original inline View and the original Editor. Do not substitute localPreview: that mode intentionally lacks the live commit contract. The default remains inherited for existing original Hanlin callers.

## Boundary implemented in the original components

The original native image mappings use only exact, already-resolved trusted image values under bundledOnly. A model string becomes a dictionary key, never an AsyncImage URL or a host resolver callback. Custom native mappings and non-original resource directories are unavailable in this mode.

The existing WK runtime loads index-bundled-media.html with the unchanged original bridge.js and bridge.css. The page CSP permits images/media only from its original local bundle origin, forbids network connections, and retains the same script/runtime. WK read access stays at the original resource directory. Automatic navigation may only target the exact restricted entry point. Refresh remembers that entry point; a policy change replaces the WK owner and fences the old native tree/generation. Explicit typed host actions still pass through the original authorized handler; this policy grants no action permission.

The bundled image-placeholder.svg is a small real resource used as the native integration suite's positive bundled-image witness; it is not a screenshot or alternative runtime.

Original Markdown continues using its existing renderer and resolvers. After host styling, the policy retains only its asset-catalog/bundled-resource image grants and removes remote grants. The pinned original Markdown implementation rejects arbitrary file/data/http sources and nested bundled-resource paths. Automatic citation icon acquisition and inherited link/image attributes on macOS are suppressed for this mode. No Markdown/OpenUI source is rewritten or filtered.

## Native tests authored, not executed in this lane

The patch adds six functions with ten total cases to the original OpenUILocalPreviewTests suite:

1. All four native image mappings: shipping AsyncImage loopback positive control followed by restricted mounting, zero new accepted sockets and no legacy resolver invocation.
2. Both original HanlinRichDocumentView and HanlinRichDocumentEditor: two real original runtime parts, original marked native input and commitPendingChanges ACK, accepted snapshot and zero media requests.
3. React: actual bundled SVG decode, blocked HTTPS image CSP event with zero new sockets, foreign-file image failure, original Refresh retention, and refusal to navigate to the permissive sibling HTML.
4. Trusted native image lookup: actual supplied image view, no image grant for an unlisted file URL.
5. Non-original assets/native mappings unavailable while the original bundled live targets remain supported.
6. Original Markdown image permission filtering retains its two bundled resolvers and removes remote grants.

The existing loopback test fixture now counts accepted sockets as well as completed HTTP requests, so an accidental TLS attempt cannot look like a successful no-network result. The test uses no URLProtocol substitute or alternate media loader.

Hanlin-MediaPolicy-NewTests.swift is the exact authoring excerpt embedded into the patch, not a new target or a standalone test suite. Hanlin-RichDocument-MediaPolicy-Manifest.json records original and resulting source SHA-256 values.

## Verification and remaining gate

git apply --check against the exact original e3a9 checkout: PASS.
Native compile/execution: NOT RUN by B; owned by the parent coordinated Mac gate.
Existing original preview/media/input regression tests remain required because their implementation paths changed.
The new UIKit tests do not establish macOS interaction, physical-device behavior, original owner acceptance, Notebook inline end-to-end acceptance or TestFlight availability.

Only after original contribution review/native acceptance may the owner select an exact new immutable original pin. Notebook's existing-payload path must use validatedDocument before original authoring so unknown original JSON stays opaque; content(document:title:) is for already-typed original authoring outputs and validates the original identity/profile before creating the native envelope.
