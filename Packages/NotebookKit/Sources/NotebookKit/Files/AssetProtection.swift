import Foundation

enum AssetProtection {
    static func isRelativeName(_ name: String) -> Bool {
        // Split on the actual path separator, even next to a combining mark.
        !name.utf8.contains(0) && name.unicodeScalars.split(separator: "/", omittingEmptySubsequences: false)
            .allSatisfy { !$0.isEmpty && String($0) != "." && String($0) != ".." }
    }

    /// Apple Notes uses subfolders. Check each existing component, including .assets itself.
    static func allows(_ name: String, in assets: URL, forCleanup: Bool = false) -> Bool {
        guard isRelativeName(name) else { return false }
        var url = assets.deletingLastPathComponent()
        var type: FileAttributeType?
        for part in (".assets/" + name).unicodeScalars.split(separator: "/") {
            url.appendPathComponent(String(part), isDirectory: false)
            do {
                type = try FileManager.default.attributesOfItem(atPath: url.path)[.type] as? FileAttributeType
                guard type == .typeDirectory || type == .typeRegular else { return false }
            } catch CocoaError.fileReadNoSuchFile {
                return !forCleanup
            } catch {
                return false
            }
        }
        // A truncated link must never send an entire directory to the Trash.
        return !forCleanup || type == .typeRegular
    }
}
