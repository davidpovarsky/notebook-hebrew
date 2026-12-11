import Foundation
import SwiftUI
import NotebookKit
import HanlinMiniAppsBridge
import HanlinMiniAppsPicker
import NotebookHanlinMiniApps

@MainActor
public extension NotebookMiniAppDocumentContext {
    init(session: NotebookEditorSession, scopeID: String, instanceID: UUID,
         sourceAppID: String, sourceDisplayName: String) throws {
        guard let document = session.document else { throw NotebookEditorError.noDocument }
        let source = session.source
        let selected = session.selectedRange
        guard let range = Range(selected, in: source) else {
            throw NotebookMiniAppError.invalidSelection
        }
        try self.init(scopeID: scopeID, documentID: document.documentID,
                      projectionID: document.projectionID, revision: document.revision,
                      instanceID: instanceID, sourceAppID: sourceAppID,
                      sourceDisplayName: sourceDisplayName, title: session.draftTitle,
                      source: source,
                      selection: .init(location: selected.location, length: selected.length,
                                       text: String(source[range]), blockIDs: [document.projectionID]))
    }
}

/// The original Hanlin chooser in a Notebook editor host. All rendering, catalog
/// preferences, localized labels and transport are supplied by Hanlin itself.
@MainActor
public struct NotebookEditorMiniAppsPicker: View {
    private let store: MiniAppBridgeStore
    private let context: NotebookMiniAppDocumentContext
    private let inputScope: NotebookMiniAppInputScope
    private let operation: MiniAppOperation
    private let callbacks: MiniAppCallbacks
    private let onOpen: (URL) -> Void
    private let onError: (Error) -> Void

    public init(store: MiniAppBridgeStore, context: NotebookMiniAppDocumentContext,
                inputScope: NotebookMiniAppInputScope = .selection,
                operation: MiniAppOperation = .display,
                callbacks: MiniAppCallbacks = .init(),
                onOpen: @escaping (URL) -> Void,
                onError: @escaping (Error) -> Void = { _ in }) throws {
        guard operation != .custom else { throw NotebookMiniAppError.unsupportedOperation }
        if operation == .replaceSelection, context.selection == nil {
            throw NotebookMiniAppError.invalidSelection
        }
        self.store = store; self.context = context; self.inputScope = inputScope
        self.operation = operation; self.callbacks = callbacks
        self.onOpen = onOpen; self.onError = onError
    }

    public var body: some View {
        MiniAppPicker(store: store, source: context.sourceContext(inputScope: inputScope),
                      inputs: context.inputs(inputScope: inputScope), operation: operation,
                      callbacks: callbacks, onOpen: onOpen, onError: onError)
    }
}
