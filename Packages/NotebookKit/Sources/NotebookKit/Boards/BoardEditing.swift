#if ITORAH_BOARD
import ImageIO
import Observation
import PaperKit
import SwiftUI
import UniformTypeIdentifiers
import iTorahBoardApple
import iTorahBoardKit

/// A board open for working on. What is drawn is saved by itself a moment later, as drawings in notes are.
@MainActor
@Observable
final class BoardEditing: Identifiable {
    let picture: URL
    private(set) var session: BoardPaperSession?
    /// The board couldn't be opened.
    private(set) var isUnavailable = false
    /// Why the last save didn't work, until one does.
    private(set) var saveFailure: String?
    /// The board has nothing on it.
    private(set) var isEmpty = true

    @ObservationIgnored private var merge: BoardMerge?
    /// Every picture that was on the board since it was opened, for Undo to bring one back.
    @ObservationIgnored private var assets: [String: Data] = [:]
    /// The session's count of changes at the last save.
    @ObservationIgnored private var savedChanges = 0
    @ObservationIgnored private var saving: Task<Bool, Never>?
    @ObservationIgnored private var autosave: Task<Void, Never>?

    init(picture: URL) {
        self.picture = picture
    }

    var hasUnsavedChanges: Bool { session.map { $0.changeCount != savedChanges } ?? false }

    /// Whether something is still to be written, or being written.
    var needsSaving: Bool { hasUnsavedChanges || saving != nil }

    /// Nothing more is saved: what wasn't is given up.
    func close() { autosave?.cancel() }

    func open() async {
        guard session == nil, !isUnavailable else { return }
        let picture = picture
        do {
            let archive = try await Task.detached(priority: .userInitiated) { try BoardStore.read(picture) }.value
            let opened = try BoardPaperSession(document: archive.board, editable: true, assets: archive.assets)
            merge = BoardMerge(last: archive.board)
            assets = archive.assets
            isEmpty = archive.board.elements.isEmpty
            session = opened
        } catch {
            isUnavailable = true
        }
    }

    /// Something was drawn, moved or taken back: saved once nothing more comes for a moment.
    func changed() {
        autosave?.cancel()
        autosave = Task { [weak self] in
            try? await Task.sleep(for: .seconds(1))
            guard !Task.isCancelled else { return }
            _ = await self?.save()
        }
    }

    /// Writes what changed, after a save under way. False when it couldn't be written, or when it changed again before
    /// it was: that change comes with a save of its own.
    func save() async -> Bool {
        while let saving { _ = await saving.value }
        guard hasUnsavedChanges else { return true }
        let task = Task { [self] in
            defer { saving = nil }
            return await write()
        }
        saving = task
        return await task.value
    }

    private func write() async -> Bool {
        guard let session, let merge else { return false }
        let changes = session.changeCount
        let picture = picture
        do {
            let draft = try await session.draft()
            assets.merge(draft.assets) { current, _ in current }
            let known = assets
            let written = try await Task.detached(priority: .userInitiated) {
                try BoardStore.write(draft.document, assets: known, merge: merge, to: picture)
            }.value
            self.merge = written.merge
            assets.merge(written.archive.assets) { current, _ in current }
            isEmpty = written.archive.board.elements.isEmpty
            savedChanges = changes
            saveFailure = nil
            // With something from another device on it, the picture is made from the file.
            let markup = written.archive.board.elements == draft.document.elements ? session.markup
                : try BoardPaperSession(document: written.archive.board, editable: false, assets: assets).markup
            if let page = await Self.page(markup) {
                try await Task.detached(priority: .userInitiated) { try BoardStore.write(page, to: picture) }.value
            }
            return true
        } catch BoardPaperSession.Failure.changedDuringExport {
            return false
        } catch BoardFailure.tooLarge {
            saveFailure = String(localized: "There is too much on this board. Delete something, or go on in a new board.", bundle: .module)
        } catch is BoardFailure {
            saveFailure = String(localized: "Something on this board can’t be saved.", bundle: .module)
        } catch is BoardPaperSession.Failure {
            saveFailure = String(localized: "Something on this board can’t be saved.", bundle: .module)
        } catch {
            saveFailure = error.localizedDescription
        }
        return false
    }

    /// The board as other apps show it: on white, in light mode, two pixels for every point.
    static func page(_ markup: PaperMarkup) async -> Data? {
        let pixels = CGSize(width: BoardStore.size.width * DrawingFile.pictureScale, height: BoardStore.size.height * DrawingFile.pictureScale)
        guard let context = CGContext(data: nil, width: Int(pixels.width), height: Int(pixels.height), bitsPerComponent: 8, bytesPerRow: 0,
                                      space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
        context.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
        context.fill(CGRect(origin: .zero, size: pixels))
        context.interpolationQuality = .high
        // Measured from the top left.
        context.translateBy(x: 0, y: pixels.height)
        context.scaleBy(x: 1, y: -1)
        await markup.draw(in: context, frame: CGRect(origin: .zero, size: pixels),
                          options: RenderingOptions(darkUserInterfaceStyle: false, layoutRightToLeft: false))
        guard let image = context.makeImage() else { return nil }
        let data = NSMutableData()
        guard let destination = CGImageDestinationCreateWithData(data, UTType.png.identifier as CFString, 1, nil) else { return nil }
        let dpi = 72 * DrawingFile.pictureScale
        CGImageDestinationAddImage(destination, image, [kCGImagePropertyDPIWidth: dpi, kCGImagePropertyDPIHeight: dpi] as CFDictionary)
        return CGImageDestinationFinalize(destination) ? data as Data : nil
    }
}
#endif
