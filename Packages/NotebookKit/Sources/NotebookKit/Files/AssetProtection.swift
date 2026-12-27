import Foundation

enum AssetProtection {
    static func isRelativeName(_ name: String) -> Bool {
        // Split on the actual path separator, even next to a combining mark.
        !name.utf8.contains(0) && name.unicodeScalars.split(separator: "/", omittingEmptySubsequences: false)
            .allSatisfy { !$0.isEmpty && String($0) != "." && String($0) != ".." }
    }

    /// Compare links by file name even when a relative path includes ./ or repeated separators.
    static func linkedName(_ raw: String) -> String? {
        let path = raw.removingPercentEncoding ?? raw
        let parts = path.unicodeScalars.split(separator: "/", omittingEmptySubsequences: false).map(String.init)
        guard let first = parts.first, !first.isEmpty, let last = parts.last, !last.isEmpty, last != "." else { return nil }
        let name = parts.filter { !$0.isEmpty && $0 != "." }.joined(separator: "/")
        return isRelativeName(name) ? name : nil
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

    /// A preview can be identical even when the drawing or board behind it differs.
    static func copyForMove(_ name: String, from source: URL, to target: URL, renaming: Bool) -> String? {
        let manager = FileManager.default
        let group = [name] + FileOperations.companionNames(of: name)
        guard group.allSatisfy({ allows($0, in: source) && allows($0, in: target) }),
              manager.fileExists(atPath: source.appendingPathComponent(name).path) else { return nil }
        let present = group.filter { FileOperations.exists(source.appendingPathComponent($0)) }
        let taken = group.filter { FileOperations.exists(target.appendingPathComponent($0)) }
        var stored = name
        if !taken.isEmpty {
            if taken == present && present.allSatisfy({
                manager.contentsEqual(atPath: source.appendingPathComponent($0).path,
                                      andPath: target.appendingPathComponent($0).path)
            }) { return name }
            guard renaming else { return nil }
            stored = FileOperations.freeAssetName(for: name, in: target)
        }

        let destinations = [stored] + FileOperations.companionNames(of: stored)
        do {
            for (old, new) in zip(group, destinations) where present.contains(old) {
                let to = target.appendingPathComponent(new)
                guard allows(new, in: target), !FileOperations.exists(to) else { return nil }
                try manager.createDirectory(at: to.deletingLastPathComponent(), withIntermediateDirectories: true)
                try manager.copyItem(at: source.appendingPathComponent(old), to: to)
            }
            return stored
        } catch {
            return nil
        }
    }
}
