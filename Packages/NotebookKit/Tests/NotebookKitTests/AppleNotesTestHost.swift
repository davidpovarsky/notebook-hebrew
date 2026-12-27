#if os(macOS)
import Darwin
import Foundation
import XCTest

/// Run just the calling SwiftPM XCTest in a fresh host. A zero exit alone can mean no tests matched,
/// so callers also check a per-run marker written by the selected test.
final class AppleNotesTestHost {
    private var children: [Child] = []
    let id: String
    let root: URL
    let role: String?
    private let test: String
    private let bundle: URL
    private let timeout: TimeInterval

    init(_ type: XCTestCase.Type, prefix: String, timeout: TimeInterval, method: String = #function) throws {
        let env = ProcessInfo.processInfo.environment
        test = String(reflecting: type) + "/" + method.replacingOccurrences(of: "()", with: "")
        bundle = Bundle(for: type).bundleURL
        self.timeout = timeout
        role = env["NOTEBOOK_SYNC_TEST_ROLE"]
        if role != nil {
            guard env["NOTEBOOK_SYNC_TEST_CASE"] == test,
                  env["NOTEBOOK_SYNC_TEST_PARENT"] == String(getppid()) else {
                throw Failure("Unexpected child test or parent")
            }
            id = try XCTUnwrap(UUID(uuidString: env["NOTEBOOK_SYNC_TEST_ID"] ?? "")).uuidString
            let path = try XCTUnwrap(env["NOTEBOOK_SYNC_TEST_ROOT"])
            root = URL(fileURLWithPath: path, isDirectory: true)
            let info = try root.resourceValues(forKeys: [.isDirectoryKey, .isSymbolicLinkKey])
            guard path.hasPrefix("/"), root.lastPathComponent == prefix + id,
                  root.resolvingSymlinksInPath().standardizedFileURL.path == path,
                  info.isDirectory == true, info.isSymbolicLink == false else {
                throw Failure("Invalid parent test directory")
            }
        } else {
            id = UUID().uuidString
            root = FileManager.default.temporaryDirectory.resolvingSymlinksInPath().standardizedFileURL
                .appendingPathComponent(prefix + id, isDirectory: true)
            try FileManager.default.createDirectory(at: root, withIntermediateDirectories: false,
                                                    attributes: [.posixPermissions: 0o700])
        }
    }

    struct Failure: LocalizedError {
        let errorDescription: String?
        init(_ message: String) { errorDescription = message }
    }

    // A direct child keeps its PID until we collect it. Foundation.Process would reap it independently.
    final class Child {
        let processIdentifier: pid_t
        fileprivate init(_ pid: pid_t) { processIdentifier = pid }
        private(set) var terminationReason: Process.TerminationReason?
        private(set) var terminationStatus: Int32 = 0

        fileprivate func collect() throws -> Bool {
            if terminationReason != nil { return true }
            var status: Int32 = 0
            let result = waitpid(processIdentifier, &status, WNOHANG)
            if result == 0 || (result == -1 && errno == EINTR) { return false }
            guard result == processIdentifier else { throw Failure("waitpid \(processIdentifier) failed (errno \(errno))") }
            // Darwin's WTERMSIG and WEXITSTATUS are function-like C macros, unavailable in Swift.
            let signal = status & 0x7f
            if signal == 0x7f { return false }
            terminationReason = signal == 0 ? .exit : .uncaughtSignal
            terminationStatus = signal == 0 ? (status >> 8) & 0xff : signal
            return true
        }

        var isRunning: Bool {
            do { return try !collect() }
            catch { XCTFail(error.localizedDescription); return true }
        }
    }

    func start(_ role: String, writer: Int32? = nil) throws -> Child {
        guard self.role == nil else { throw Failure("Only the parent can launch test hosts") }
        let executable = CommandLine.arguments.first.map { URL(fileURLWithPath: $0) }
        guard let runner = [Bundle.main.executableURL, executable].compactMap({ $0 }).first(where: {
            $0.lastPathComponent == "xctest" && FileManager.default.isExecutableFile(atPath: $0.path)
        }), bundle.pathExtension == "xctest" else {
            throw Failure("Run \(test) in the macOS SwiftPM XCTest host")
        }
        // The parent's test plan and test-manager connection belong to that process alone.
        var env = ProcessInfo.processInfo.environment.filter { !$0.key.hasPrefix("XCTest") }
        env["NOTEBOOK_SYNC_TEST_CASE"] = test
        env["NOTEBOOK_SYNC_TEST_ID"] = id
        env["NOTEBOOK_SYNC_TEST_PARENT"] = String(getpid())
        env["NOTEBOOK_SYNC_TEST_ROOT"] = root.path
        env["NOTEBOOK_SYNC_TEST_ROLE"] = role
        env["NOTEBOOK_SYNC_TEST_WRITER"] = writer.map { String($0) }
        var args: [UnsafeMutablePointer<CChar>?] = [runner.path, "-XCTest", test, bundle.path].map { strdup($0) } + [nil]
        var vars: [UnsafeMutablePointer<CChar>?] = env.map { strdup("\($0.key)=\($0.value)") } + [nil]
        defer {
            for pointer in args { free(pointer) }
            for pointer in vars { free(pointer) }
        }
        guard !args.dropLast().contains(nil), !vars.dropLast().contains(nil) else {
            throw Failure("Could not allocate test host arguments")
        }
        var pid: pid_t = 0
        let code = posix_spawn(&pid, runner.path, nil, nil, &args, &vars)
        guard code == 0, pid > 0 else { throw Failure("Could not launch \(test) (errno \(code))") }
        let child = Child(pid)
        children.append(child)
        return child
    }

    func wait(for child: Child, marker: String? = nil) async throws {
        let deadline = DispatchTime.now() + timeout
        while try !child.collect() {
            if let marker, FileManager.default.fileExists(atPath: root.appendingPathComponent(marker).path) { return }
            guard DispatchTime.now() < deadline else { throw Failure("Timed out waiting for \(marker ?? "exit") in \(test)") }
            try await Task.sleep(nanoseconds: 50_000_000)
        }
        guard marker == nil, child.terminationReason == .exit, child.terminationStatus == 0 else {
            throw Failure("\(test) child exited with \(child.terminationStatus) while waiting for \(marker ?? "exit")")
        }
    }

    func stop(_ child: Child) async throws {
        guard children.contains(where: { $0 === child }) else { throw Failure("Foreign child") }
        if try child.collect() { return }
        let deadline = DispatchTime.now() + 5
        if Darwin.kill(child.processIdentifier, SIGKILL) != 0 && errno != ESRCH {
            throw Failure("Could not stop \(child.processIdentifier) (errno \(errno))")
        }
        while try !child.collect() {
            guard DispatchTime.now() < deadline else { throw Failure("No confirmed exit for \(child.processIdentifier)") }
            try await Task.sleep(nanoseconds: 50_000_000)
        }
    }

    func cleanUp(suite: String? = nil) async throws {
        guard role == nil else { throw Failure("Only the parent can remove the test directory") }
        for child in children.reversed() {
            do { try await stop(child) }
            catch { XCTFail("\(error.localizedDescription) — test directory \(root.path)") }
        }
        guard children.allSatisfy({ $0.terminationReason != nil }) else {
            throw Failure("Unconfirmed child exit. Preserved \(root.path) and its settings")
        }
        if let suite {
            let defaults = try XCTUnwrap(UserDefaults(suiteName: suite))
            defaults.removePersistentDomain(forName: suite)
            guard defaults.synchronize(), defaults.persistentDomain(forName: suite)?.isEmpty != false else {
                throw Failure("Could not clear test suite \(suite)")
            }
        }
        try FileManager.default.removeItem(at: root)
    }
}
#endif
