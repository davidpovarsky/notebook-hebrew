import Foundation
import XCTest
@testable import NotebookKit

@MainActor
final class HistoryProtectionTests: XCTestCase {
    private func folder() throws -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
        addTeardownBlock { try FileManager.default.removeItem(at: url) }
        return url
    }

    func testNotesNamedLikeVersionsKeepTheirOwnHistory() async throws {
        let local = try folder()
        let history = NoteHistory(local: local, cloud: .none, iCloudDrive: local.path)
        let now = Date()
        let version = NoteHistory.name(for: now, device: "Mac")
        for age in [400, 1] {
            let note = NoteHistory.name(for: now - Double(age) * 86400, device: "Mac")
            let directory = local.appendingPathComponent("Notes/" + note)
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
            try Data([1]).write(to: directory.appendingPathComponent(version))
        }

        history.tidyUp(defaults: TestRun.settings(), device: "Mac", now: now)
        await history.written()
        let older = NoteHistory.name(for: now - 400 * 86400, device: "Mac")
        XCTAssertEqual(try Data(contentsOf: local.appendingPathComponent("Notes/" + older + "/" + version)), Data([1]))
    }
}
