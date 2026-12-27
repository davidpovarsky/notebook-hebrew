#if os(iOS)
import PDFKit
import UIKit
// VisionKit supplies a read-only scan. Only one page request runs at a time.
@preconcurrency import VisionKit

enum PagePictureInput: Sendable {
    case file(URL)
    case data(Data)
    case image(UIImage)
    case scan(VNDocumentCameraScan, Int)

    func convert(read: @Sendable (URL) throws -> Data) -> PictureImage? {
        switch self {
        case .file(let url): (try? read(url)).flatMap(PictureImage.make(from:))
        case .data(let data): PictureImage.make(from: data)
        case .image(let image): image.upright.cgImage.flatMap(PictureImage.make(from:))
        case .scan(let scan, let index): scan.imageOfPage(at: index).upright.cgImage.flatMap(PictureImage.make(from:))
        }
    }
}

/// A picker belongs to one page and one period of drawing, even if a pending save keeps the session alive.
@MainActor
final class PagePictureDestination {
    private weak var session: PDFDrawingSession?
    private weak var document: PDFDocument?
    private weak var page: PDFPage?
    private let generation: UUID

    init?(_ session: PDFDrawingSession) {
        guard session.isActive, let page = session.currentPage, let document = page.document else { return nil }
        self.session = session
        self.document = document
        self.page = page
        generation = session.pictureGeneration
    }

    private var current: Bool {
        guard !Task.isCancelled, let session, let page, let document else { return false }
        return session.isActive && session.pictureGeneration == generation && session.pictureDocument === document
            && page.document === document && document.index(for: page) != NSNotFound
    }

    func load(count: Int, read: @escaping @Sendable (URL) throws -> Data = { try Data(contentsOf: $0) },
              input: (Int) async -> PagePictureInput?) async {
        // Keep only the reduced PDF images for a single insertion and Undo.
        var pictures: [PictureImage] = []
        for index in 0..<count {
            guard current else { return }
            let item = await input(index)
            guard current else { return }
            let picture = await Task.detached(priority: .userInitiated) { () -> PictureImage? in
                autoreleasepool {
                    guard let picture = item?.convert(read: read), picture.cgImage != nil else { return nil }
                    return picture
                }
            }.value
            if let picture { pictures.append(picture) }
        }
        guard current, let session, let page else { return }
        if !pictures.isEmpty { session.insert(pictures, on: page) }
        let unreadable = count - pictures.count
        if unreadable > 0 {
            let title = pictures.isEmpty
                ? String(localized: "The pictures couldn’t be put on the page.", bundle: .module)
                : String(localized: "Some pictures couldn’t be added.", bundle: .module)
            session.pictureReport(title, String(localized: "Pictures that couldn’t be read: \(unreadable)", bundle: .module))
        }
    }
}

extension PagePicturePicker {
    func place(from picker: UIViewController, count: Int, input: (Int) async -> PagePictureInput?) async {
        guard let destination = destinations.object(forKey: picker) else { return }
        destinations.removeObject(forKey: picker)
        await destination.load(count: count, input: input)
    }
}
#endif
