import Foundation
import CryptoKit

/// The portable identity of one occurrence, independent of its reusable Hanlin app identifier.
/// The payload digest and monotonically increasing revision are both required for compare-and-swap.
public struct NotebookEmbeddedContentReference: Codable, Hashable, Sendable {
    public let documentID: UUID
    public let instanceID: UUID
    public let appID: String
    public let revision: UInt64
    public let payloadDigest: String
    public let title: String
    public let fallbackSummary: String

    public static func == (lhs: Self, rhs: Self) -> Bool {
        lhs.documentID == rhs.documentID && lhs.instanceID == rhs.instanceID
            && lhs.appID.utf8.elementsEqual(rhs.appID.utf8) && lhs.revision == rhs.revision
            && lhs.payloadDigest == rhs.payloadDigest && lhs.title.utf8.elementsEqual(rhs.title.utf8)
            && lhs.fallbackSummary.utf8.elementsEqual(rhs.fallbackSummary.utf8)
    }

    public func hash(into hasher: inout Hasher) {
        hasher.combine(documentID); hasher.combine(instanceID); hasher.combine(revision)
        hasher.combine(Data(appID.utf8)); hasher.combine(payloadDigest)
        hasher.combine(Data(title.utf8)); hasher.combine(Data(fallbackSummary.utf8))
    }
}

/// The original payload owner is explicit in the native envelope. The payload remains opaque.
public enum NotebookEmbeddedContentPayloadFormat: String, Codable, Equatable, Sendable {
    case hanlinRichDocument = "hanlin.rich-document"
    case textStudioState = "nativeapp.textstudio.state"

    fileprivate func validate(appID: String) throws {
        switch self {
        case .hanlinRichDocument:
            guard appID != "nativeapp.textstudio" else {
                throw NotebookEmbeddedContentError.unsupportedFormat
            }
        case .textStudioState:
            guard appID.utf8.elementsEqual("nativeapp.textstudio".utf8) else {
                throw NotebookEmbeddedContentError.unsupportedFormat
            }
        }
    }
}

/// A native note extension. Notebook does not interpret or re-encode the original app payload.
public struct NotebookEmbeddedContent: Equatable, Sendable {
    public static let maximumPayloadBytes = 128 * 1024
    public static let maximumEncodedBlockBytes = 256 * 1024
    public static let maximumInstances = 16
    public let reference: NotebookEmbeddedContentReference
    public let payloadFormat: NotebookEmbeddedContentPayloadFormat
    public let payload: Data
    public let operationID: UUID?
    public let parentDigest: String?

    public init(documentID: UUID, instanceID: UUID = UUID(), appID: String,
                title: String, fallbackSummary: String, payload: Data,
                payloadFormat: NotebookEmbeddedContentPayloadFormat = .hanlinRichDocument) throws {
        try payloadFormat.validate(appID: appID)
        try Self.validate(appID: appID, title: title, summary: fallbackSummary, payload: payload)
        reference = .init(documentID: documentID, instanceID: instanceID, appID: appID,
                          revision: 0, payloadDigest: Self.digest(payload), title: title,
                          fallbackSummary: fallbackSummary)
        self.payloadFormat = payloadFormat
        self.payload = payload
        operationID = nil
        parentDigest = nil
    }

    private init(reference: NotebookEmbeddedContentReference,
                 payloadFormat: NotebookEmbeddedContentPayloadFormat, payload: Data,
                 operationID: UUID?, parentDigest: String?) {
        self.reference = reference
        self.payloadFormat = payloadFormat
        self.payload = payload
        self.operationID = operationID
        self.parentDigest = parentDigest
    }

    public func replacingPayload(_ payload: Data, fallbackSummary: String,
                                 operationID: UUID) throws -> Self {
        try Self.validate(appID: reference.appID, title: reference.title, summary: fallbackSummary, payload: payload)
        guard reference.revision < UInt64.max else { throw NotebookEmbeddedContentError.revisionExhausted }
        return Self(reference: .init(documentID: reference.documentID, instanceID: reference.instanceID,
                                    appID: reference.appID, revision: reference.revision + 1,
                                    payloadDigest: Self.digest(payload), title: reference.title,
                                    fallbackSummary: fallbackSummary),
                    payloadFormat: payloadFormat, payload: payload,
                    operationID: operationID, parentDigest: reference.payloadDigest)
    }

    static func digest(_ data: Data) -> String {
        SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    }

    private static func validate(appID: String, title: String, summary: String, payload: Data) throws {
        guard !payload.isEmpty, payload.count <= maximumPayloadBytes else {
            throw NotebookEmbeddedContentError.payloadTooLarge
        }
        // Canonical app IDs are never manufactured per instance to borrow app-scoped storage.
        guard !appID.isEmpty, appID.utf8.count <= 200,
              appID.utf8.allSatisfy({ (48...57).contains($0) || (65...90).contains($0)
                  || (97...122).contains($0) || $0 == 45 || $0 == 46 || $0 == 95 }),
              !title.isEmpty, title.utf8.count <= 256, summary.utf8.count <= 4096,
              !title.unicodeScalars.contains(where: { CharacterSet.controlCharacters.contains($0) }),
              !summary.unicodeScalars.contains(where: {
                  CharacterSet.controlCharacters.contains($0) && !CharacterSet.whitespacesAndNewlines.contains($0)
              })
        else { throw NotebookEmbeddedContentError.invalidMetadata }
    }

    private struct Envelope: Codable {
        let formatVersion: Int
        let payloadFormat: String
        let reference: NotebookEmbeddedContentReference
        let payload: Data
        let operationID: UUID?
        let parentDigest: String?
    }

    func encodedEnvelope() throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        return try encoder.encode(Envelope(formatVersion: 1, payloadFormat: payloadFormat.rawValue,
                                           reference: reference, payload: payload,
                                           operationID: operationID, parentDigest: parentDigest))
    }

    static func decodeEnvelope(_ data: Data) throws -> Self {
        guard data.count <= maximumEncodedBlockBytes else { throw NotebookEmbeddedContentError.payloadTooLarge }
        // Unknown native envelope fields fail closed and remain byte-for-byte in the source.
        // Future original Hanlin fields remain opaque in payload and are never touched here.
        guard let object = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              Set(object.keys).isSubset(of: ["formatVersion", "payloadFormat", "reference", "payload", "operationID", "parentDigest"]),
              let identity = object["reference"] as? [String: Any],
              Set(identity.keys) == Set(["documentID", "instanceID", "appID", "revision", "payloadDigest", "title", "fallbackSummary"])
        else { throw NotebookEmbeddedContentError.unsupportedFormat }
        let value = try JSONDecoder().decode(Envelope.self, from: data)
        guard value.formatVersion == 1,
              let payloadFormat = NotebookEmbeddedContentPayloadFormat(rawValue: value.payloadFormat) else {
            throw NotebookEmbeddedContentError.unsupportedFormat
        }
        try payloadFormat.validate(appID: value.reference.appID)
        try validate(appID: value.reference.appID, title: value.reference.title,
                     summary: value.reference.fallbackSummary, payload: value.payload)
        guard value.reference.payloadDigest == digest(value.payload),
              (value.reference.revision == 0 && value.operationID == nil && value.parentDigest == nil)
                || (value.reference.revision > 0 && value.operationID != nil
                    && value.parentDigest?.utf8.count == 64
                    && value.parentDigest?.utf8.allSatisfy({ (48...57).contains($0) || (97...102).contains($0) }) == true)
        else { throw NotebookEmbeddedContentError.invalidMetadata }
        return Self(reference: value.reference, payloadFormat: payloadFormat, payload: value.payload,
                    operationID: value.operationID, parentDigest: value.parentDigest)
    }
}

public enum NotebookEmbeddedContentError: Error, Equatable {
    case invalidMetadata, unsupportedFormat, payloadTooLarge, tooManyInstances
    case missingDocumentIdentity, ambiguousDocumentIdentity, foreignDocument, duplicateInstance
    case staleRevision, operationMismatch, revisionExhausted, unconfigured, closed
    case readOnly, rendererUnavailable, notDurable
}

/// A block's exact source range uses the editor's UTF-16 coordinates.
public struct NotebookEmbeddedContentBlock: Sendable {
    public let content: NotebookEmbeddedContent
    public let range: NSRange
    public let lines: ClosedRange<Int>
}

public struct NotebookEmbeddedContentScan: Sendable {
    public let documentID: UUID?
    public let hasInvalidDocumentIdentity: Bool
    public let blocks: [NotebookEmbeddedContentBlock]
    public let issues: [NotebookEmbeddedContentError]
    /// Native metadata comments are kept in source but folded, including unsupported versions.
    let metadataLines: Set<Int>
}

public struct NotebookEmbeddedContentCommit: Codable, Equatable, Sendable {
    public let reference: NotebookEmbeddedContentReference
    public let operationID: UUID?
}

/// Source-preserving Markdown and AsciiDoc extension syntax, over the original Notebook parser.
/// The three lines are an ordinary readable link, a summary and one opaque metadata comment.
public enum NotebookEmbeddedContentFormat {
    private static func prefix(_ name: String, syntax: NoteSyntax) -> String {
        syntax == .markdown ? "<!-- notebook-\(name):" : "// notebook-\(name):"
    }

    private static func comment(_ name: String, value: String, syntax: NoteSyntax) -> String {
        let body = "\(prefix(name, syntax: syntax))v1 \(value)"
        return syntax == .markdown ? body + " -->" : body
    }

    public static func documentMetadata(_ id: UUID, syntax: NoteSyntax) -> String {
        comment("document", value: id.uuidString.lowercased(), syntax: syntax)
    }

    private static func readable(_ text: String, syntax: NoteSyntax) -> String {
        let line = text.split(whereSeparator: \.isWhitespace).joined(separator: " ")
        let special = syntax == .markdown ? "\\[]*_<>#!|\u{60}" : "\\[]*_<>#!|:\u{60}"
        return line.map { special.contains($0) ? "\\" + String($0) : String($0) }.joined()
    }

    private static func fallbackLines(_ content: NotebookEmbeddedContent, syntax: NoteSyntax) -> [String] {
        let title = readable(content.reference.title, syntax: syntax)
        let address = "notebook-miniapp:\(content.reference.instanceID.uuidString.lowercased())"
        let link = syntax == .markdown ? "[\(title)](\(address))" : "link:\(address)[\(title)]"
        let summary = readable(content.reference.fallbackSummary, syntax: syntax)
        return [link, summary.isEmpty ? title : summary]
    }

    public static func source(_ content: NotebookEmbeddedContent, syntax: NoteSyntax) throws -> String {
        let result = (fallbackLines(content, syntax: syntax)
                      + [comment("miniapp", value: try content.encodedEnvelope().base64EncodedString(), syntax: syntax)])
            .joined(separator: "\n")
        guard result.utf8.count <= NotebookEmbeddedContent.maximumEncodedBlockBytes else {
            throw NotebookEmbeddedContentError.payloadTooLarge
        }
        return result
    }

    public static func scan(_ source: String, syntax: NoteSyntax = .markdown) -> NotebookEmbeddedContentScan {
        scan(source as NSString, document: MarkdownParser.parse(source, syntax: syntax))
    }

    /// Uses the editor's already parsed document. It never runs another Hanlin parser.
    static func scan(_ text: NSString, document: MarkdownDocument) -> NotebookEmbeddedContentScan {
        // Ordinary notes take no per-line allocations or JSON work.
        guard text.range(of: "notebook-").location != NSNotFound else {
            return .init(documentID: nil, hasInvalidDocumentIdentity: false, blocks: [], issues: [], metadataLines: [])
        }
        let syntax = document.syntax
        var identities: [UUID] = []
        var invalidIdentity = false
        var metadata = Set<Int>()
        var candidates: [NotebookEmbeddedContentBlock] = []
        var markerCount = 0
        var issues: [NotebookEmbeddedContentError] = []

        func eligible(_ index: Int) -> Bool {
            guard document.lines.indices.contains(index) else { return false }
            if let block = document.lines[index].block {
                switch document.blocks[block].kind {
                case .code, .frontmatter, .mermaid, .math, .table, .quote: return false
                default: break
                }
            }
            switch document.lines[index].kind {
            case .code, .fence, .frontmatter, .frontmatterDelimiter, .math, .mathDelimiter,
                 .tableHeader, .tableDelimiter, .tableRow: return false
            default: return true
            }
        }

        func value(_ line: String, name: String) -> String? {
            let start = prefix(name, syntax: syntax) + "v1 "
            guard line.hasPrefix(start) else { return nil }
            if syntax == .markdown {
                guard line.hasSuffix(" -->") else { return nil }
                return String(line.dropFirst(start.count).dropLast(4))
            }
            return String(line.dropFirst(start.count))
        }

        for index in document.lines.indices where eligible(index) {
            let range = document.lines[index].range
            guard range.length > 0, range.upperBound <= text.length else { continue }
            // Inspect a bounded prefix before allocating or decoding a potentially hostile payload.
            let head = text.substring(with: NSRange(location: range.location, length: min(40, range.length)))
            if head.hasPrefix(prefix("document", syntax: syntax)) {
                metadata.insert(index)
                guard range.length <= 128,
                      let raw = value(text.substring(with: range), name: "document"),
                      raw.utf8.count == 36, let id = UUID(uuidString: raw)
                else { invalidIdentity = true; continue }
                identities.append(id)
            } else if head.hasPrefix(prefix("miniapp", syntax: syntax)) {
                metadata.insert(index)
                markerCount += 1
                guard markerCount <= NotebookEmbeddedContent.maximumInstances else { continue }
                guard range.length <= NotebookEmbeddedContent.maximumEncodedBlockBytes else {
                    issues.append(.payloadTooLarge); continue
                }
                guard let raw = value(text.substring(with: range), name: "miniapp"),
                      raw.utf8.count <= NotebookEmbeddedContent.maximumEncodedBlockBytes,
                      let data = Data(base64Encoded: raw),
                      let content = try? NotebookEmbeddedContent.decodeEnvelope(data),
                      index >= 2, eligible(index - 2), eligible(index - 1)
                else { issues.append(.unsupportedFormat); continue }
                let fallback = fallbackLines(content, syntax: syntax)
                guard Data(text.substring(with: document.lines[index - 2].range).utf8) == Data(fallback[0].utf8),
                      Data(text.substring(with: document.lines[index - 1].range).utf8) == Data(fallback[1].utf8)
                else { issues.append(.invalidMetadata); continue }
                let start = document.lines[index - 2].range.location
                candidates.append(.init(content: content,
                                        range: NSRange(location: start, length: range.upperBound - start),
                                        lines: (index - 2)...index))
            }
        }
        if identities.count > 1 { invalidIdentity = true }
        let id = identities.count == 1 && !invalidIdentity ? identities[0] : nil
        if invalidIdentity { issues.append(.ambiguousDocumentIdentity) }
        if id == nil && !candidates.isEmpty { issues.append(.missingDocumentIdentity) }
        let counts = Dictionary(grouping: candidates, by: { $0.content.reference.instanceID }).mapValues(\.count)
        var blocks: [NotebookEmbeddedContentBlock] = []
        for candidate in candidates {
            guard let id, candidate.content.reference.documentID == id else {
                issues.append(.foreignDocument); continue
            }
            guard counts[candidate.content.reference.instanceID] == 1 else {
                issues.append(.duplicateInstance); continue
            }
            blocks.append(candidate)
        }
        if markerCount > NotebookEmbeddedContent.maximumInstances {
            issues.append(.tooManyInstances)
            blocks = []
        }
        return .init(documentID: id, hasInvalidDocumentIdentity: invalidIdentity,
                     blocks: blocks, issues: issues, metadataLines: metadata)
    }

    /// Replays of the current operation are idempotent. A different current snapshot fails CAS.
    /// Renderer callback generations separately fence authoritative Undo/Redo and note replacement.
    public static func replacing(in source: String, expected: NotebookEmbeddedContentReference,
                                 payload: Data, fallbackSummary: String, operationID: UUID,
                                 syntax: NoteSyntax = .markdown) throws -> (text: String, commit: NotebookEmbeddedContentCommit) {
        let scan = scan(source, syntax: syntax)
        guard !scan.hasInvalidDocumentIdentity else { throw NotebookEmbeddedContentError.ambiguousDocumentIdentity }
        guard let id = scan.documentID else { throw NotebookEmbeddedContentError.missingDocumentIdentity }
        guard id == expected.documentID else { throw NotebookEmbeddedContentError.foreignDocument }
        guard let block = scan.blocks.first(where: { $0.content.reference.instanceID == expected.instanceID }) else {
            throw scan.issues.contains(.duplicateInstance) ? NotebookEmbeddedContentError.duplicateInstance
                : NotebookEmbeddedContentError.staleRevision
        }
        if block.content.operationID == operationID {
            guard block.content.reference.appID == expected.appID,
                  block.content.reference.title.utf8.elementsEqual(expected.title.utf8),
                  expected.revision < UInt64.max,
                  block.content.reference.revision == expected.revision + 1,
                  block.content.parentDigest == expected.payloadDigest,
                  block.content.payload == payload,
                  Data(block.content.reference.fallbackSummary.utf8) == Data(fallbackSummary.utf8)
            else { throw NotebookEmbeddedContentError.operationMismatch }
            return (source, .init(reference: block.content.reference, operationID: operationID))
        }
        guard block.content.reference == expected else { throw NotebookEmbeddedContentError.staleRevision }
        let next = try block.content.replacingPayload(payload, fallbackSummary: fallbackSummary, operationID: operationID)
        let replacement = try self.source(next, syntax: syntax)
        let result = (source as NSString).replacingCharacters(in: block.range, with: replacement)
        return (result, .init(reference: next.reference, operationID: operationID))
    }
}
