import AppKit
import CoreGraphics
import CryptoKit
import Darwin
import XCTest

// A finite input adapter for the original observer. It never launches, activates,
// terminates or edits Notebook. The observer owns body/movement/return assertions.
@MainActor
final class SidebarCoordinateDriverTests: XCTestCase {
    private let originalSource = "f0b1de974750e5430bdfc747a3568e60aaba4f57"
    private let originalApp = "/Users/m1/builds/notebook-sync-quality-d2f85ca0/mac-qa-artifact-from-mac2-01/verified/Notebook.app"
    private let originalBinarySHA = "9c784ffe3b37a40683cd7f5fd0a231e456d5f0a372cbc6bac6cd85c0b4fc1566"
    private let ownedRoot = "/Users/m1/builds/notebook-sidebar-observer-5d1c1ec6"
    private let originalBundle = "com.davidpovarsky.NotebookHebrew.QA.d2f85ca0"

    struct Birth: Codable, Equatable {
        let seconds: UInt64
        let microseconds: UInt64
    }
    struct Rect: Codable {
        let x: Double, y: Double, width: Double, height: Double
        var value: CGRect { CGRect(x: x, y: y, width: width, height: height) }
    }
    struct Point: Codable {
        let x: Double, y: Double
        var value: CGPoint { CGPoint(x: x, y: y) }
    }
    struct Window: Codable {
        let id: UInt32
        let title: String
        let bounds: Rect
    }
    struct Configuration: Codable {
        let schema: String
        let nonce: String
        let sourceSHA: String
        let appPath: String
        let appBinarySHA256: String
        let bundleIdentifier: String
        let appPID: Int32
        let appBirth: Birth
        let controllerPID: Int32
        let controllerBirth: Birth
        let windowID: UInt32
        let directory: String
        let startedAtEpoch: Double
        let workDeadlineEpoch: Double
        let hardDeadlineEpoch: Double
    }
    struct Request: Codable {
        let schema: String
        let nonce: String
        let sequence: Int
        let action: String
        let appPID: Int32
        let appBirth: Birth
        let window: Window
        let point: Point
        let lineAmount: Int
        let pixelsPerLine: Int
        let issuedAtEpoch: Double
        let expiresAtEpoch: Double
    }
    enum Refusal: Error {
        case invalid(String)
    }

    private func require(_ condition: @autoclosure () throws -> Bool, _ reason: String) throws {
        guard try condition() else { throw Refusal.invalid(reason) }
    }

    private func processBirth(_ pid: Int32) throws -> Birth {
        var info = proc_bsdinfo()
        let size = Int32(MemoryLayout<proc_bsdinfo>.size)
        let count = proc_pidinfo(pid, PROC_PIDTBSDINFO, 0, &info, size)
        try require(count == size && info.pbi_pid == UInt32(pid), "exact public PID metadata unavailable")
        return Birth(seconds: info.pbi_start_tvsec, microseconds: info.pbi_start_tvusec)
    }

    private func read(_ path: URL) throws -> Data {
        try require(path.standardizedFileURL == path.resolvingSymlinksInPath(), "symlinked control input")
        let attributes = try FileManager.default.attributesOfItem(atPath: path.path)
        try require(attributes[.type] as? FileAttributeType == .typeRegular, "control input is not a file")
        try require(((attributes[.size] as? NSNumber)?.intValue ?? Int.max) <= 16384, "oversized control input")
        return try Data(contentsOf: path)
    }

    private func sha(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    private func writeOnce(_ value: [String: Any], at path: URL) throws {
        let data = try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys])
        let temporary = path.deletingLastPathComponent().appendingPathComponent(".driver-" + UUID().uuidString)
        try data.write(to: temporary, options: .withoutOverwriting)
        defer { try? FileManager.default.removeItem(at: temporary) }
        // link creates the final name atomically and refuses an existing receipt.
        try require(link(temporary.path, path.path) == 0, "receipt already exists or cannot be sealed")
    }

    private func cursor() -> [String: Double]? {
        guard let point = CGEvent(source: nil)?.location else { return nil }
        return ["x": point.x, "y": point.y]
    }

    private func checkOwner(_ config: Configuration) throws {
        try require(try processBirth(config.controllerPID) == config.controllerBirth, "controller incarnation retired")
        try require(try processBirth(config.appPID) == config.appBirth, "app incarnation retired")
        let exact = NSRunningApplication.runningApplications(withBundleIdentifier: config.bundleIdentifier).filter {
            $0.bundleURL?.standardizedFileURL.resolvingSymlinksInPath().path == config.appPath
        }
        try require(exact.count == 1 && exact[0].processIdentifier == config.appPID,
                    "same-URL application binding is ambiguous")
        try require(exact[0].executableURL?.standardizedFileURL.resolvingSymlinksInPath().path == config.appPath + "/Contents/MacOS/Notebook",
                    "owned executable URL differs")
        try require(NSWorkspace.shared.frontmostApplication?.processIdentifier == config.appPID,
                    "owned application is not frontmost")
        try require(!exact[0].isHidden && !exact[0].isTerminated, "owned application is hidden or retired")
    }

    private func checkWindow(_ request: Request, config: Configuration) throws {
        try checkOwner(config)
        let rows = try XCTUnwrap(CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements],
                                                          kCGNullWindowID) as? [[String: Any]])
        let windows = rows.filter {
            ($0[kCGWindowOwnerPID as String] as? NSNumber)?.int32Value == config.appPID &&
            ($0[kCGWindowLayer as String] as? NSNumber)?.intValue == 0 &&
            ($0[kCGWindowIsOnscreen as String] as? Bool) == true
        }
        let main = windows.filter {
            guard let value = $0[kCGWindowBounds as String] as? [String: Any],
                  let rect = CGRect(dictionaryRepresentation: value as CFDictionary) else { return false }
            return rect.width > 500 && rect.height > 200
        }
        try require(main.count == 1, "unambiguous owned CG main window required")
        let row = main[0]
        try require((row[kCGWindowNumber as String] as? NSNumber)?.uint32Value == request.window.id &&
                    request.window.id == config.windowID, "owned CG window changed")
        try require(row[kCGWindowName as String] as? String == request.window.title, "owned CG title changed")
        let bounds = try XCTUnwrap(row[kCGWindowBounds as String] as? [String: Any])
        let rect = try XCTUnwrap(CGRect(dictionaryRepresentation: bounds as CFDictionary))
        try require(rect == request.window.bounds.value, "owned CG bounds changed")
    }

    private func checkRequest(_ request: Request, sequence: Int, config: Configuration) throws {
        let now = Date().timeIntervalSince1970
        try require(request.schema == "NotebookSidebarXCTestRequest.v1" &&
                    request.nonce == config.nonce && request.sequence == sequence, "request identity differs")
        try require(request.appPID == config.appPID && request.appBirth == config.appBirth, "request app differs")
        try require(request.action == (sequence == 1 ? "native-wheel-away" : "native-wheel-return"),
                    "unexpected original action")
        try require(request.lineAmount == (sequence == 1 ? 8 : -8) && request.pixelsPerLine == 32,
                    "only the two original eight-row gestures are admitted")
        try require(request.window.title == "LOCAL-000990", "target title differs")
        try require(request.issuedAtEpoch.isFinite && request.expiresAtEpoch.isFinite &&
                    request.issuedAtEpoch <= now && now < request.expiresAtEpoch &&
                    request.expiresAtEpoch - request.issuedAtEpoch > 0 &&
                    request.expiresAtEpoch - request.issuedAtEpoch <= 5.5 &&
                    request.expiresAtEpoch <= config.workDeadlineEpoch, "input budget expired or invalid")
        try require(request.point.x.isFinite && request.point.y.isFinite &&
                    request.window.bounds.value.contains(request.point.value), "point is outside owned window")
        try checkWindow(request, config: config)
    }

    func testOriginalOwnedSidebarCoordinateScroll() throws {
        continueAfterFailure = false
        let environment = ProcessInfo.processInfo.environment
        let configPath = try XCTUnwrap(environment["NOTEBOOK_SIDEBAR_XCTEST_CONFIG"])
        let configURL = URL(fileURLWithPath: configPath).standardizedFileURL
        let config = try JSONDecoder().decode(Configuration.self, from: read(configURL))
        try require(getuid() == 501, "original Aqua test user required")
        try require(config.schema == "NotebookSidebarXCTestConfiguration.v1" &&
                    UUID(uuidString: config.nonce) != nil, "invalid driver identity")
        try require(config.sourceSHA == originalSource && config.appPath == originalApp &&
                    config.bundleIdentifier == originalBundle && config.appBinarySHA256 == originalBinarySHA,
                    "frozen app binding differs")
        let directory = URL(fileURLWithPath: config.directory).standardizedFileURL
        try require(directory.deletingLastPathComponent().path == ownedRoot &&
                    directory.lastPathComponent.hasPrefix("xcui-") &&
                    directory == configURL.deletingLastPathComponent() &&
                    configURL.lastPathComponent == "CONFIG.json", "control directory is outside owned scope")
        let now = Date().timeIntervalSince1970
        try require(config.startedAtEpoch.isFinite && config.startedAtEpoch <= now &&
                    config.workDeadlineEpoch == config.startedAtEpoch + 300 &&
                    config.hardDeadlineEpoch == config.startedAtEpoch + 330 &&
                    now < config.workDeadlineEpoch, "original finite controller budget required")
        let stop = ProcessInfo.processInfo.systemUptime + (config.workDeadlineEpoch - now)
        let binary = URL(fileURLWithPath: originalApp + "/Contents/MacOS/Notebook")
        try require(sha(try Data(contentsOf: binary)) == config.appBinarySHA256, "frozen binary hash differs")
        try checkOwner(config)
        // Public macOS URL binding, never bundle-only launch/activate/openURL.
        let app = XCUIApplication(url: URL(fileURLWithPath: originalApp))
        let driverBirth = try processBirth(getpid())
        try writeOnce([
            "schema": "NotebookSidebarXCTestReady.v1", "nonce": config.nonce,
            "driverPID": getpid(), "driverPGID": getpgrp(),
            "driverBirth": ["seconds": driverBirth.seconds, "microseconds": driverBirth.microseconds],
            "sourceSHA": originalSource, "appPID": config.appPID,
            "configurationSHA256": sha(try read(configURL)), "nativeInputs": 0
        ], at: directory.appendingPathComponent("READY.json"))

        for sequence in 1...2 {
            let requestURL = directory.appendingPathComponent(String(format: "%02d.request.json", sequence))
            let responseURL = directory.appendingPathComponent(String(format: "%02d.response.json", sequence))
            while !FileManager.default.fileExists(atPath: requestURL.path) {
                try require(ProcessInfo.processInfo.systemUptime < stop, "original work deadline reached")
                try require(!FileManager.default.fileExists(atPath: directory.appendingPathComponent("STOP.json").path),
                            "original observer stopped before both gestures")
                try checkOwner(config)
                RunLoop.current.run(until: Date().addingTimeInterval(0.05))
            }
            let wire = try read(requestURL)
            let request = try JSONDecoder().decode(Request.self, from: wire)
            var receipt: [String: Any] = [
                "schema": "NotebookSidebarXCTestResponse.v1", "nonce": config.nonce,
                "sequence": sequence, "requestSHA256": sha(wire),
                "status": "REFUSED_BEFORE_INPUT", "scrollCalled": false,
                "nativeAcceptanceClaim": false
            ]
            do {
                try checkRequest(request, sequence: sequence, config: config)
                try require(app.state == .runningForeground, "URL-bound XCTest app is not foreground")
                try require(app.windows.count == 1, "XCTest main window is ambiguous")
                let window = app.windows.element(boundBy: 0)
                try require(window.title == request.window.title && window.frame == request.window.bounds.value,
                            "XCTest window does not match exact owned CG window")
                try require(window.outlines.count == 1, "one original native outline required")
                let outline = window.outlines.element(boundBy: 0)
                let frame = outline.frame
                try require(frame.contains(request.point.value), "requested Sidebar point misses native outline")
                let coordinate = outline.coordinate(withNormalizedOffset: .zero).withOffset(
                    CGVector(dx: request.point.x - frame.minX, dy: request.point.y - frame.minY))
                let resolved = coordinate.screenPoint
                try require(abs(resolved.x - request.point.x) <= 0.5 &&
                            abs(resolved.y - request.point.y) <= 0.5, "XCTest coordinate drifted")
                // Recheck identity, frontmost, window and the unrenewed request
                // deadline after all XCTest queries, immediately before input.
                try checkRequest(request, sequence: sequence, config: config)
                receipt["cursorBefore"] = cursor() ?? [:]
                receipt["scrollCalled"] = true
                receipt["status"] = "DISPATCH_ENTERED_NOT_YET_RETURNED"
                try writeOnce(receipt, at: directory.appendingPathComponent(
                    String(format: "%02d.dispatch-intent.json", sequence)))
                coordinate.scroll(byDeltaX: 0, deltaY: CGFloat(request.lineAmount * request.pixelsPerLine))
                receipt["cursorAfter"] = cursor() ?? [:]
                receipt["status"] = "DISPATCH_RETURNED"
                receipt["returnedAtEpoch"] = Date().timeIntervalSince1970
                try checkRequest(request, sequence: sequence, config: config)
                try writeOnce(receipt, at: responseURL)
            } catch {
                receipt["error"] = String(describing: error)
                if receipt["scrollCalled"] as? Bool == true {
                    receipt["status"] = "DISPATCH_PARTIAL_OR_POSTCHECK_FAILED"
                }
                try writeOnce(receipt, at: responseURL)
                throw error
            }
        }
        try writeOnce(["schema": "NotebookSidebarXCTestTerminal.v1", "nonce": config.nonce,
                       "coordinateCallsReturned": 2, "nativeAcceptanceClaim": false,
                       "originalObserverOwnsMovementBodyAndReturnAssertions": true],
                      at: directory.appendingPathComponent("TERMINAL.json"))
    }
}
