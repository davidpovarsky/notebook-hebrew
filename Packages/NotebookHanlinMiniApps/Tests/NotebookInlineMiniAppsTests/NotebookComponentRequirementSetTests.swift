import Foundation
import XCTest
import HanlinPresentationKit
@testable import NotebookInlineMiniApps

@MainActor
final class NotebookComponentRequirementSetTests: XCTestCase {
    private let keys = ["platforms", "renderTargets", "requiredHostCapabilities",
                        "accessibility.requiredBehaviors"]

    private func originalRequirements() throws -> [String: Any] {
        let requirements = HanlinComponentRequirements(
            platforms: [.iOS, .macOS], renderTargets: [.react, .swiftui],
            width: .containerWidth,
            accessibility: .init(labelSource: .hostProvided,
                                 requiredBehaviors: [.dynamicType, .rightToLeft]),
            requiredHostCapabilities: ["filesystem.read", "network"])
        return try XCTUnwrap(JSONSerialization.jsonObject(
            with: JSONEncoder().encode(requirements)) as? [String: Any])
    }

    private func list(_ requirements: [String: Any], key: String) throws -> [String] {
        if key == "accessibility.requiredBehaviors" {
            let accessibility = try XCTUnwrap(requirements["accessibility"] as? [String: Any])
            return try XCTUnwrap(accessibility["requiredBehaviors"] as? [String])
        }
        return try XCTUnwrap(requirements[key] as? [String])
    }

    private func replacing(_ requirements: [String: Any], key: String,
                           with values: [String]) throws -> [String: Any] {
        var result = requirements
        if key == "accessibility.requiredBehaviors" {
            var accessibility = try XCTUnwrap(result["accessibility"] as? [String: Any])
            accessibility["requiredBehaviors"] = values
            result["accessibility"] = accessibility
        } else {
            result[key] = values
        }
        return result
    }

    private func envelope(_ requirements: [String: Any], state: [String] = ["z", "a", "z"]) -> [String: Any] {
        ["snapshot": [
            "profile": ["catalogs": [["componentDefinitions": [["requirements": requirements]]]]],
            "values": ["ordered": state]
        ]]
    }

    private func compared(_ object: [String: Any]) throws -> Data {
        try JSONSerialization.data(withJSONObject: NotebookInlineMiniApps.normalizedJSON(object),
            options: [.sortedKeys, .withoutEscapingSlashes])
    }

    func testOriginalComponentRequirementSetOrderDoesNotRefuseSupportedFields() throws {
        let original = try originalRequirements()
        let originalBytes = try compared(envelope(original))
        for key in keys {
            let values = try list(original, key: key)
            XCTAssertEqual(values.count, 2, key)
            let reordered = try replacing(original, key: key, with: Array(values.reversed()))
            XCTAssertEqual(try compared(envelope(reordered)), originalBytes, key)
        }
    }

    func testComponentSetComparisonRetainsDuplicatesUnknownArrayOrderAndUTF8() throws {
        let original = try originalRequirements()
        let originalBytes = try compared(envelope(original))
        for key in keys {
            let values = try list(original, key: key)
            let duplicate = try replacing(original, key: key, with: values + [try XCTUnwrap(values.first)])
            XCTAssertNotEqual(try compared(envelope(duplicate)), originalBytes,
                              "Sorting must not discard duplicate input at \(key)")
        }
        XCTAssertNotEqual(try compared(envelope(original, state: ["a", "z", "z"])), originalBytes,
                          "User-state arrays remain ordered")

        var future = original
        future["futureOrderedValues"] = ["z", "a"]
        let futureBytes = try compared(envelope(future))
        future["futureOrderedValues"] = ["a", "z"]
        XCTAssertNotEqual(try compared(envelope(future)), futureBytes,
                          "An unknown requirements array is not a declared Set")

        let nfc = "caf\u{00e9}", nfd = "cafe\u{0301}"
        XCTAssertEqual(nfc, nfd)
        XCTAssertFalse(nfc.utf8.elementsEqual(nfd.utf8))
        let composed = try replacing(original, key: "requiredHostCapabilities", with: [nfc, "network"])
        let decomposed = try replacing(original, key: "requiredHostCapabilities", with: [nfd, "network"])
        XCTAssertNotEqual(try compared(envelope(composed)), try compared(envelope(decomposed)),
                          "Set ordering must not normalize UTF-8 content")
    }
}
