import Foundation

actor Fixture {
    var version = "v1"
    var text = "שלום"
    var managed = true
    var scope = "space"
    var writes = 0
    var badReceipt = false
    var revoked = false
    var foreign = false
    var rich = false
    func revoke() { revoked = true }
    func validate() throws { if revoked { throw ManagedNotebookDocumentClient.Failure.wrongSession } }
    func change() { version = "remote-v2"; text = "remote" }
    func setManaged(_ value: Bool) { managed = value }
    func setBadReceipt() { badReceipt = true }
    func setForeign() { foreign = true }
    func setRich() { rich = true }
    func request(_ r: ManagedNotebookDocumentClient.Request) throws -> Data {
        let p = r.path
        var json: [String: Any]
        if p == ["v1", "pinkha", "capabilities"] {
            json = ["contract": "pinkha-torah-native-v1", "managedPlaintextDocuments": 1, "currentWriterObjectCreate": 1]
        } else if p == ["v1","spaces","space","pinkha","managed-documents","doc"] {
            json = ["spaceId": foreign ? "foreign" : scope, "objectId": "doc", "managedPlaintext": managed]
        } else if p == ["v1","spaces","space","objects","doc"] {
            json = ["objectId":"doc","record":["id":"doc","spaceId":scope,"any":["type":"page","name":"Title"]]]
        } else if p == ["v1","spaces","space","objects","doc","editor","editor_blocks","markdown"] {
            json = ["content": text, "version": version]
        } else if p == ["v1","spaces","space","query"] {
            json = ["records":[["id":"block","type":rich ? "file" : "paragraph","text":text,"nav":["parentId":"","pos":"a"]]],"total":1,"hasNext":false]
        } else if p == ["v1","spaces","space","objects","doc","editor","editor_blocks","blocks","block"] && r.method == "PATCH" {
            let body = try JSONSerialization.jsonObject(with:r.body!) as! [String:Any]
            guard body["ifVersion"] as? String == version, body["ifStartedAt"] as? String == "run",
                  let next = (body["set"] as? [String:String])?["text"] else { throw ManagedNotebookDocumentClient.Failure.changedDocument }
            writes += 1
            text = next
            version = "v3"
            json = ["recordIds":["block"],"versionId":"commit","engineStartedAt":"run","editorVersion":badReceipt ? "wrong" : version]
        } else { fatalError("unexpected route") }
        return try JSONSerialization.data(withJSONObject: json)
    }
}

@main struct Acceptance {
    static func main() async throws {
        func make(_ f: Fixture) throws -> ManagedNotebookDocumentClient {
            try .init(scope: .init(accountID:"account",spaceID:"space",engineStartedAt:"run",generation:UUID()),
                validateLease:{try await f.validate()},transport:{try await f.request($0)})
        }
        let f = Fixture(), client = try make(f)
        let original = try await client.read(objectID:"doc")
        precondition(original.markdown == "שלום")
        let updated = try await client.replaceParagraph(in:original,blockID:"block",inlineMarkdown:"עברית **מודגשת**")
        precondition(updated.markdown == "עברית **מודגשת**")
        let firstWrites = await f.writes
        precondition(firstWrites == 1)
        print("PASS native path shape and verified Unicode paragraph readback (fixture)")

        do { _ = try await client.replaceParagraph(in:original,blockID:"block",inlineMarkdown:"stale"); fatalError("stale write") }
        catch ManagedNotebookDocumentClient.Failure.changedDocument {}
        let staleWrites = await f.writes
        precondition(staleWrites == 1)
        print("PASS stale snapshot rejected before PATCH")

        let foreign = Fixture(), foreignClient = try make(foreign)
        await foreign.setForeign()
        do { _ = try await foreignClient.read(objectID:"doc"); fatalError("foreign scope") }
        catch ManagedNotebookDocumentClient.Failure.notManaged {}
        print("PASS foreign root scope rejected")

        let encrypted = Fixture(), encryptedClient = try make(encrypted)
        await encrypted.setManaged(false)
        do { _ = try await encryptedClient.read(objectID:"doc"); fatalError("encrypted object") }
        catch ManagedNotebookDocumentClient.Failure.notManaged {}
        print("PASS ordinary encrypted root rejected")

        let uncertain = Fixture(), uncertainClient = try make(uncertain)
        let before = try await uncertainClient.read(objectID:"doc")
        await uncertain.setBadReceipt()
        do { _ = try await uncertainClient.replaceParagraph(in:before,blockID:"block",inlineMarkdown:"next"); fatalError("bad ACK") }
        catch ManagedNotebookDocumentClient.Failure.unverifiedWrite {}
        let uncertainWrites = await uncertain.writes
        precondition(uncertainWrites == 1)
        print("PASS unverified ACK not retried")

        let revoked = Fixture(), revokedClient = try make(revoked)
        let old = try await revokedClient.read(objectID:"doc")
        await revoked.revoke()
        do { _ = try await revokedClient.replaceParagraph(in:old,blockID:"block",inlineMarkdown:"next"); fatalError("revoked") }
        catch ManagedNotebookDocumentClient.Failure.wrongSession {}
        let revokedWrites = await revoked.writes
        precondition(revokedWrites == 0)
        print("PASS revoked fixture lease rejected")

        let rich = Fixture(), richClient = try make(rich)
        await rich.setRich()
        let read = try await richClient.read(objectID:"doc")
        do { _ = try await richClient.replaceParagraph(in:read,blockID:"block",inlineMarkdown:"next"); fatalError("rich block") }
        catch ManagedNotebookDocumentClient.Failure.unsupportedBlock {}
        let richWrites = await rich.writes
        precondition(richWrites == 0)
        print("PASS unsupported rich block not overwritten")
    }
}
