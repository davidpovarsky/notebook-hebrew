import Foundation

@main struct Probe {
    static func main() {
        do {
            let a = CommandLine.arguments
            guard a.count >= 4 else { throw SharedDocumentFolder.Failure.invalidName }
            let folder = try SharedDocumentFolder(authorizedFolder: URL(fileURLWithPath: a[1], isDirectory: true))
            let name = a[3]
            func decoded(_ s: String) throws -> Data {
                guard let d = Data(base64Encoded: s) else { throw SharedDocumentFolder.Failure.notUTF8 }
                return d
            }
            let result: SharedDocumentFolder.Snapshot
            switch (a[2], a.count) {
            case ("read", 4): result = try folder.read(name)
            case ("create", 5): result = try folder.create(name, bytes: decoded(a[4]))
            case ("replace", 6): result = try folder.replace(.init(name: name, bytes: decoded(a[4])), with: decoded(a[5]))
            default: throw SharedDocumentFolder.Failure.invalidName
            }
            print(result.bytes.base64EncodedString())
        } catch {
            FileHandle.standardError.write(Data("\(error)\n".utf8))
            exit(1)
        }
    }
}
