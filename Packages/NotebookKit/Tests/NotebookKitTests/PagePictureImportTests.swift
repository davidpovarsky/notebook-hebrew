#if os(iOS)
import PDFKit
import UIKit
import Synchronization
import XCTest
@testable import NotebookKit

@MainActor
final class PagePictureImportTests: XCTestCase {
    private var library: URL!

    override func setUp() async throws {
        library = TestRun.folder.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
        try TestRun.setLibrary(library.path)
    }

    override func tearDown() async throws {
        await PDFDrawingSession.save(atOrInside: library)
        UserDefaults.standard.removeObject(forKey: "NotebookLibrary")
        try FileManager.default.removeItem(at: library)
    }

    private func drawing(_ name: String, report: @escaping (String, String) -> Void = { _, _ in }) throws -> (PDFView, PDFDrawingSession) {
        let url = library.appendingPathComponent(name)
        let paper = try XCTUnwrap(NotebookPaper.document(.lined, size: PaperSize.a4.size))
        let document = try XCTUnwrap(PDFDocument(data: paper))
        document.insert(try XCTUnwrap(NotebookPaper.page(.blank, size: PaperSize.a4.size)), at: 1)
        try XCTUnwrap(document.dataRepresentation()).write(to: url)
        let view = PDFView(frame: CGRect(x: 0, y: 0, width: 390, height: 740))
        view.displayMode = .singlePage
        view.document = document
        view.layoutIfNeeded()
        let session = PDFDrawingSession(url: url, report: report)
        session.start(in: view)
        return (view, session)
    }

    private func png() throws -> Data {
        let image = UIGraphicsImageRenderer(size: CGSize(width: 24, height: 24)).image { context in
            UIColor.blue.setFill()
            context.fill(CGRect(x: 0, y: 0, width: 24, height: 24))
        }
        return try XCTUnwrap(image.pngData())
    }

    func testTwoPickersAndPageTurnBeforeDelivery() async throws {
        let (a, first) = try drawing("First.pdf")
        let (b, second) = try drawing("Second.pdf")
        defer { first.end(); second.end(); withExtendedLifetime(b) {} }
        let one = UIViewController(), two = UIViewController()
        let picker = PagePicturePicker.shared
        let page = try XCTUnwrap(first.currentPage)
        picker.destinations.setObject(try XCTUnwrap(PagePictureDestination(first)), forKey: one)
        picker.destinations.setObject(try XCTUnwrap(PagePictureDestination(second)), forKey: two)
        let next = try XCTUnwrap(a.document?.page(at: 1))
        a.go(to: next)
        a.layoutIfNeeded()
        XCTAssertTrue(first.currentPage === next)
        let data = try png()
        await picker.place(from: one, count: 1) { _ in .data(data) }
        XCTAssertGreaterThan(first.revision(of: page), first.revision(of: next))
        XCTAssertFalse(second.isTouched)
        XCTAssertTrue(first.undo.canUndo)
        await picker.place(from: two, count: 1) { _ in .data(data) }
        XCTAssertTrue(second.isTouched)
    }

    func testRemovedPageCannotRedirectToItsReplacement() async throws {
        let (view, session) = try drawing("Pages.pdf")
        defer { session.end() }
        let target = try XCTUnwrap(PagePictureDestination(session))
        view.document?.removePage(at: 0)
        let data = try png()
        await target.load(count: 1) { _ in XCTFail("page was removed"); return .data(data) }
        XCTAssertFalse(session.isTouched)
    }

    func testFilesReadOffMainAndPartialAndTotalFailureReportedOnceEach() async throws {
        var errors: [(String, String)] = []
        let (view, session) = try drawing("Errors.pdf") { errors.append(($0, $1)) }
        defer { session.end(); withExtendedLifetime(view) {} }
        let target = try XCTUnwrap(PagePictureDestination(session))
        let good = library.appendingPathComponent("good.png")
        let bad = library.appendingPathComponent("bad.png")
        let missing = library.appendingPathComponent("missing.png")
        try png().write(to: good)
        try Data([0]).write(to: bad)
        let urls = [bad, good, missing]
        let reads = Mutex(0)
        await target.load(count: urls.count, read: { url in
            XCTAssertFalse(Thread.isMainThread)
            reads.withLock { $0 += 1 }
            return try Data(contentsOf: url)
        }) { index in
            XCTAssertEqual(reads.withLock { $0 }, index, "the previous file must already have been read")
            return .file(urls[index])
        }
        XCTAssertEqual(reads.withLock { $0 }, urls.count)
        XCTAssertTrue(session.isTouched)
        XCTAssertEqual(errors.count, 1)
        XCTAssertTrue(errors.first?.1.contains("2") == true)
        await target.load(count: 1) { _ in .file(missing) }
        XCTAssertEqual(errors.count, 2)
        XCTAssertEqual(errors.last?.0, String(localized: "The pictures couldn’t be put on the page.", bundle: .module))
        XCTAssertTrue(errors.last?.1.contains("1") == true)
        await target.load(count: 0) { _ in XCTFail("empty picker"); return nil }
        XCTAssertEqual(errors.count, 2, "cancellation is silent")
    }

    func testDrawingRestartRejectsDelayedPictureFromTheSameSessionAndPage() async throws {
        let (view, session) = try drawing("Restart.pdf") { _, _ in XCTFail("cancelled picker reported an error") }
        defer { session.end() }
        let target = try XCTUnwrap(PagePictureDestination(session))
        let page = try XCTUnwrap(session.currentPage)
        let data = try png()
        var requests = 0
        await target.load(count: 3) { index in
            requests += 1
            if index == 0 {
                session.end()
                session.start(in: view)
                XCTAssertTrue(session.currentPage === page)
            }
            return .data(data)
        }
        XCTAssertEqual(requests, 1)
        XCTAssertFalse(session.isTouched)
        XCTAssertFalse(session.undo.canUndo)
    }

    func testCloseDuringNonemptySelectionStopsConversionAndRemainingRequests() async throws {
        for closeDrawing in [true, false] {
            let (view, session) = try drawing(UUID().uuidString + ".pdf") { _, _ in XCTFail("cancelled picker reported an error") }
            defer { session.end() }
            let target = try XCTUnwrap(PagePictureDestination(session))
            let data = try png()
            let file = library.appendingPathComponent("unused.png")
            var requested: [Int] = []
            await target.load(count: 4, read: { _ in
                XCTFail("converted a file after closing")
                return data
            }) { index in
                requested.append(index)
                if index == 0 { return .data(data) }
                if closeDrawing { session.end() } else { view.document = nil }
                return .file(file)
            }
            XCTAssertEqual(requested, [0, 1])
            XCTAssertFalse(session.isTouched)
        }
    }
}
#endif
