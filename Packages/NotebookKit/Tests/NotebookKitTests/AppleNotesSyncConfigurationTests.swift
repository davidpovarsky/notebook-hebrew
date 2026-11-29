import XCTest
import Foundation
@testable import NotebookKit

@MainActor
final class AppleNotesSyncConfigurationTests: XCTestCase {
    func testSettingDefaultBatchSizeDoesNotReenterObservableSetter() throws {
        let suite = "notes-sync-configuration-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite) }
        let service = AppleNotesSyncService(defaults: defaults)
        // The iPad fixture and production Stepper both exercise this public setter.
        service.batchSize = 100
        service.batchSize = 100
        XCTAssertEqual(service.batchSize, 100)
        XCTAssertEqual(defaults.integer(forKey: "AppleNotesSync.batchSize.v2"), 100)
        XCTAssertEqual(AppleNotesSyncService(defaults: defaults).batchSize, 100)
    }

    func testBatchSizeClampsOnceAndPersistsNormalizedValue() throws {
        let suite = "notes-sync-configuration-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite) }
        let service = AppleNotesSyncService(defaults: defaults)
        for (input, expected) in [(Int.min, 1), (0, 1), (1, 1), (42, 42), (100, 100), (101, 100), (Int.max, 100)] {
            service.batchSize = input
            XCTAssertEqual(service.batchSize, expected)
            XCTAssertEqual(defaults.integer(forKey: "AppleNotesSync.batchSize.v2"), expected)
            XCTAssertEqual(AppleNotesSyncService(defaults: defaults).batchSize, expected)
        }
    }

    func testDirectionKeepsSupportedValuesAndNormalizesInvalidInput() throws {
        let suite = "notes-sync-configuration-" + UUID().uuidString
        let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
        defer { defaults.removePersistentDomain(forName: suite) }
        let service = AppleNotesSyncService(defaults: defaults)
        for (input, expected) in [("importOnly", "importOnly"), ("both", "both"), ("invalid", "both"), ("", "both")] {
            service.syncDirection = input
            XCTAssertEqual(service.syncDirection, expected)
            XCTAssertEqual(defaults.string(forKey: "AppleNotesSync.direction.v2"), expected)
            XCTAssertEqual(AppleNotesSyncService(defaults: defaults).syncDirection, expected)
        }
    }
}
