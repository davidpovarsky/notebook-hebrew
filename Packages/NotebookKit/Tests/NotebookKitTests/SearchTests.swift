#if os(macOS)
import AppKit
#endif
import PDFKit
import Synchronization
import XCTest
@testable import NotebookKit

/// Search finds every kind of thing (files, folders, headings, words in notes, PDFs and pictures), in the background,
/// and opens a note or PDF where it found the words.
@MainActor
final class SearchTests: XCTestCase {
    private var library: URL!

    override func setUp() async throws {
        library = FileManager.default.temporaryDirectory.appendingPathComponent("notebook-search-\(UUID().uuidString)").standardizedFileURL
        try FileManager.default.createDirectory(at: library, withIntermediateDirectories: true)
    }

    override func tearDown() async throws {
        UserDefaults.standard.removeObject(forKey: "NotebookLibrary")
        try? FileManager.default.removeItem(at: library)
    }

    @discardableResult
    private func write(_ path: String, _ text: String = "", modified: Date? = nil) throws -> URL {
        let url = library.appendingPathComponent(path)
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        try text.write(to: url, atomically: true, encoding: .utf8)
        if let modified { try FileManager.default.setAttributes([.modificationDate: modified], ofItemAtPath: url.path) }
        return url
    }

    private func makeIndex() async throws -> SearchIndex {
        let index = SearchIndex()
        index.rebuild([Location(id: UUID(), name: "Notes", path: library.path, bookmark: nil)])
        try await waitUntil { !index.isBuilding }
        return index
    }

    private func waitUntil(_ condition: () -> Bool) async throws {
        let end = Date().addingTimeInterval(TestRun.patience)
        while !condition(), Date() < end { try await Task.sleep(for: .milliseconds(20)) }
        XCTAssertTrue(condition(), "waited in vain")
    }

    private func search(_ index: SearchIndex, _ text: String) throws -> SearchCorpus.Results {
        try index.currentCorpus().search(XCTUnwrap(SearchCorpus.Query(text)))
    }

    func testWordsAreFoundInAnyOrderTogetherFirst() async throws {
        let start = Date(timeIntervalSince1970: 1_700_000_000)
        try write("Apart.md", "The budget for the trip is in the quarterly plan.\n", modified: start.addingTimeInterval(120))
        try write("Together.md", "Our quarterly budget is done.\n", modified: start)
        try write("One word.md", "Only the budget here.\n", modified: start.addingTimeInterval(240))
        let index = try await makeIndex()
        let results = try search(index, "Quarterly Budget")
        XCTAssertEqual(results.texts.map(\.item.name), ["Together", "Apart"], "the words together first, though older")
        XCTAssertEqual(results.textCount, 2)
        let apart = try XCTUnwrap(results.texts.last)
        XCTAssertEqual(apart.matches.map { String(apart.snippet[$0]) }, ["budget", "quarterly"], "each word marked")
        XCTAssertEqual(try search(index, "budget quarterly").texts.map(\.item.name), ["Apart", "Together"], "in the order typed, together comes first")
    }

    func testFoldersHeadingsAndNamesAreFound() async throws {
        try write("Travel/Kyoto trip.md", "# Kyoto trip\n\n## Packing list\n- passport\n\n```\n# not a heading\n```\n")
        try write("Travel/Kyoto/photo.png")
        try write("Work/Packing boxes.md", "Boxes.\n")
        let index = try await makeIndex()
        var results = try search(index, "kyoto")
        XCTAssertEqual(results.files.map(\.name), ["Kyoto trip"])
        XCTAssertEqual(results.folders.map(\.name), ["Kyoto"])
        XCTAssertTrue(results.headings.isEmpty, "the note's name as its first heading is found as the note")
        results = try search(index, "packing")
        XCTAssertEqual(results.files.map(\.name), ["Packing boxes"])
        XCTAssertEqual(results.headings.map(\.heading.title), ["Packing list"])
        XCTAssertEqual(results.headings.first?.item.name, "Kyoto trip")
        XCTAssertTrue(try search(index, "not a heading").headings.isEmpty, "code blocks have no headings")
        XCTAssertEqual(try search(index, "kytr").files.map(\.name), ["Kyoto trip"], "the letters in order")
        XCTAssertEqual(try search(index, "trip kyoto").files.map(\.name), ["Kyoto trip"], "every word, in any order")
    }

    /// Names are found loosely, as fzf and Spotlight find them: their letters in order, best at the start of words and
    /// together, or with a letter wrong. Good matches are listed with the files; names that only have the letters in
    /// order somewhere come last, below the notes with the words in them, rather than crowding the files (#216).
    func testNamesAreFoundLooselyTheWeakOnesLast() async throws {
        let start = Date(timeIntervalSince1970: 1_700_000_000)
        try write("Travel/Kyoto trip.md", "Five days.\n", modified: start)
        try write("Travel/Getting to the ryokan.md", "By train.\n", modified: start)
        try write("Work/Workout family chapter notes 13.md", "Squats.\n", modified: start.addingTimeInterval(60))
        try write("Work/Summary workout launch 23.md", "Done.\n", modified: start.addingTimeInterval(60))
        try write("Packing.md", "For Kyoto, pack light.\n", modified: start)
        let index = try await makeIndex()

        var results = try search(index, "kyo")
        XCTAssertEqual(results.files.map(\.name), ["Kyoto trip"], "only the name with it in it among the files")
        XCTAssertEqual(results.texts.map(\.item.name), ["Packing"])
        XCTAssertEqual(results.others.map(\.name), ["Workout family chapter notes 13"], "wor-k-out famil-y chapter n-o-tes, last")

        XCTAssertEqual(try search(index, "kytr").files.map(\.name), ["Kyoto trip"], "the starts of its words")
        XCTAssertEqual(try search(index, "gttr").files.map(\.name), ["Getting to the ryokan"])
        XCTAssertEqual(try search(index, "ryokna").files.map(\.name), ["Getting to the ryokan"], "two letters swapped")
        XCTAssertEqual(try search(index, "kyoot trip").files.map(\.name), ["Kyoto trip"], "a word with a letter wrong, the other right")
        results = try search(index, "ryokan")
        XCTAssertEqual(results.files.map(\.name), ["Getting to the ryokan"])
        XCTAssertEqual(results.others.map(\.name), ["Summary workout launch 23"], "summa-ry-, w-o-r-k-out, l-a-u-n-ch")
        XCTAssertTrue(try search(index, "ky").others.isEmpty, "two letters are in order in most names")

        let sections = SearchSection.sections(for: try search(index, "kyo"), query: try XCTUnwrap(SearchCorpus.Query("kyo")))
        XCTAssertEqual(sections.map(\.title), ["Files", "In Notes and PDFs", "Similar Names", nil])
    }

    func testLooseMatchesAreScoredByHowTheLettersAreFound() {
        func quality(_ word: String, _ name: String) -> Double? { FuzzyMatch.quality([word], in: name) }
        XCTAssertEqual(quality("kyoto", "my kyoto trip"), 1, "as it is")
        XCTAssertGreaterThanOrEqual(quality("kytr", "kyoto trip") ?? 0, FuzzyMatch.good)
        XCTAssertGreaterThan(quality("kytr", "kyoto trip") ?? 0, quality("kytr", "sky tree") ?? 0, "at word starts rather than inside")
        XCTAssertLessThan(quality("kyo", "workout family chapter notes 13") ?? 1, FuzzyMatch.good)
        XCTAssertEqual(quality("ryokna", "getting to the ryokan"), FuzzyMatch.oneTypo, "swapped")
        XCTAssertEqual(quality("recieve", "how to receive"), FuzzyMatch.oneTypo)
        XCTAssertEqual(quality("bugdet", "budget 2026"), FuzzyMatch.oneTypo)
        XCTAssertGreaterThanOrEqual(quality("quaterly", "quarterly plan") ?? 0, FuzzyMatch.good, "a letter left out")
        XCTAssertEqual(quality("photosinthesis", "photosynthesis notes"), FuzzyMatch.oneTypo, "a letter changed")
        XCTAssertEqual(quality("photosinthesys", "photosynthesis"), FuzzyMatch.twoTypos, "two in a long word")
        XCTAssertNil(quality("lyoto", "kyoto trip"), "the first letter is right")
        XCTAssertNil(quality("kyp", "kyoto"), "no typos in short words")
        XCTAssertNil(quality("trp", "party"), "the letters in order")
        XCTAssertNotNil(quality("日ノ", "日本語のノート"), "letters of more than one byte")
        // A word of four letters has no typos: three of its first four letters would find too much.
        XCTAssertNil(quality("plan", "place to stay"))
        XCTAssertNil(quality("work", "world cup"))
        XCTAssertNil(quality("test", "tesla"))
        XCTAssertLessThan(quality("note", "nothing to declare") ?? 0, FuzzyMatch.good, "its e deep inside another word")
        XCTAssertGreaterThanOrEqual(quality("gttr", "getting to the ryokan") ?? 0, FuzzyMatch.good, "at the starts of words, however far")
        // Letters skipped inside one word: an abbreviation of it.
        XCTAssertGreaterThanOrEqual(quality("prj", "project plan") ?? 0, FuzzyMatch.good)
        XCTAssertGreaterThanOrEqual(quality("wkly", "weekly review") ?? 0, FuzzyMatch.good)
        XCTAssertGreaterThanOrEqual(quality("bday", "birthday") ?? 0, FuzzyMatch.good)
        XCTAssertGreaterThanOrEqual(quality("grcy", "grocery list") ?? 0, FuzzyMatch.good)
        XCTAssertGreaterThanOrEqual(fuzzyScore("sb", "Show Sidebar") ?? 0, FuzzyMatch.goodScore, "s-ide-b-ar")
    }

    /// Return opens the first result, but not a name only a bit like what was typed: with only those, it makes the
    /// note, as before there were Similar Names. ⌘K's first row and the Mac's highlighted suggestion are that too.
    func testReturnMakesTheNoteWhenOnlySimilarNamesAreFound() async throws {
        try write("Work/Summary workout launch 23.md", "Done.\n")
        let index = try await makeIndex()
        let query = try XCTUnwrap(SearchCorpus.Query("ryokan"))
        var sections = SearchSection.sections(for: try search(index, "ryokan"), query: query)
        XCTAssertEqual(sections.map(\.title), [SearchSection.similarNames, nil], "summa-ry-, w-o-r-k-out, l-a-u-n-ch")
        XCTAssertEqual(SearchSection.firstToOpen(in: sections)?.result, .newNote("ryokan"))
        XCTAssertEqual(SearchSection.highlightingWhatReturnOpens(sections).map(\.title), [nil, SearchSection.similarNames])
        let commands = [PaletteCommand(id: "hidden", title: "Show Hidden Folders", symbol: "eye", section: "") {}]
        XCTAssertNil(CommandPalette.defaultRow(in: CommandPalette.rows(for: "del", commands: commands, results: [
            SearchSection(title: SearchSection.similarNames, items: [SearchItem(result: .file(library.appendingPathComponent("Idea.md")), title: "Idea")]),
            SearchSection(title: nil, items: [SearchItem(result: .newNote("del"), title: "New Note “del”")]),
        ]))?.section, "New Note, not a Similar Name or Similar Command")
        XCTAssertNil(CommandPalette.defaultRow(in: CommandPalette.rows(for: "ryokan", commands: [], results: sections))?.section)

        // With something that has what was typed, that comes first, as before.
        try write("Travel/Getting to the ryokan.md", "By train.\n")
        let again = try await makeIndex()
        sections = SearchSection.sections(for: try search(again, "ryokan"), query: query)
        XCTAssertEqual(SearchSection.firstToOpen(in: sections)?.title, "Getting to the ryokan")
        XCTAssertEqual(SearchSection.highlightingWhatReturnOpens(sections).map(\.title), sections.map(\.title))
    }

    func testLettersAreCountedWithoutSpaces() throws {
        XCTAssertEqual(try XCTUnwrap(SearchCorpus.Query("a b")).letterCount, 2)
        XCTAssertEqual(try XCTUnwrap(SearchCorpus.Query("日本 語")).letterCount, 3)
    }

    /// Letters of more than one byte are whole letters: a typo is a wrong letter, not a wrong byte; a word of four
    /// letters or fewer has none, whatever its bytes; and a letter isn't pieced together from the bytes of others.
    func testLettersOfMoreThanOneByteAreWholeLetters() {
        func quality(_ word: String, _ name: String) -> Double? { FuzzyMatch.quality([SearchIndex.fold(word)], in: SearchIndex.fold(name)) }
        XCTAssertNil(quality("папа", "Мама"), "four letters, and the first one wrong")
        XCTAssertNil(quality("кот", "кит"), "three letters")
        XCTAssertNil(quality("日木", "日本"), "two letters")
        XCTAssertNil(quality("日", "早春"), "日's bytes are in 早 and 春, apart")
        XCTAssertNil(quality("日", "早春の旅"))
        XCTAssertEqual(quality("москва", "Масква фото"), FuzzyMatch.oneTypo, "one letter wrong, of two bytes")
        XCTAssertNil(quality("москва", "Осква"), "о starts with the same byte as м, but is another letter")
    }

    func testOneLetterOfMoreThanOneByteListsNoSimilarNames() async throws {
        try write("Japan/日本.md")
        try write("Japan/早春の旅.md")
        try write("Japan/日記.md")
        let index = try await makeIndex()
        var results = try search(index, "日")
        XCTAssertEqual(Set(results.files.map(\.name)), ["日本", "日記"])
        XCTAssertTrue(results.others.isEmpty)
        results = try search(index, "日木")
        XCTAssertTrue(results.files.isEmpty)
        XCTAssertTrue(results.others.isEmpty, "two letters")
    }

    /// A note listed for the words in it isn't listed again for its name being a bit like them.
    func testASimilarNameListedForItsWordsIsntListedTwice() async throws {
        try write("Work/Workout yoga 2.md", "Kyoto in spring.\n")
        try write("Work/Workout family chapter notes 13.md", "Squats.\n")
        let index = try await makeIndex()
        let results = try search(index, "kyo")
        XCTAssertEqual(results.texts.map(\.item.name), ["Workout yoga 2"])
        XCTAssertEqual(results.others.map(\.name), ["Workout family chapter notes 13"], "wor-k-out y-o-ga is in texts already")
    }

    /// A link typed in a note is looked up on the main thread as it is typed: by what names have in it, which is quick
    /// in any library and what a link should be.
    func testLinkSuggestionsAreExact() async throws {
        try write("Travel/Kyoto trip.md", "Five days.\n")
        let index = try await makeIndex()
        XCTAssertEqual(index.linkSuggestions("kyo", from: nil).first?.title, "Kyoto trip")
        XCTAssertFalse(index.linkSuggestions("kytr", from: nil).contains { $0.title == "Kyoto trip" })
    }

    /// A search no longer wanted stops in the middle of matching names loosely, as the next letter is typed.
    func testLooseMatchingStopsWhenCancelled() throws {
        final class Calls: Sendable { let count = Atomic<Int>(0) }
        let entries = (0..<5000).map { number -> SearchIndex.Entry in
            let name = "Axe box zebra \(number)"
            let url = URL(fileURLWithPath: "/Notes/\(name).md")
            return SearchIndex.Entry(url: url, name: name, kind: .note, place: "Notes", locationID: UUID(), modified: nil, isInCloud: false,
                                     text: nil, folded: nil, foldedName: SearchIndex.fold(name), foldedFileName: SearchIndex.fold(name + ".md"),
                                     path: url.path, folder: "/Notes")
        }
        let corpus = SearchCorpus(version: 0, entries: entries, hidden: [], recognized: [:])
        let query = try XCTUnwrap(SearchCorpus.Query("abz"))
        XCTAssertEqual(corpus.matchNames(query, files: 6, folders: 0, others: 3).files.count, 6, "a-xe b-ox z-ebra")
        // Wanted as the loose matching starts, not once it is under way.
        let calls = Calls()
        let cancelled = corpus.matchNames(query, files: 6, folders: 0, others: 3, isCancelled: { calls.count.add(1, ordering: .relaxed).newValue > 1 })
        XCTAssertTrue(cancelled.files.isEmpty)
        XCTAssertTrue(cancelled.others.isEmpty)
        XCTAssertTrue(corpus.matchNames(query, files: 6, folders: 0, others: 3, loose: false).files.isEmpty, "not loose")
    }

    /// ⌘K lists commands only a bit like what was typed last, after everything search found and before New Note; and
    /// none for two letters, which are in order in most commands.
    func testSimilarCommandsComeLast() {
        let commands = ["Show Hidden Folders", "Delete", "New Note"].map { PaletteCommand(id: $0, title: $0, symbol: "circle", section: "") {} }
        let note = URL(fileURLWithPath: "/Notes/Idea.md"), other = URL(fileURLWithPath: "/Notes/Garden list.md")
        let results = [
            SearchSection(title: "Files", items: [SearchItem(result: .file(note), title: "Idea")]),
            SearchSection(title: "In Notes and PDFs", items: [SearchItem(result: .text(note, words: "del", page: nil), title: "Idea")]),
            SearchSection(title: "Similar Names", items: [SearchItem(result: .file(other), title: "Garden list")]),
            SearchSection(title: nil, items: [SearchItem(result: .newNote("del"), title: "New Note “del”")]),
        ]
        var sections: [String?] = []
        for row in CommandPalette.rows(for: "del", commands: commands, results: results) where sections.last != row.section {
            sections.append(row.section)
        }
        XCTAssertEqual(sections, ["Commands", "Files", "In Notes and PDFs", "Similar Names", "Similar Commands", nil],
                       "Delete first, as it starts with what was typed; sh-o-w hi-d-d-e-n fo-l-ders last")
        XCTAssertFalse(CommandPalette.rows(for: "oe", commands: commands, results: []).contains { $0.section == "Similar Commands" })
    }

    /// A name that is exactly what was typed comes first wherever it is in the corpus, the last one included.
    func testTheLastNameMatchesWhole() throws {
        func entry(_ name: String, modified: TimeInterval) -> SearchIndex.Entry {
            let url = URL(fileURLWithPath: "/Notes/\(name).md")
            return SearchIndex.Entry(url: url, name: name, kind: .note, place: "Notes", locationID: UUID(),
                                     modified: Date(timeIntervalSince1970: modified), isInCloud: false, text: nil, folded: nil,
                                     foldedName: SearchIndex.fold(name), foldedFileName: SearchIndex.fold(name + ".md"),
                                     path: url.path, folder: "/Notes")
        }
        let corpus = SearchCorpus(version: 0, entries: [entry("Plan B", modified: 200), entry("Plan", modified: 100)], hidden: [], recognized: [:])
        let found = corpus.matchNames(try XCTUnwrap(SearchCorpus.Query("plan")), files: 2, folders: 0).files
        XCTAssertEqual(found.map { corpus.items[$0].name }, ["Plan", "Plan B"], "the whole name before a newer one that starts with it")
        let headings = SearchCorpus(version: 0, entries: [{ var note = entry("Trip", modified: 0); note.headings = [.init(level: 2, title: "Plan")]; return note }()],
                                    hidden: [], recognized: [:])
        XCTAssertEqual(headings.search(try XCTUnwrap(SearchCorpus.Query("plan"))).headings.map(\.heading.title), ["Plan"])
    }

    func testHeadingsAreReadWithoutTheirMarkdown() {
        let text = """
        ---
        # comment: not a heading
        tags: [a]
        ---
        # **Plan** for [[Kyoto|the trip]]
        ## Costs ##
        #hashtag
           ### [Booking](https://example.com) `code`
        ~~~
        ## fenced
        ~~~
        ####### seven
        """
        XCTAssertEqual(SearchIndex.headings(in: text), [
            SearchIndex.Heading(level: 1, title: "Plan for the trip"),
            SearchIndex.Heading(level: 2, title: "Costs"),
            SearchIndex.Heading(level: 3, title: "Booking code"),
        ])
    }

    private func entry(_ url: URL, _ kind: FileKind) -> SearchIndex.Entry {
        SearchIndex.Entry(url: url, name: url.lastPathComponent, kind: kind, place: "Notes", locationID: UUID(),
                          modified: nil, isInCloud: false, text: nil, folded: nil, foldedName: "", foldedFileName: "",
                          path: url.path, folder: library.path)
    }

    // Note assets and scans precede loose pictures. A fresh, undecodable picture marks the end of this pass.
    private func consider(_ file: SearchIndex.Entry, with reader: TextRecognizer, in index: SearchIndex) async throws {
        let marker = entry(try write("\(UUID()).png"), .image)
        reader.consider([file.path: file, marker.path: marker])
        try await waitUntil { index.recognized[marker.path] != nil }
    }

    func testUnreadableScanIsNotMarkedAsRead() async throws {
        var scan = entry(try write("scan.pdf", "broken PDF"), .pdf)
        let values = try scan.url.resourceValues(forKeys: [.contentModificationDateKey, .fileSizeKey])
        scan.modified = values.contentModificationDate
        scan.size = values.fileSize
        scan.pagesWithoutText = [0]
        let index = SearchIndex()
        let reader = TextRecognizer(index: index, storeURL: nil)
        reader.start()
        try await consider(scan, with: reader, in: index)
        XCTAssertNil(index.recognized[scan.path])
        XCTAssertEqual(reader.readCount, 1, "only the marker was read")
    }

    private func pdf(_ count: Int, locked: Bool = false) throws -> SearchIndex.Entry {
        let data = try XCTUnwrap(NotebookPaper.document(.lined, size: PaperSize.a4.size))
        let document = try XCTUnwrap(PDFDocument(data: data))
        for page in 1..<count { document.insert(try XCTUnwrap(PDFDocument(data: data)?.page(at: 0)), at: page) }
        let options: [AnyHashable: Any] = locked ? [PDFDocumentWriteOption.userPasswordOption: UUID().uuidString,
                                                   PDFDocumentWriteOption.ownerPasswordOption: UUID().uuidString] : [:]
        let url = library.appendingPathComponent("scan.pdf")
        try XCTUnwrap(document.dataRepresentation(options: options)).write(to: url, options: .atomic)
        let date = Date(timeIntervalSince1970: 1_700_000_000)
        try FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: url.path)
        var scan = entry(url, .pdf)
        scan.modified = date
        scan.size = try url.resourceValues(forKeys: [.fileSizeKey]).fileSize
        scan.pagesWithoutText = Array(0..<count)
        return scan
    }

    func testLockedScanIsDeferred() async throws {
        let scan = try pdf(1, locked: true)
        XCTAssertTrue(try XCTUnwrap(PDFDocument(url: scan.url)).isLocked)
        let index = SearchIndex()
        let reader = TextRecognizer(index: index, storeURL: nil)
        reader.start()
        try await consider(scan, with: reader, in: index)
        XCTAssertNil(index.recognized[scan.path])
        XCTAssertEqual(reader.readCount, 1)
    }

    func testPDFPageListChangesWithSizeAlone() async throws {
        for count in [2, 1] {
            let scan = try pdf(count)
            let index = try await makeIndex()
            try await waitUntil { !index.isReadingPDFs }
            XCTAssertEqual(index.byPathSnapshot[scan.path]?.pagesWithoutText, scan.pagesWithoutText)
        }
    }

    private func cache(_ rows: [String: [Any]]) throws -> URL {
        let url = library.appendingPathComponent("cache.plist")
        try PropertyListSerialization.data(fromPropertyList: rows, format: .binary, options: 0).write(to: url)
        return url
    }

    func testOldEmptyAndNonemptyReadingsAreReused() async throws {
        var note = entry(try write("Trip.md"), .note)
        note.assets = ["blank.png", "ticket.png"]
        var rows: [String: [Any]] = [:]
        for (asset, text) in zip(note.assets, ["", "Kyoto"]) {
            let url = try write(".assets/" + asset, "image")
            let values = try url.resourceValues(forKeys: [.contentModificationDateKey, .fileSizeKey])
            rows[url.path] = [try XCTUnwrap(values.contentModificationDate).timeIntervalSinceReferenceDate,
                              try XCTUnwrap(values.fileSize), text, false]
        }
        let index = SearchIndex()
        let reader = TextRecognizer(index: index, storeURL: try cache(rows))
        reader.start()
        try await consider(note, with: reader, in: index)
        for (key, row) in rows { XCTAssertEqual(index.recognized[key]?.text, row[2] as? String) }
        XCTAssertEqual(reader.readCount, 1, "only the marker was read")
    }

    private final class RecognitionCalls: Sendable {
        private let start = ContinuousClock.now
        private let seconds = Atomic<Int>(0)
        var now: ContinuousClock.Instant { start.advanced(by: .seconds(seconds.load(ordering: .relaxed))) }
        func advance(_ time: Int) { _ = seconds.wrappingAdd(time, ordering: .relaxed) }
        private let count = Atomic<Int>(0)
        var total: Int { count.load(ordering: .relaxed) }
        func next() -> Int { count.wrappingAdd(1, ordering: .relaxed).newValue }
    }

    private func noteWithScan() throws -> (SearchIndex.Entry, URL) {
        let url = try write(".assets/page.png")
        try XCTUnwrap(DrawingFile(size: CGSize(width: 100, height: 100)).pictureData()).write(to: url)
        var note = entry(try write("Trip.md", "![](.assets/page.png)"), .note)
        note.assets = ["page.png"]
        return (note, url)
    }

    func testScanImportRetriesOnLaterConsiderationAndSearchFindsTheNote() async throws {
        let (note, url) = try noteWithScan()
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            if calls.next() == 1 { throw CancellationError() }
            return "nozomi"
        })
        reader.start()
        try await consider(note, with: reader, in: index)
        XCTAssertEqual(calls.total, 1)
        XCTAssertNil(index.recognized[url.path])
        calls.advance(59)
        let marker = entry(try write("marker.png"), .image)
        reader.consider([note.path: note, marker.path: marker])
        calls.advance(1) // The worker will see 60 seconds, but the request arrived at 59.
        try await waitUntil { index.recognized[marker.path] != nil }
        XCTAssertEqual(calls.total, 1)
        try await consider(note, with: reader, in: index)
        let corpus = SearchCorpus(version: 0, entries: [note], hidden: [], recognized: index.recognized)
        XCTAssertEqual(corpus.search(try XCTUnwrap(SearchCorpus.Query("nozomi"))).pictures.first?.item.url, note.url)
        try await consider(note, with: reader, in: index)
        XCTAssertEqual(calls.total, 2)
    }

    func testTwoAttemptsPerVersionKeepEarlierText() async throws {
        let (note, url) = try noteWithScan()
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            if calls.next() == 1 { return "earlier" }
            throw CancellationError()
        })
        reader.start()
        try await consider(note, with: reader, in: index)
        for version in 1...2 {
            try FileManager.default.setAttributes([.modificationDate: Date(timeIntervalSince1970: Double(version) * 1000)], ofItemAtPath: url.path)
            for _ in 0..<5 {
                try await consider(note, with: reader, in: index)
                calls.advance(60)
            }
            XCTAssertEqual(calls.total, 1 + 2 * version)
            XCTAssertEqual(index.recognized[url.path]?.text, "earlier")
            reader.stop()
            reader.start()
            try await consider(note, with: reader, in: index)
            XCTAssertEqual(calls.total, 1 + 2 * version)
        }
    }

    func testStaleScanDoesNotSpendATryOnTheShorterPDF() async throws {
        let stale = try pdf(2)
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            if calls.next() == 1 { throw CancellationError() }
            return "short"
        })
        reader.start()
        let marker = entry(try write("marker.png"), .image)
        reader.consider([stale.path: stale, marker.path: marker])
        // Replace before yielding the main actor to the worker.
        var current = try pdf(1)
        XCTAssertNotEqual(stale.size, current.size)
        try await waitUntil { index.recognized[marker.path] != nil }
        current.modified = current.modified?.addingTimeInterval(-1)
        try await consider(current, with: reader, in: index)
        XCTAssertEqual(calls.total, 0)
        XCTAssertNil(index.recognized[stale.path])
        current.modified = stale.modified
        current.pagesWithoutText = [0, 1, 60]
        try await consider(current, with: reader, in: index)
        XCTAssertEqual(calls.total, 1)
        calls.advance(60)
        try await consider(current, with: reader, in: index)
        XCTAssertEqual(index.recognized[current.path]?.text, "short")
    }

    func testSizeChangeDiscardsFinishedPagesAndCooldown() async throws {
        let first = try pdf(2)
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, readImage: { _ in
            if calls.next() == 2 { throw CancellationError() }
            return "page \(calls.total)"
        })
        reader.start()
        try await consider(first, with: reader, in: index)
        let shorter = try pdf(1)
        try await consider(shorter, with: reader, in: index)
        XCTAssertEqual(index.recognized[first.path]?.text, "page 3")
    }

    func testPictureReplacedDuringRecognitionDoesNotSpendATry() async throws {
        let (note, url) = try noteWithScan()
        let index = SearchIndex(), calls = RecognitionCalls()
        let date = Date(timeIntervalSince1970: 1_700_000_000)
        try FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: url.path)
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            switch calls.next() {
            case 1:
                try FileManager.default.setAttributes([.modificationDate: date.addingTimeInterval(1)], ofItemAtPath: url.path)
                return "stale"
            case 2: throw CancellationError()
            default: return "current"
            }
        })
        reader.start()
        try await consider(note, with: reader, in: index)
        XCTAssertNil(index.recognized[url.path])
        try FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: url.path)
        try await consider(note, with: reader, in: index)
        calls.advance(60)
        try await consider(note, with: reader, in: index)
        XCTAssertEqual(index.recognized[url.path]?.text, "current")
    }

    func testStoppingTwoStartedScansExhaustsTheVersion() async throws {
        let scan = try pdf(2)
        let index = SearchIndex(), calls = RecognitionCalls()
        let gate = DispatchSemaphore(value: 0)
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            if calls.next() <= 2 { _ = gate.wait(timeout: .now() + TestRun.patience) }
            return "interrupted"
        })
        reader.start()
        for attempt in 1...2 {
            reader.consider([scan.path: scan])
            try await waitUntil { calls.total == attempt }
            reader.stop()
            reader.start()
            gate.signal()
            let marker = entry(try write("pass-\(attempt).png"), .image)
            reader.consider([marker.path: marker])
            try await waitUntil { index.recognized[marker.path] != nil }
            calls.advance(60)
        }
        try await consider(scan, with: reader, in: index)
        XCTAssertEqual(calls.total, 2)
        XCTAssertNil(index.recognized[scan.path])
    }

    func testRestoringAnExhaustedVersionDoesNotShowItsReplacement() async throws {
        let (note, url) = try noteWithScan()
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, readImage: { _ in
            calls.next().isMultiple(of: 2) ? "replacement" : "original"
        })
        reader.start()
        for seconds in [1000, 2000, 1000, 2000, 1000] {
            let date = Date(timeIntervalSince1970: Double(seconds))
            try FileManager.default.setAttributes([.modificationDate: date], ofItemAtPath: url.path)
            try await consider(note, with: reader, in: index)
        }
        XCTAssertEqual(calls.total, 4)
        XCTAssertNotEqual(index.recognized[url.path]?.text, "replacement")
    }

    func testStopBetweenPagesDiscardsTheCancelledRead() async throws {
        let scan = try pdf(2)
        let index = SearchIndex(), calls = RecognitionCalls()
        let gate = DispatchSemaphore(value: 0)
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            let call = calls.next()
            if call == 1 { _ = gate.wait(timeout: .now() + TestRun.patience) }
            return "page \(call)"
        })
        reader.start()
        reader.consider([scan.path: scan])
        try await waitUntil { calls.total == 1 }
        reader.stop()
        reader.start()
        gate.signal()
        try await consider(scan, with: reader, in: index)
        XCTAssertEqual(calls.total, 1)
        XCTAssertNil(index.recognized[scan.path])
        calls.advance(60)
        try await consider(scan, with: reader, in: index)
        XCTAssertEqual(index.recognized[scan.path]?.text, "page 2\u{0C}page 3")
        XCTAssertEqual(calls.total, 3)
    }

    func testPartialScanReplacesBlankAndRetriesOnlyMissingPages() async throws {
        let scan = try pdf(3)
        let store = try cache([scan.path: [0.0, 123, "old\u{0C}Paris\u{0C}earlier\u{0C}deleted", false]])
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: store, now: { calls.now }, readImage: { _ in
            switch calls.next() {
            case 1: return ""
            case 2: return "Oslo"
            case 3: throw CancellationError()
            default: return "trail"
            }
        })
        reader.start()
        try await consider(scan, with: reader, in: index)
        XCTAssertEqual(index.recognized[scan.path]?.text, "\u{0C}Oslo\u{0C}earlier")
        let corpus = SearchCorpus(version: 0, entries: [scan], hidden: [], recognized: index.recognized)
        XCTAssertEqual(corpus.search(try XCTUnwrap(SearchCorpus.Query("Oslo"))).pictures.first?.page, 2)
        calls.advance(59)
        try await consider(scan, with: reader, in: index)
        XCTAssertEqual(calls.total, 3)
        calls.advance(1)
        try await consider(scan, with: reader, in: index)
        XCTAssertEqual(index.recognized[scan.path]?.text, "\u{0C}Oslo\u{0C}trail")
        XCTAssertEqual(calls.total, 4)
        try await waitUntil { self.savedSize(store, scan.path) == scan.size }
    }

    private func savedSize(_ url: URL, _ path: String) -> Int? {
        guard let bytes = try? Data(contentsOf: url),
              let list = try? PropertyListSerialization.propertyList(from: bytes, format: nil) as? [String: [Any]],
              let record = list[path], record.count == 4 else { return nil }
        return record[1] as? Int
    }

    func testReloadRetriesOnlyFailedAndBlankPages() async throws {
        let scan = try pdf(3)
        let index = SearchIndex(), calls = RecognitionCalls()
        let store = library.appendingPathComponent("cache.plist")
        let reader = TextRecognizer(index: index, storeURL: store, readImage: { _ in
            switch calls.next() {
            case 1: return "kept"
            case 2: return ""
            default: throw CancellationError()
            }
        })
        reader.start()
        try await consider(scan, with: reader, in: index)
        try await waitUntil { self.savedSize(store, scan.path) == -1 }
        reader.stop()
        let next = TextRecognizer(index: index, storeURL: store, readImage: { _ in "page \(calls.next())" })
        next.start()
        try await consider(scan, with: next, in: index)
        XCTAssertEqual(index.recognized[scan.path]?.text, "kept\u{0C}page 4\u{0C}page 5")
        XCTAssertEqual(calls.total, 5)
        try await waitUntil { self.savedSize(store, scan.path) == scan.size }
    }

    func testNilHandwritingUsesThePictureAndRetriesVisionFailure() async throws {
        let (note, url) = try noteWithScan()
        XCTAssertTrue(DrawingFile(size: CGSize(width: 100, height: 100)).writeStrokes(picture: url))
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, now: { calls.now }, readImage: { _ in
            if calls.next() == 1 { throw CancellationError() }
            return "ink"
        }, readStrokes: { _ in nil })
        reader.start()
        try await consider(note, with: reader, in: index)
        XCTAssertNil(index.recognized[url.path])
        calls.advance(60)
        try await consider(note, with: reader, in: index)
        XCTAssertEqual(index.recognized[url.path]?.text, "ink")
        XCTAssertEqual(index.recognized[url.path]?.isHandwriting, true)
    }

    /// PDFKit opens and draws the page in the same call that hands it to `readImage`, so where that runs is where all of it runs.
    func testReadingStaysOffTheMainThreadAtLowPriority() async throws {
        final class Seen: Sendable { let runs = Mutex<[(isMain: Bool, priority: TaskPriority)]>([]) }
        let scan = try pdf(1)
        let index = SearchIndex(), seen = Seen()
        let reader = TextRecognizer(index: index, storeURL: nil, readImage: { _ in
            seen.runs.withLock { $0.append((Thread.isMainThread, Task.currentPriority)) }
            return "nozomi"
        })
        // Turned off with a file on its way, so that turning it on again is what starts the reading.
        reader.start()
        reader.consider([scan.path: scan])
        reader.stop()
        try await waitUntil { reader.status.contains("loaded=true queued=1 reading=false") }
        await Task(priority: .high) { reader.start() }.value
        try await waitUntil { index.recognized[scan.path] != nil }
        let runs = seen.runs.withLock { $0 }
        XCTAssertEqual(runs.count, 1)
        for run in runs {
            XCTAssertFalse(run.isMain)
            XCTAssertLessThanOrEqual(run.priority, .utility)
        }
    }

    func testTinyUndecodableAndTextlessPicturesAreDone() async throws {
        let (original, url) = try noteWithScan()
        var note = original
        let tiny = try write(".assets/tiny.png")
        try XCTUnwrap(DrawingFile(size: CGSize(width: 10, height: 10)).pictureData()).write(to: tiny)
        let broken = try write(".assets/broken.png", "broken")
        note.assets += ["tiny.png", "broken.png"]
        let index = SearchIndex(), calls = RecognitionCalls()
        let reader = TextRecognizer(index: index, storeURL: nil, readImage: { _ in _ = calls.next(); return "" })
        reader.start()
        for _ in 0..<3 { try await consider(note, with: reader, in: index) }
        for file in [url, tiny, broken] { XCTAssertEqual(index.recognized[file.path]?.text, "") }
        XCTAssertEqual(calls.total, 1)
        XCTAssertEqual(reader.readCount, 6, "three pictures and three markers")
    }

    func testTextReadInPicturesIsFoundAsTheNotesThatShowThem() async throws {
        let note = try write("Trip/Kyoto.md", "Tickets:\n\n![](.assets/ticket%201.png)\n\n![Drawing](.assets/Sketch.png)\n")
        let index = try await makeIndex()
        let folder = note.deletingLastPathComponent().path
        index.recognized = [
            folder + "/.assets/ticket 1.png": PictureText("SHINKANSEN NOZOMI 225\nKyoto 14:09", isHandwriting: false),
            folder + "/.assets/Sketch.png": PictureText("ryokan by the river", isHandwriting: true),
        ]
        var results = try search(index, "nozomi")
        XCTAssertEqual(results.pictures.map(\.item.name), ["Kyoto"])
        XCTAssertEqual(results.pictures.first?.source, .picture(asset: "ticket 1.png"))
        XCTAssertEqual(results.pictures.first?.snippet, "SHINKANSEN NOZOMI 225")
        results = try search(index, "river")
        XCTAssertEqual(results.pictures.first?.source, .drawing(asset: "Sketch.png"))
        XCTAssertTrue(results.texts.isEmpty, "not in the note's own text")
    }

    func testAPDFsHitSaysItsPage() throws {
        let text = "Cover page\u{0C}Contents\nFlights\u{0C}Return flight on Sunday, seat 32A"
        let snippet = SearchCorpus.snippet(of: text, try XCTUnwrap(SearchCorpus.Query("seat 32a")))
        XCTAssertEqual(snippet.page, 3)
        XCTAssertEqual(snippet.text, "Return flight on Sunday, seat 32A")
        XCTAssertEqual(snippet.matches.map { String(snippet.text[$0]) }, ["seat 32A"])
    }

    /// A search for what was typed before never shows over a newer one, however long it takes.
    func testOnlyTheLastSearchShows() async throws {
        for number in 0..<300 { try write("Notes/Note \(number).md", "about the moon and the sea, number n\(number)z\n") }
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        let workspace = Workspace()
        workspace.start()
        try await waitUntil { !workspace.index.isBuilding && workspace.index.corpus.items.count > 300 }
        let session = SearchSession(workspace: workspace)
        var shown: [String] = []
        session.onResults = { sections in shown.append(sections.first?.items.first?.title ?? "") }
        for typed in ["m", "mo", "moo", "moon", "moon n", "moon n7", "moon n7z"] { session.update(typed) }
        try await waitUntil { !session.isSearching }
        XCTAssertEqual(session.query, "moon n7z")
        XCTAssertEqual(session.sections.first { $0.title == "In Notes and PDFs" }?.items.first?.title, "Note 7")
        XCTAssertLessThanOrEqual(shown.count, 2, "the searches before were dropped: \(shown)")
    }

    #if os(macOS)
    func testANoteOpensAtTheWordsAndHeadingsSearchFound() async throws {
        let lines = (1...80).map { "Line \($0) of the note." }.joined(separator: "\n")
        let url = try write("Long.md", "\(lines)\n## Return flight\nSeat 32A, window.\n\(lines)\n")
        UserDefaults.standard.set(library.path, forKey: "NotebookLibrary")
        let workspace = Workspace()
        workspace.start()
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 800, height: 600), styleMask: [.titled], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        defer { window.orderOut(nil) }
        workspace.editor.scrollView.frame = NSRect(x: 0, y: 0, width: 800, height: 600)
        window.contentView = workspace.editor.scrollView
        workspace.open(.text(url, words: "window seat", page: nil))
        try await waitUntil { workspace.note?.isLoaded == true }
        let text = workspace.editor.text as NSString
        XCTAssertEqual(workspace.editor.textView.selectedRange(), text.range(of: "window"), "the longest word, as they aren't together")
        XCTAssertGreaterThan(workspace.editor.scrollView.contentView.bounds.minY, 300, "scrolled down to it")
        workspace.open(.heading(url, title: "Return flight"))
        let heading = text.range(of: "## Return flight")
        XCTAssertEqual(workspace.editor.textView.selectedRange(), NSRange(location: heading.upperBound, length: 0))
    }
    #endif

    /// ⌘K's commands are found by a few letters, or by other words for them.
    func testCommandsAreFoundLoosely() {
        XCTAssertNotNil(fuzzyScore("nf", "New Folder"))
        XCTAssertNil(fuzzyScore("fn", "New Folder"))
        XCTAssertGreaterThan(fuzzyScore("new", "New Note") ?? 0, fuzzyScore("new", "Show Only Notes, Not Files") ?? 0)
        XCTAssertGreaterThanOrEqual(fuzzyScore("seting", "Settings") ?? 0, FuzzyMatch.goodScore, "a letter left out")
        XCTAssertLessThan(fuzzyScore("del", "Show Hidden Folders") ?? 0, FuzzyMatch.goodScore, "only a bit like it, so last")
        let command = PaletteCommand(id: "trash", title: "Move to Trash", symbol: "trash", section: "", keywords: ["delete"]) {}
        XCTAssertNotNil(command.score("dele"))
    }
}
