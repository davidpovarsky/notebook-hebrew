import Foundation
import NotebookKit
import TorahInspectorCore

/// A source as the address of an ordinary link in a note: the only thing that ties a note to a source.
struct NotebookTorahSourceLink: Sendable, Equatable {
    let providerID: String
    let reference: String
    /// Local corpora number their books, so a number alone could name another book after a new installation.
    let bookID: String?

    static let scheme = "torah-source"
    private static let sefariaHosts: Set<String> = ["www.sefaria.org", "sefaria.org", "www.sefaria.org.il", "sefaria.org.il"]
    private static let plainCharacters = CharacterSet(charactersIn: "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.~")

    init(providerID: String, reference: String, bookID: String? = nil) {
        self.providerID = providerID
        self.reference = reference
        self.bookID = bookID
    }

    init(_ selection: TorahInspectorSelection) {
        self.init(providerID: selection.providerID, reference: selection.relationshipRef,
                  bookID: selection.providerID == "sefaria" ? nil : (selection.expectedSource ?? selection.sourceContext)?.stableBookID)
    }

    /// Reads an address written here, or copied from Sefaria's site.
    init?(address: String) {
        guard let parts = URLComponents(string: address), let scheme = parts.scheme?.lowercased(), let host = parts.host else { return nil }
        let path = parts.percentEncodedPath.split(separator: "/", omittingEmptySubsequences: true)
        // One part only: Sefaria's /topics/…, /sheets/… and the like aren't texts.
        guard path.count == 1, let reference = String(path[0]).removingPercentEncoding, !reference.isEmpty else { return nil }
        if scheme == "https" || scheme == "http" {
            guard Self.sefariaHosts.contains(host.lowercased()) else { return nil }
            self.init(providerID: "sefaria", reference: reference)
        } else if scheme == Self.scheme {
            // Written here alone, so anything Notebook doesn't write is no address of a source.
            guard !host.isEmpty, parts.user == nil, parts.password == nil, parts.port == nil, parts.fragment == nil,
                  reference.utf8.count <= 4_096,
                  !reference.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains) else { return nil }
            self.init(providerID: host, reference: reference, bookID: parts.queryItems?.first { $0.name == "book" }?.value)
        } else {
            return nil
        }
    }

    /// Sefaria's sources have a page of their own, which opens from the note in any app. Others get an address that
    /// says what they are.
    var address: String {
        guard providerID == "sefaria" else {
            return "\(Self.scheme)://\(Self.encoded(providerID))/\(Self.encoded(reference))" + (bookID.map { "?book=\(Self.encoded($0))" } ?? "")
        }
        // As Sefaria writes them: "Mishneh Torah, Shabbat 1:1" is Mishneh_Torah%2C_Shabbat.1.1.
        var words = reference.split(separator: " ").map(String.init)
        var place = ""
        if words.count > 1, let last = words.last, last.first?.isNumber == true {
            place = "." + last.replacingOccurrences(of: ":", with: ".")
            words.removeLast()
        }
        return "https://www.sefaria.org/" + Self.encoded(words.joined(separator: "_") + place)
    }

    func isSame(as other: Self) -> Bool {
        guard providerID == other.providerID else { return false }
        if providerID == "sefaria" { return Self.sefariaKey(reference) == Self.sefariaKey(other.reference) }
        if let bookID, let otherBook = other.bookID, bookID != otherBook { return false }
        return reference == other.reference
    }

    func query(citations: [String]) -> NoteAddressQuery {
        NoteAddressQuery(mark: providerID == "sefaria" ? "sefaria.org" : Self.scheme + "://", citations: citations) { [self] address in
            Self(address: address).map(isSame) ?? false
        }
    }

    /// "Genesis 1:1", "Genesis.1.1" and "Genesis_1:1" all open the same text there.
    private static func sefariaKey(_ reference: String) -> String {
        reference.split { " _.:".contains($0) }.joined(separator: ".")
    }

    private static func encoded(_ string: String) -> String {
        string.addingPercentEncoding(withAllowedCharacters: plainCharacters) ?? string
    }
}
