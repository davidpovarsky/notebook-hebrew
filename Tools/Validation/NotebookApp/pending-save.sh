#!/bin/bash
# From the repo root on macOS. Exercise the exact iOS coordinator with isolated
# Workspace and UIKit boundaries. No simulator, account, or real note required.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -f "$tmp/probe.swift" "$tmp/probe"; rmdir "$tmp"' EXIT
cat > "$tmp/probe.swift" <<'SWIFT'
import Foundation
enum UIBackgroundTaskIdentifier { case invalid, active }
@MainActor final class UIApplication {
    static let shared = UIApplication()
    var starts = 0, ends = 0
    func beginBackgroundTask(withName: String, expirationHandler: @escaping () -> Void) -> UIBackgroundTaskIdentifier {
        starts += 1
        return .active
    }
    func endBackgroundTask(_ id: UIBackgroundTaskIdentifier) { ends += 1 }
}
@MainActor private final class Workspace {
    enum Failure: Error { case transient }
    let owner = NotebookEmbeddedBackgroundSave()
    var attempts = 0, errors = 0, failures = 0, additional = 0
    let file = URL(fileURLWithPath: CommandLine.arguments[1])
    let draft = "**עברית** [item](file.md)\n<!-- opaque -->"
    func saveAllWithEmbeddedContent() async throws {
        attempts += 1
        if attempts == 1 {
            await Task.yield()
            for _ in 0..<additional { owner.request(workspace: self, backgroundTime: false) }
        }
        if attempts <= failures { throw Failure.transient }
        try draft.write(to: file, atomically: true, encoding: .utf8)
    }
    func reportEmbeddedContentFailure(_ error: Error) { errors += 1 }
}
SWIFT
sed -n '/^private final class NotebookEmbeddedBackgroundSave {/,/^}/p' Packages/NotebookKit/Sources/NotebookKit/UI/iOS/TouchScene.swift | sed '1i\
@MainActor
' >> "$tmp/probe.swift"
cat >> "$tmp/probe.swift" <<'SWIFT'
@main enum Probe {
    @MainActor static func main() async throws {
        var failed = false
        for (failures, additional) in [(1, 2), (1, 0), (2, 1), (0, 1)] {
            let w = Workspace(), app = UIApplication.shared
            w.failures = failures
            w.additional = additional
            try "original".write(to: w.file, atomically: true, encoding: .utf8)
            let start = app.starts, end = app.ends
            w.owner.request(workspace: w, backgroundTime: true)
            let deadline = Date().addingTimeInterval(5)
            while app.ends == end && Date() < deadline { try await Task.sleep(for: .milliseconds(1)) }
            let expected = additional > 0 ? 2 : 1
            let recovered = failures < expected
            let contents = try String(contentsOf: w.file, encoding: .utf8)
            let ok = app.starts == start + 1 && app.ends == end + 1 && w.attempts == expected
                && w.errors == (recovered ? 0 : 1) && contents == (recovered ? w.draft : "original")
            print(ok ? "PASS" : "FAIL", "failures", failures, "additional", additional,
                  "attempts", w.attempts, "errors", w.errors, "draftOnDisk", contents == w.draft)
            failed = failed || !ok
            try FileManager.default.removeItem(at: w.file)
        }
        if failed { exit(1) }
    }
}
SWIFT
xcrun swiftc -swift-version 6 -parse-as-library "$tmp/probe.swift" -o "$tmp/probe"
"$tmp/probe" "$tmp/fixture.md"
