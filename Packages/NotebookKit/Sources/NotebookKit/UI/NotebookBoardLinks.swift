#if ITORAH_BOARD
import SwiftUI
import iTorahBoardApple
import iTorahBoardKit

/// Installed by the authenticated Unified Documents host. A note carries only a board UUID.
/// Resolve and commit must each enforce current account, workspace and access.
@MainActor
public final class NotebookBoardLinks: ObservableObject {
    public static let shared = NotebookBoardLinks()
    private init() {}

    public typealias Resolve = @MainActor (UUID) async throws -> BoardPaperSession
    public typealias Commit = @MainActor (BoardDocument, BoardOperation, [String:Data]) async throws -> Void
    public var resolve: Resolve?
    public var commit: Commit?
    @Published var routeID: UUID?

    public static func markdown(_ id: UUID) -> String {
        "[\(String(localized: "Board", bundle: .module))](itorah://board/\(id.uuidString.lowercased()))"
    }

    static func route(_ url: URL) -> Bool {
        guard url.scheme?.lowercased() == "itorah", url.host?.lowercased() == "board" else { return false }
        guard url.query == nil, url.fragment == nil, url.user == nil, url.password == nil, url.port == nil,
              url.pathComponents.count == 2, let id = UUID(uuidString: url.lastPathComponent),
              shared.routeID == nil else { NotebookKit.beep(); return true }
        shared.routeID = id
        return true
    }
}

extension View {
    func notebookBoardSheet() -> some View { modifier(BoardPresentation()) }
}

private struct BoardPresentation: ViewModifier {
    @ObservedObject private var links = NotebookBoardLinks.shared
    func body(content: Content) -> some View {
        content.sheet(isPresented: Binding(get: { links.routeID != nil }, set: { if !$0 { links.routeID = nil } })) {
            if let id = links.routeID { NotebookBoardDocument(id: id) }
        }
    }
}

private struct NotebookBoardDocument: View {
    let id: UUID
    @Environment(\.dismiss) private var dismiss
    @State private var session: BoardPaperSession?
    @State private var failed = false
    @State private var saving = false
    @State private var confirmDiscard = false
    @State private var pending: (BoardOperation,[String:Data])?

    var body: some View {
        NavigationStack {
            Group {
                if let session {
                    BoardPaperEditor(session: session)
                        .disabled(saving || pending != nil)
                } else if failed {
                    ContentUnavailableView(String(localized: "Board unavailable", bundle: .module), systemImage: "lock")
                } else { ProgressView() }
            }
            .navigationTitle(String(localized: "Board", bundle: .module))
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(String(localized: "Close", bundle: .module)) {
                        if (session?.changeCount ?? 0) > 0 { confirmDiscard = true }
                        else { dismiss() }
                    }.disabled(saving)
                }
                if let session, session.editable {
                    ToolbarItem(placement: .confirmationAction) {
                        Button(String(localized: "Save", bundle: .module)) {
                            saving = true
                            Task { await save(session) }
                        }.disabled(saving)
                    }
                }
            }
        }
        .interactiveDismissDisabled(session?.editable == true)
        .confirmationDialog(String(localized: "Discard changes?", bundle: .module), isPresented: $confirmDiscard) {
            Button(String(localized: "Discard", bundle: .module), role: .destructive) { dismiss() }
        }
        .alert(String(localized: "Could not save board", bundle: .module), isPresented: Binding(
            get: { failed && session != nil }, set: { failed = $0 }
        )) { Button("OK") { failed = false } }
        .task(id: id) {
            do {
                guard let resolve = NotebookBoardLinks.shared.resolve else { throw BoardFailure.invalidScope }
                let opened = try await resolve(id)
                guard UUID(uuidString: opened.base.id) == id,
                      !opened.editable || NotebookBoardLinks.shared.commit != nil else { throw BoardFailure.invalidScope }
                session = opened
            } catch { failed = true }
        }
        #if os(macOS)
        .frame(minWidth: 600, minHeight: 420)
        #endif
    }

    private func save(_ session: BoardPaperSession) async {
        defer { saving = false }
        do {
            guard let commit = NotebookBoardLinks.shared.commit else { throw BoardFailure.invalidScope }
            if pending == nil {
                let draft = try await session.draft()
                let base = session.base
                let old = Dictionary(uniqueKeysWithValues: base.elements.map { ($0.id,$0) })
                let ids = Set(draft.document.elements.map(\.id))
                let changed = draft.document.elements.filter { old[$0.id] != $0 }
                let removed = base.elements.map(\.id).filter { !ids.contains($0) }
                guard !changed.isEmpty || !removed.isEmpty else { dismiss(); return }
                let operation = BoardOperation(operationID: UUID().uuidString.lowercased(), boardID: base.id,
                                               expectedRevision: base.revision, upsert: changed, remove: removed)
                _ = try base.applying(operation, editableKinds: BoardDocument.portableKinds)
                pending = (operation, draft.assets)
            }
            guard let pending else { return }
            try await commit(session.base, pending.0, pending.1)
            dismiss()
        } catch { failed = true }
    }
}
#endif
