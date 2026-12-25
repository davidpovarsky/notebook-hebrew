import SwiftUI
#if os(iOS)
import UIKit
#endif
#if ITORAH_BOARD
import Combine
import iTorahBoardApple

/// The board open over the main window, if one is.
@MainActor
@Observable
final class NotebookBoards {
    static let shared = NotebookBoards()
    /// Whether this build has the board editor.
    static let isAvailable = true

    typealias Insertion = (location: Int, inserted: String, replaced: String)

    private(set) var board: BoardEditing?
    @ObservationIgnored private weak var editor: EditorController?
    /// The text put in for a new board: one left empty goes again, as a drawing does.
    @ObservationIgnored private var insertion: Insertion?

    func open(_ picture: URL, in editor: EditorController, insertion: Insertion? = nil) {
        guard board == nil else { return beep() }
        self.editor = editor
        self.insertion = insertion
        board = BoardEditing(picture: picture)
    }

    /// The board is done with, saved or not: the note shows it as its file is now.
    func close() {
        guard let closing = board else { return }
        closing.close()
        board = nil
        if let insertion, closing.isEmpty {
            editor?.removePicture(closing.picture, insertion: insertion, actionName: String(localized: "Delete Board", bundle: .module))
        } else {
            ImageStore.shared.forget([closing.picture.path])
            editor?.refreshLinks(changed: [closing.picture.path])
        }
        insertion = nil
        editor = nil
    }

    /// Saves the open board as the app goes to the background.
    func save() {
        guard let board, board.needsSaving else { return }
        #if os(iOS)
        let task = UIApplication.shared.beginBackgroundTask(withName: "Saving a board")
        #endif
        Task {
            _ = await board.save()
            #if os(iOS)
            UIApplication.shared.endBackgroundTask(task)
            #endif
        }
    }

    /// Whether quitting has to wait for the open board.
    var needsSaving: Bool { board?.needsSaving ?? false }

    /// Once the open board is written, or can't be.
    func saved() async {
        _ = await board?.save()
    }
}
#else
/// This build has no board editor: boards show as the pictures they are.
@MainActor
final class NotebookBoards {
    static let shared = NotebookBoards()
    static let isAvailable = false
    let needsSaving = false
    func saved() async {}
}
#endif

extension EditorController {
    /// Whether boards can be put in the note and opened: in the main window, which shows them.
    var hasBoards: Bool { NotebookBoards.isAvailable && delegate?.editorShowsBoards(self) == true }

    /// Puts a new board in the note, on a line of its own where you are, as a drawing goes in, and opens it.
    func insertBoard() {
        #if ITORAH_BOARD
        guard hasBoards, !isReadOnly, !isLoading, !isWaitingForText, isInWindow, assetsFolder != nil else { return beep() }
        #if os(iOS)
        // Its files go into `.assets`, which a note opened from another app needs its folder for.
        guard mayStoreAssets(orRetry: { [weak self] in self?.insertBoard() }) else { return }
        #endif
        if isDrawing { endDrawing() }
        closeSuggestions()
        guard let picture = newPictureURL(named: { note, date in String(localized: "\(note) board \(date)", bundle: .module) }),
              (try? BoardStore.create(picture)) != nil else { return beep() }
        let place = insertionPlace
        let insertion = insertPicture(picture, alt: String(localized: "Board", bundle: .module), at: place.character, writing: place.writing,
                                      actionName: String(localized: "Insert Board", bundle: .module))
        NotebookBoards.shared.open(picture, in: self, insertion: insertion)
        #endif
    }

    /// Whether a picture is a board that opens to work on here.
    func opensBoard(_ picture: URL) -> Bool { hasBoards && !isReadOnly && BoardFile.isBoard(picture) }

    /// Opens a picture tapped or double-clicked in the note: a board to work on, any other in Quick Look.
    func openPicture(_ url: URL) {
        #if ITORAH_BOARD
        if opensBoard(url) { return NotebookBoards.shared.open(url, in: self) }
        #endif
        delegate?.editor(self, quickLook: url)
    }
}

extension View {
    /// Shows the open board over the window.
    func notebookBoards() -> some View {
        #if ITORAH_BOARD
        modifier(BoardPresentation())
        #else
        self
        #endif
    }
}

#if ITORAH_BOARD
private struct BoardPresentation: ViewModifier {
    func body(content: Content) -> some View {
        // Closed only by the board's own Done, once it is saved.
        let board = Binding<BoardEditing?>(get: { NotebookBoards.shared.board }, set: { if $0 == nil { NotebookBoards.shared.close() } })
        #if os(macOS)
        content.sheet(item: board) { BoardScreen(board: $0) }
        #else
        // The whole screen, as a sheet would go down with a stroke drawn from its top.
        content.fullScreenCover(item: board) { BoardScreen(board: $0) }
        #endif
    }
}

/// A board and Done. Fork-only: the original has no board. `NotebookBoardLinks`' sheet was considered, but it saves only
/// when asked and to an account; this one saves by itself, as the original's drawings do. The tools are PaperKit's own: the system's tool picker on iPhone and iPad, its toolbar on the Mac.
private struct BoardScreen: View {
    let board: BoardEditing
    @Environment(\.scenePhase) private var scenePhase
    @State private var isClosing = false
    @State private var showsFailure = false

    var body: some View {
        NavigationStack {
            Group {
                if let session = board.session {
                    BoardPaperEditor(session: session)
                        .disabled(isClosing)
                        .ignoresSafeArea(.container, edges: .bottom)
                        .onReceive(session.$changeCount.dropFirst()) { _ in board.changed() }
                } else if board.isUnavailable {
                    ContentUnavailableView(String(localized: "This board can’t be opened", bundle: .module), systemImage: "rectangle.on.rectangle.slash",
                                           description: Text(String(localized: "Its file may still be in iCloud, or a newer version of Notebook made it.", bundle: .module)))
                } else {
                    ProgressView()
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .navigationTitle(String(localized: "Board", bundle: .module))
            #if os(iOS)
            .navigationBarTitleDisplayMode(.inline)
            #endif
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button(String(localized: "Done", bundle: .module)) { close() }
                        .disabled(isClosing)
                }
            }
        }
        #if os(macOS)
        .frame(minWidth: 760, idealWidth: 1040, minHeight: 560, idealHeight: 760)
        #endif
        .interactiveDismissDisabled()
        .task { await board.open() }
        .onChange(of: scenePhase) { _, phase in
            if phase != .active { NotebookBoards.shared.save() }
        }
        .alert(String(localized: "The board couldn’t be saved", bundle: .module), isPresented: $showsFailure) {
            Button(String(localized: "Keep Editing", bundle: .module), role: .cancel) {}
            Button(String(localized: "Discard Changes", bundle: .module), role: .destructive) { NotebookBoards.shared.close() }
        } message: {
            Text(board.saveFailure ?? "")
        }
    }

    private func close() {
        isClosing = true
        Task {
            // Drawn on while it was being saved: once more, with that.
            var isSaved = await board.save()
            for _ in 0..<5 where !isSaved && board.saveFailure == nil { isSaved = await board.save() }
            isClosing = false
            if isSaved { NotebookBoards.shared.close() } else { showsFailure = true }
        }
    }
}
#endif
