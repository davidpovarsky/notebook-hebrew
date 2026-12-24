import Foundation
import TorahInspectorCore
import XCTest
@testable import NotebookTorahIntegration

/// The link that ties a note to a source, as it is written and as it is found again.
@MainActor
final class NotebookTorahLibraryTests: XCTestCase {
    private typealias Link = NotebookTorahSourceLink
    private let genesis = NotebookTorahSourceLink(providerID: "sefaria", reference: "Genesis 1:1")

    func testSefariaSourcesLinkToTheirPage() {
        XCTAssertEqual(genesis.address, "https://www.sefaria.org/Genesis.1.1")
        XCTAssertEqual(Link(providerID: "sefaria", reference: "Mishneh Torah, Shabbat 1:1").address,
                       "https://www.sefaria.org/Mishneh_Torah%2C_Shabbat.1.1")
        XCTAssertEqual(Link(providerID: "sefaria", reference: "I Samuel").address, "https://www.sefaria.org/I_Samuel")
    }

    func testLinksCopiedFromSefariaAreTheSameSource() {
        let query = genesis.query(citations: [])
        for address in ["https://www.sefaria.org/Genesis.1.1", "http://sefaria.org/Genesis_1:1?lang=bi&with=all",
                        "https://www.sefaria.org/Genesis%201%3A1", "https://www.sefaria.org.il/Genesis.1.1"] {
            XCTAssertTrue(query.matches(address), address)
        }
        for address in ["https://www.sefaria.org/Genesis.1.11", "https://www.sefaria.org/topics/Genesis.1.1",
                        "https://example.org/Genesis.1.1", "Genesis.md", "torah-source://otzaria/Genesis%201%3A1"] {
            XCTAssertFalse(query.matches(address), address)
        }
    }

    /// A book's number in one installation can be another book's in the next.
    func testALocalSourceKeepsItsBook() {
        let link = Link(providerID: "otzaria", reference: "otzaria:v1:1:5", bookID: "ספר א&ב")
        XCTAssertEqual(Link(address: link.address), link)
        XCTAssertTrue(link.query(citations: []).matches(link.address))
        XCTAssertFalse(Link(providerID: "otzaria", reference: "otzaria:v1:1:5", bookID: "אחר").query(citations: []).matches(link.address))
    }

    /// A link in a note can come from anywhere.
    func testMalformedLocalAddressesAreNoSource() {
        for address in ["torah-source:", "torah-source://", "torah-source://otzaria", "torah-source://otzaria/",
                        "torah-source:///otzaria:v1:1:5", "torah-source://otzaria/a/b", "torah-source://otzaria/a%00b",
                        "torah-source://otzaria/a%0Ab", "torah-source://me@otzaria/a", "torah-source://otzaria:80/a",
                        "torah-source://otzaria/a#b", "torah-source://otzaria/" + String(repeating: "a", count: 5_000)] {
            XCTAssertNil(Link(address: address), address)
        }
        XCTAssertNotNil(Link(address: "torah-source://otzaria/otzaria%3Av1%3A1%3A5?book=source.txt"))
    }

    func testADraftIsNamedAfterTheSourceAndStartsWithItsLink() async {
        let document = TorahTextDocument(providerID: "sefaria", requestedRef: "Genesis 1", canonicalRef: "Genesis 1",
            sectionRef: "Genesis 1", hebrewSectionRef: "בראשית א",
            segments: [.init(canonicalRef: "Genesis 1:1", hebrewRef: "בראשית א א", text: "בראשית", ordinal: 0)],
            version: .init(language: "hebrew", versionTitle: "fixture"))
        let library = NotebookTorahLibrary()
        let repository = TorahInspectorRepository(textFetcher: { _, _ in document }, notesFetcher: library.notesFetcher,
                                                  relatedDocumentsFetcher: library.relatedDocumentsFetcher)
        library.connect(repository)
        let segment = TorahInspectorSelection(providerID: "sefaria", canonicalRef: "Genesis 1", preferredSegmentRef: "Genesis 1:1")
        let draft = await library.draft(about: segment)
        XCTAssertEqual(draft.title, "בראשית א א")
        XCTAssertEqual(draft.text, "[בראשית א א](https://www.sefaria.org/Genesis.1.1)\n\n")
        XCTAssertEqual(library.query(for: segment).citations, ["בראשית א א", "Genesis 1:1"])
        // Without the text, by the name the source was opened under.
        let unread = TorahInspectorSelection(providerID: "sefaria", canonicalRef: "Exodus 1",
                                             displayMetadata: .init(english: "Exodus 1", hebrew: "שמות א"))
        XCTAssertEqual(library.query(for: unread).citations, ["שמות א", "Exodus 1"])
        let section = await library.draft(about: .init(providerID: "sefaria", canonicalRef: "Genesis 1"))
        XCTAssertEqual(section.title, "בראשית א")
        do {
            _ = try await repository.notes(for: segment)
            XCTFail("Notes were read with no panel open")
        } catch {
            XCTAssertTrue(error is CancellationError)
        }
    }
}
