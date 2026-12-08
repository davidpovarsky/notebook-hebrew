# Notebook native inline-content recovery — 2026-12-09

Owner: B, conversation conv-f19b6fc77c8943949985c2d70c6f8cf0.
Base: 8cd13b0615b518b6c94afe83f7ff478a07c76187.
Branch: feature/notebook-inline-miniapps-20261209-f19b6fc7.

## Honest acceptance state

This change implements the original Notebook TextKit object seam, native view hosting and single-note persistence adapter. Thirteen focused tests are authored. GCP has no Swift compiler; the root owner must run one combined native gate with the restored original EditorSDK. At this checkpoint no native test, Hanlin renderer interaction, seven-example acceptance, physical-device acceptance or release is claimed.

Original EditorSDK core hooks from A's approved patch (SHA-256 8afe17047ee269067e15203d0228be1723de0fc518ee29eab79d8e4f2d160189) are composed in the four EditorController files. The source commit ba393eb07440a8484ed0f25f9fe67eb452a51f0c supplies the original six SDK files, FormatCommand and original tests. Integrate that commit before this change. No SDK runtime was copied here.

## Native source format

NotebookEmbeddedContentFormat uses the existing MarkdownParser/AsciiDocParser and exact UTF-16 source ranges. Each supported block has three lines: an ordinary readable link, a summary, and one metadata comment. The comment contains a versioned native envelope and the exact original HanlinRichDocument JSON bytes as Data. Notebook does not parse/reimplement the original Hanlin language.

A separate hidden native document metadata comment carries a stable UUID allocated once, in the same original note edit as the first block. It is not derived from a pathname. Moves retain it. Duplicate/import-as-copy must explicitly remap the document and instance IDs by calling the original Hanlin reidentified API before insertion.

The native envelope separates documentID, instanceID and reusable appID. It includes revision, payload SHA-256, last operationID and parent digest. Unknown native envelope versions or fields stay byte-for-byte in source, without execution. Original Hanlin JSON remains opaque; the host must reject unsupported original formats and must not drop unknown original fields when re-encoding.

The first wave keeps state in the note itself so source, state, normal Undo, NoteHistory, unsaved recovery and NSFileCoordinator atomic replacement share one authority. The research's proposed sidecar layout was not a finalized format and had an unresolved cross-file publication boundary. Assets/full runtimes and cross-app shared storage remain separate gates; this change does not create a sidecar database or a new sync engine.

Bounds are 128 KiB original payload, 256 KiB encoded source block, 16 blocks per note and four explicitly activated renderers. Decoding stops at the block count limit. Literal code, malformed/ambiguous document IDs, duplicate instances, foreign documents, oversized data and stale CAS never execute. Unsupported comments remain folded while their ordinary fallback stays readable.

## Root app integration API

All types are in NotebookKit:

- configureEmbeddedContent(document: NoteDocument, allowedAppIDs: Set<String>, factory: NotebookEmbeddedContentFactory) throws
- embeddedDocumentID: UUID?
- insertEmbeddedContent(_ content: NotebookEmbeddedContent) throws -> NotebookEmbeddedContentCommit
- flushEmbeddedContent() async throws
- closeEmbeddedContent() async throws

The factory type is @MainActor (NotebookEmbeddedContent, @escaping NotebookEmbeddedContentChangeHandler) throws -> NotebookEmbeddedContentPresentation.
The change handler is @MainActor (Data, String) throws -> Void: original JSON UTF-8 bytes and a bounded readable summary.

NotebookEmbeddedContentPresentation.init takes view: AnyView, commitPendingChanges: @MainActor () async throws -> Void, replaceDocument: @MainActor (Data) throws -> Void, revoke: @MainActor () -> Void.

Bind after loading the correct native NoteDocument. Keep a strict appID/action allowlist. Before leaving a note, changing native editor or suspending, await flush/close and retain the draft on failure. Synchronous load revokes callbacks; it is not an input-drain receipt. The host must wire the asynchronous lifecycle before product release.

An original onChange callback stages a native source edit only. It is never a durable ACK. The flush sequence awaits the original controller input frontier, then the existing NoteDocument save queue, then checks exact receipt metadata in savedText, no unsaved changes, no move/conflict/deletion/closed note and the same editor generation. Held or failed writes throw. Authoritative Undo calls original replaceDocument and rotates the host callback generation. Late callbacks from the old note or pre-Undo renderer cannot write.

Root must keep a thrown staging error in its factory until resolved; Hanlin's Void onChange cannot itself propagate the host exception. The factory commit closure must throw that error after the original input barrier so an invalid/stale draft is never reported saved.

## Original Hanlin dependency closure

Repository: https://github.com/davidpovarsky/hanlin-ai
Published original candidate: e3a9e1f656647fb6c3f9608617e90df87569188a.
No canonical local checkout path was inspected by B; root owns pin approval and dependency setup.

Consume the original packages from one checkout retaining sibling paths:
Packages/HanlinPresentationSDK, Packages/HanlinPlatform, Packages/HanlinAgentSDK.
Requested products: HanlinChatUI, HanlinPresentationKit and HanlinRichUI.
The complete unchanged manifests and blob identities are in Notebook-MiniApps-Hanlin-e3a9-Manifests.json.

The public package requires Swift tools 6.2, iOS 27, macOS 26. Original HanlinChatUI depends on the original HanlinRichUI, HanlinPresentationKit, HanlinLocalization, HanlinPlatformContracts, and (iOS/Catalyst) hanlin-streaming-markdown at 104aebfa14f30c6e516fff446e39d4e9d5ebd04b. Original package-level resolver requirements remain intact; don't rewrite an external manifest to hide dependencies. The full HanlinApplication/private application runtime is not required for this declarative view.

Exact original APIs at that revision:

- HanlinPresentationKit/HanlinRichDocument.swift: decodeJSON(_ json: String, expectedIdentity: PresentationMessageIdentity? = nil) throws; encodedJSON() throws -> String; validate(expectedIdentity:) throws; reidentified(to:) throws.
- HanlinRichUI/HanlinRichDocumentCatalog.swift: OpenUICatalogs.richDocument(appID: String, containerID: UUID, documentID: UUID, source: String = "", plainText: String = "", capabilities: Set<String> = []) throws -> HanlinRichDocument.
- Identity mapping: appID remains reusable; containerID is native documentID; original documentID/messageID is independent instanceID.
- HanlinChatUI/HanlinRichDocumentController.swift: init(); commitPendingChanges() async throws; replaceDocument(_ document: HanlinRichDocument) throws; hasPendingChanges; isCommitting.
- HanlinChatUI/HanlinRichDocumentView.swift: init(document: HanlinRichDocument, controller: HanlinRichDocumentController? = nil, onChange: @escaping @MainActor (HanlinRichDocument) -> Void, perform: @escaping @MainActor (PresentationAction) async throws -> PresentationValue).
- Original perform callbacks get only the typed action; they must pass the root's actual grant/identity/action broker. No arbitrary URL, filesystem, native bridge or network authority is added by this adapter.
- The e3a9 original view has its original input-host integration and original controller reset/frontier fixes. Consume it whole. Do not substitute the older bfba view/controller.
- The RichDocument model blob is unchanged from bfba58f7bc08b56a341c84d8fc1807e816365eac (421b5546e4677b4950b2df5eeee240ace3402c30); the view/controller/manifest are newer.

Original same-version JSON decoding is Codable; unknown fields are not promised round-trip retention by this source. Keep unsupported original payloads opaque/read-only unless the original owner exposes a preservation contract. The raw native payload stays intact until an explicitly accepted update.

## Required gate

Run the original SDK tests and NotebookEmbeddedContentTests once in the root-owned combined Mac checkout. The new tests distinguish native persistence/geometry/security fixtures from actual Hanlin runtime acceptance. The latter still requires original renderer mount, multiple independent live controls, actual input commit, disk close/reopen, UI inspection and platform lifecycle tests. The root retains all release decisions.
