import Foundation
#if os(macOS)
import AppKit
#else
import UIKit
#endif

public enum NotebookWorkspaceEditError: Error, Equatable {
    case noActiveNote
    case unavailableWindow
    case accessDenied
    case conflict
    case staleSelection
    case selectionTooLarge
}

/// The original local file and selection. A local file URL is not a Unified
/// Documents logical ID. Only that SDK's real mapping owner may supply one.
public struct NotebookWorkspaceSelection: Sendable {
    public let id: UUID
    public let fileURL: URL
    public let lastSavedModification: Date?
    public let selectedRange: NSRange
    public let selectedText: String
}

/// A one-use capability to the ORIGINAL Workspace controller and NoteDocument.
/// The snapshot is not an execution token; every access checks the native owner,
/// original editor epoch, foreground window, file access and exact current text.
@MainActor
public final class NotebookWorkspaceEditBinding {
    public let selection: NotebookWorkspaceSelection
    private weak var workspace: Workspace?
    private weak var note: NoteDocument?
    private let load: Int
    private let generation: UInt64
    private let source: String
    private let savedSource: String
    private var isRetired = false
    #if os(macOS)
    private weak var window: NSWindow?
    #else
    private weak var window: UIWindow?
    private weak var scene: UIWindowScene?
    #endif

    fileprivate init(workspace: Workspace) throws {
        guard let note = workspace.note, note.isLoaded, !note.isClosed,
              !workspace.showsTodos, !workspace.showsFavorites,
              workspace.editor.delegate === workspace,
              !workspace.editor.isWaitingForText else { throw NotebookWorkspaceEditError.noActiveNote }
        guard note.conflict == nil else { throw NotebookWorkspaceEditError.conflict }
        guard let window = workspace.editor.textView.window else {
            throw NotebookWorkspaceEditError.unavailableWindow
        }
        let source = workspace.editor.text
        let range = workspace.editor.sourceSelection
        let text = source as NSString
        guard range.location != NSNotFound, range.location >= 0, range.length >= 0,
              range.location <= text.length, range.length <= text.length - range.location,
              Range(range, in: source) != nil else { throw NotebookWorkspaceEditError.staleSelection }
        let selected = text.substring(with: range)
        guard selected.utf8.count <= 32_768 else { throw NotebookWorkspaceEditError.selectionTooLarge }
        selection = .init(id: UUID(), fileURL: note.url, lastSavedModification: note.modified,
                          selectedRange: range, selectedText: selected)
        self.workspace = workspace
        self.note = note
        self.window = window
        #if os(iOS)
        scene = window.windowScene
        #endif
        load = workspace.editor.loadCount
        generation = workspace.editor.inspectionGeneration
        self.source = source
        savedSource = note.savedText
        try validate()
    }

    /// No text leaves this boundary merely because the extension is installed.
    public func validate() throws {
        try Task.checkCancellation()
        guard !isRetired, let workspace, let note, workspace.note === note,
              workspace.editor.delegate === workspace, note.isLoaded, !note.isClosed,
              !workspace.showsTodos, !workspace.showsFavorites,
              !workspace.editor.isWaitingForText,
              workspace.editor.loadCount == load,
              workspace.editor.inspectionGeneration == generation,
              note.modified == selection.lastSavedModification,
              Self.exact(note.url.absoluteString, selection.fileURL.absoluteString),
              workspace.currentURL.map({ Self.exact($0.absoluteString, selection.fileURL.absoluteString) }) == true,
              Self.exact(workspace.editor.text, source), Self.exact(note.savedText, savedSource),
              workspace.editor.sourceSelection == selection.selectedRange else {
            throw NotebookWorkspaceEditError.staleSelection
        }
        guard note.conflict == nil else { throw NotebookWorkspaceEditError.conflict }
        guard let window, workspace.editor.textView.window === window else {
            throw NotebookWorkspaceEditError.unavailableWindow
        }
        #if os(macOS)
        guard NSApplication.shared.isActive, window.isVisible, !window.isMiniaturized else {
            throw NotebookWorkspaceEditError.unavailableWindow
        }
        #else
        guard let scene, window.windowScene === scene, scene.activationState == .foregroundActive,
              !window.isHidden else { throw NotebookWorkspaceEditError.unavailableWindow }
        #endif
        guard FileManager.default.isReadableFile(atPath: note.url.path) else {
            throw NotebookWorkspaceEditError.accessDenied
        }
    }

    /// This is a native DRAFT mutation. Workspace's original delegate schedules
    /// NoteDocument saving and its original coordination/conflict/recovery flow.
    /// There is no asynchronous gap between the checks and TextKit replacement.
    @discardableResult
    public func replaceSelection(with text: String) throws -> NSRange {
        try validate()
        guard let workspace, let note, !workspace.editor.isReadOnly,
              FileManager.default.isWritableFile(atPath: note.url.path) else {
            throw NotebookWorkspaceEditError.accessDenied
        }
        guard text.utf8.count <= 524_288 else { throw NotebookWorkspaceEditError.selectionTooLarge }
        guard workspace.editor.replace(selection.selectedRange, with: text) else {
            throw NotebookWorkspaceEditError.staleSelection
        }
        isRetired = true
        return NSRange(location: selection.selectedRange.location, length: (text as NSString).length)
    }

    public func invalidate() { isRetired = true }

    private static func exact(_ lhs: String, _ rhs: String) -> Bool {
        lhs.utf8.elementsEqual(rhs.utf8)
    }
}

@MainActor
public extension Workspace {
    /// Captured only after the user invokes an installed editor extension.
    func captureNativeSelection() throws -> NotebookWorkspaceEditBinding {
        try NotebookWorkspaceEditBinding(workspace: self)
    }
}
