#if os(macOS)
import AppKit
import SystemConfiguration
#else
import UIKit
#endif
import Synchronization
import CryptoKit
#if DEBUG
import Darwin
#endif

/// An open note: its text, saved shortly after you stop typing, and kept in step with the file when something else
/// (iCloud, another app, the same note in another window) changes it. A note that is on this device in full is read at
/// once; one still in iCloud is read in the background, and until its text is in, nothing is taken in or saved, so
/// nothing is written over.
///
/// Saving, reading the file again after a change made elsewhere and settling a conflict happen off the main thread, one
/// at a time, so the window never waits for the disk or for iCloud. A note left while it is still writing is kept until
/// it is done, and quitting, the Trash, renames and moves wait for it. A write that fails is tried again a little later;
/// a note left that still can't be written keeps what was typed in Notebook's own folder (`UnsavedNotes`), and the app
/// says so. Out of sight on iPhone and iPad, where Notebook may be ended, it is kept there at once, open or not.
@MainActor
@Observable
public final class NoteDocument: NSObject, NSFilePresenter {
    public private(set) var url: URL {
        didSet { presentedURL.withLock { $0 = url } }
    }
    /// The address for the file coordinator, which asks for it from other threads.
    @ObservationIgnored private let presentedURL: Mutex<URL>
    /// The note's text, with what was typed in its editor since it was last taken from there (`typed(in:)`).
    public private(set) var text: String {
        get {
            takeTyped()
            return taken
        }
        set { taken = newValue }
    }
    /// The text as last taken from the editor, or read from the file. Nothing on screen shows it, so it isn't observed:
    /// setting an observed text compares the whole of it with what it was.
    @ObservationIgnored private var taken: String
    @ObservationIgnored private(set) var savedText: String
    // A separate iCloud version can coexist with the unchanged file, including a Latin-1 base.
    @ObservationIgnored private(set) var savedBytes: Data?
    /// The editor this note was last typed in, and which of the notes it showed was this one (its `loadCount`): what
    /// is typed there is taken from it only when the note needs its text, not with every key (`typed(in:)`).
    @ObservationIgnored private weak var typingEditor: EditorController?
    @ObservationIgnored private var typingLoad = 0
    /// Typed in the editor since the text was last taken from it.
    @ObservationIgnored private var isTypedAhead = false
    /// How often the whole text was taken from the editor: as it is saved, compared or kept, not as you type.
    @ObservationIgnored private(set) var timesTaken = 0
    /// The length of `openedText` in UTF-16, which the editor's length is held against as you type.
    @ObservationIgnored private var openedLength = 0
    /// Made with ⌘N and not given a title yet; thrown away if left without text too, even text typed and taken out again.
    var isNew = false
    public private(set) var modified: Date?
    /// Why the text isn't there yet; nil once it is.
    public private(set) var pending: Pending?
    /// The file changed elsewhere while there were unsaved edits here (or iCloud has another version).
    var conflict: Conflict? {
        didSet {
            #if DEBUG
            traceQuestion("conflict \(Self.sample(oldValue?.bytes)) -> \(Self.sample(conflict?.bytes))")
            traceScreenState()
            if conflict == nil {
                // Sample even if the alert task never runs again. Leave the note alone.
                DispatchQueue.main.asyncAfter(deadline: .now() + 4) { [weak self] in
                    self?.traceState("after clear")
                }
            }
            #endif
            guard conflict != nil else { return }
            // Every version is a question of its own: one that comes before the screen catches up mustn't look like the last.
            conflictRevision &+= 1
            if Self.mayBeEnded { keepIfNotWritten() }
        }
    }
    // A read can finish between the answer and its write. Keep both inputs until the write wins.
    private typealias Decision = (other: Conflict, local: Data, answer: Resolution)
    @ObservationIgnored private var decision: Decision? {
        didSet {
            #if DEBUG
            traceQuestion("decision \(Self.choice(oldValue)) -> \(Self.choice(decision))")
            #endif
        }
    }
    @ObservationIgnored private var preservation = Preservation() {
        didSet {
            #if DEBUG
            traceQuestion("preservation \(Self.plan(preservation))")
            #endif
        }
    }
    var hasChoice: Bool { conflict != nil || decision != nil || preservation.goal != nil }
    @ObservationIgnored private var versionQuery = 0 {
        didSet {
            #if DEBUG
            if oldValue != versionQuery { traceQuestion("versionQuery=\(versionQuery)") }
            #endif
        }
    }
    #if DEBUG
    // One append per line, including the alert trace. Workers mustn't seek over each other.
    private nonisolated static let traceFD = Darwin.open("/tmp/stage5-question-trace.txt", O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0o600)
    nonisolated static func appendQuestionTrace(_ line: String) {
        let bytes = Data("\(Date().timeIntervalSince1970) \(line)\n".utf8)
        _ = bytes.withUnsafeBytes { Darwin.write(traceFD, $0.baseAddress!, $0.count) }
    }

    nonisolated static func sample(_ data: Data?) -> String {
        guard let data else { return "nil" }
        let first = String(decoding: data.prefix(80), as: UTF8.self).prefix { !$0.isNewline }
        let fixture = !first.isEmpty && ["VERSION ", "BETWEEN ", "SECOND VERSION ", "TYPED ", "First line"].contains { first.hasPrefix($0) || $0.hasPrefix(first) }
        return "[\(data.count)B \(fixture ? String(first) : data.isEmpty ? "empty" : "other")]"
    }

    private nonisolated static func choice(_ value: Decision?) -> String {
        guard let value else { return "nil" }
        return "\(value.answer) approved=\(sample(value.other.bytes)) local=\(sample(value.local))"
    }

    private nonisolated static func plan(_ value: Preservation) -> String {
        let goal: String
        switch value.goal {
        case .save: goal = "save"
        case .close: goal = "close"
        case .question(let a, let b): goal = "question \(sample(a.bytes)) -> \(sample(b.bytes))"
        case nil: goal = "nil"
        }
        return "goal=\(goal) requested=\(value.requested) owed=\(value.owed.map { sample($0.bytes) })"
    }

    private func traceScreenState() {
        let folder = url.deletingLastPathComponent().lastPathComponent
        guard folder.hasPrefix("ConflictScreen-"), url.lastPathComponent == "Test.md" else { return }
        traceQuestion("screen \(folder) pending=\(conflict == nil ? 0 : 1)")
    }

    nonisolated func traceQuestion(_ line: String) {
        Self.appendQuestionTrace("doc \(ObjectIdentifier(self)) \(line)")
    }

    func traceState(_ event: String) {
        // Avoid text, which drains pending editor input.
        traceQuestion("\(event) conflict=\(Self.sample(conflict?.bytes)) rev=\(conflictRevision) decision=\(Self.choice(decision)) " +
                      "\(Self.plan(preservation)) busy=\(isWorking) read=\(wantsRead) save=\(wantsSave) delete=\(wantsDeletionCheck) " +
                      "closed=\(isClosed) moves=\(moves) query=\(versionQuery) base=\(Self.sample(savedBytes))")
    }

    private nonisolated static func resultLine(_ outcome: Outcome) -> String {
        switch outcome {
        case .written(_, let data, _): return "written \(sample(data))"
        case .changed(let data, _): return "changed \(sample(data))"
        case .read(let data, _): return "read \(sample(data))"
        case .replaced(let data, _, _): return "replaced \(sample(data))"
        case .deleted: return "deleted"
        case .unreadable: return "unreadable"
        case .preserved(let result, let disk, _): return "preserved \(plan(result)) disk=\(sample(disk))"
        case .notWritten(let error, let copying): return "notWritten copying=\(copying) \(error ?? "-")"
        case .keptUnsaved(let text, let file, _): return "keptUnsaved ok=\(file != nil) \(sample(Data(text.utf8)))"
        case .thrownAway: return "thrownAway"
        case .failed: return "failed"
        }
    }

    @MainActor final class ConflictGates {
        var answeredRevision: Int?
        var read: ((Data, @escaping (Bool) -> Void) -> Void)?
        var retry: ((@escaping () -> Void) -> Void)?
        var protect: (((Conflict) -> Void) -> Void)?
        nonisolated let copy = Mutex<(@Sendable (Data) -> Bool)?>(nil)
    }
    @ObservationIgnored let gates = ConflictGates()
    #endif
    /// Called when the file changed on disk and the new text was taken in.
    @ObservationIgnored var onExternalChange: ((String) -> Void)?
    /// Pending original renderer fields keep an external source in the existing conflict until the user resolves it.
    @ObservationIgnored var hasPendingEmbeddedInput: (() -> Bool)?
    @ObservationIgnored var onMove: ((URL) -> Void)?
    @ObservationIgnored var onDelete: (() -> Void)?
    /// Called when the text came in, read in the background.
    @ObservationIgnored var onLoad: ((String) -> Void)?
    /// Called after the text was written to the file, also once the note was left.
    @ObservationIgnored var onSave: (() -> Void)?
    /// Where earlier versions of the note are kept, as you write (`keepCopy`).
    @ObservationIgnored let history: NoteHistory?
    /// The text when the note was opened: File › Revert To › Last Opened.
    public private(set) var openedText: String?
    /// The text is no longer what it was when the note was opened. Set only when that changes, so the menu that asks
    /// isn't made again with every letter typed.
    public private(set) var isChangedSinceOpening = false

    @ObservationIgnored private var saveTimer: Timer?
    static let saveDelay: TimeInterval = 0.6
    /// The read in the background, to call off when the note is closed first.
    @ObservationIgnored private var reader: NSFileCoordinator?
    @ObservationIgnored private var reads = 0
    @ObservationIgnored private var changedWhileReading = false
    @ObservationIgnored private(set) var isClosed = false
    /// Notebook is renaming or moving the file (or its folder) off the main thread: saving waits until it is done, as a
    /// save meanwhile would write the note again where it was.
    @ObservationIgnored private var moves = 0
    /// Copies of the text are kept at most this often while you write: every ten minutes.
    @ObservationIgnored var copyInterval: TimeInterval = 600
    @ObservationIgnored private var lastCopy: Date?
    /// The text was changed here since the last copy: typed, or merged with a change from elsewhere.
    @ObservationIgnored private var changedSinceCopy = false
    @ObservationIgnored private var hasBeenTypedIn = false
    /// Copies asked for while the file is being renamed or moved, kept under its new name once that is done.
    @ObservationIgnored private var heldCopies: [(text: String, date: Date)] = []
    /// A save, a read of what changed elsewhere, or a conflict being settled, under way off the main thread. One at a
    /// time: what is asked for meanwhile (`wantsSave`, `wantsRead`, `preservation`) comes after it, and so does whatever
    /// waits for the note to be written (`whenIdle`).
    @ObservationIgnored private var isWorking = false
    @ObservationIgnored private var wantsSave = false {
        didSet {
            #if DEBUG
            if oldValue != wantsSave { traceQuestion("wantsSave=\(wantsSave)") }
            #endif
        }
    }
    @ObservationIgnored private var wantsRead = false {
        didSet {
            #if DEBUG
            if oldValue != wantsRead { traceQuestion("wantsRead=\(wantsRead)") }
            #endif
        }
    }
    @ObservationIgnored private var wantsDeletionCheck = false {
        didSet {
            #if DEBUG
            if oldValue != wantsDeletionCheck { traceQuestion("wantsDeletionCheck=\(wantsDeletionCheck)") }
            #endif
        }
    }
    @ObservationIgnored private var whenIdle: [() -> Void] = []
    /// The file was deleted or put in the Trash, or is about to be replaced and it isn't known yet which: nothing is
    /// written there. Read off the main thread, where it is written.
    @ObservationIgnored private let isDeleted = Mutex(false)
    /// Where the file was when it was said to be deleted: what `checkDeletion` looks at.
    @ObservationIgnored private var noticedAt: URL?
    /// Where the file was before it went (into the Trash, say), for a copy kept after that.
    @ObservationIgnored private var deletedFrom: URL?
    @ObservationIgnored private var isPresenting = true
    /// Writes that failed one after another (a full disk, a disk taken out, a folder Notebook may no longer write to),
    /// and why the last one did, as the system says it, when it did. Each is tried again a little later (`retryDelays`);
    /// once the note was left and that didn't help either, what was typed is kept in Notebook's own folder
    /// (`keepUnsaved`).
    @ObservationIgnored private(set) var failedWrites = 0
    @ObservationIgnored private var whyNotWritten: String?
    /// What failed was the copy that keeps both next to the note (`keepBoth`), not the note itself.
    @ObservationIgnored private var failedCopying = false
    @ObservationIgnored private var retryTimer: Timer?
    @ObservationIgnored private var wantsToKeepUnsaved = false
    /// How long after the first failed write it is tried again, and after the second.
    static var retryDelays: [TimeInterval] = [1, 3]
    /// Left, not written, and not kept in Notebook's folder either: held, and quitting with it, until you say what to do
    /// (`UnsavedNote`).
    @ObservationIgnored private var isAskingAboutUnsaved = false
    /// The note in Notebook's folder that keeps what was typed while the note may still be written, as Notebook may be
    /// ended (`mayBeEnded`): written over as what was typed changes, and thrown away once the note is written after all.
    @ObservationIgnored private var keptCopy: UnsavedNotes.Copy?
    /// Told about a note left whose text couldn't be written, kept in Notebook's folder or not: the app says so. Also
    /// about a copy kept while the note may still be written (`UnsavedNote.mayStillBeWritten`), for the next launch.
    static var onUnsaved: ((UnsavedNote) -> Void)?
    /// Told that such a copy is no longer the note's: thrown away again, its note written after all (or typed back to
    /// what was), or changed in Notebook's folder since, so that what was typed went into another. Nothing to say about
    /// it.
    static var onCopyLetGo: ((URL) -> Void)?
    /// Notebook is out of sight on iPhone and iPad (in the background, or behind the app switcher): iOS may end it once
    /// it is suspended, or you may swipe it away, before trying again is over. A note that can't be written meanwhile,
    /// open or not, keeps what was typed in Notebook's folder at once, and so does one that couldn't as it went.
    static var mayBeEnded = false {
        didSet {
            guard mayBeEnded, !oldValue else { return }
            for document in all.allObjects where !document.isClosed || writing.contains(document) { document.keepIfNotWritten() }
        }
    }

    static func keepConflictedDrafts() {
        for note in all.allObjects where !note.isClosed && note.hasChoice { note.keepIfNotWritten() }
    }

    /// Where notes are read and written. The coordinated reads and writes wait for iCloud without holding a thread.
    private nonisolated static let fileQueue: OperationQueue = {
        let queue = OperationQueue()
        queue.name = "Notebook notes"
        queue.qualityOfService = .userInitiated
        return queue
    }()

    public enum Pending: Equatable, Sendable {
        /// Being read in the background (the debug delay, after it couldn't be read, or while it is being written).
        case reading
        /// Coming down from iCloud: the file isn't on this device yet, or iCloud has a newer version of it.
        case downloading
        /// It couldn't be read. It is tried again when the file changes.
        case unreadable
    }

    public var isLoaded: Bool { pending == nil }

    struct Conflict: Equatable {
        var otherText: String
        var bytes: Data
        var separateVersion = false
        var source: String
        var date: Date?

        func matches(_ disk: Data, base: Data?) -> Bool {
            disk == bytes || (separateVersion && disk == base)
        }
    }

    init(url: URL, history: NoteHistory? = .shared) {
        self.url = url
        self.history = history
        presentedURL = Mutex(url)
        // A note on this device is read at once, unless a note open on it, or just left, is writing it: that read would
        // wait for the write.
        let pending = Self.isBeingWritten(url) ? .reading : Self.wait(for: url)
        let report = pending == nil ? NotebookOperation.begin?(.load) : nil
        let bytes = pending == nil ? Self.readBytes(url) : nil
        let source = bytes.flatMap(Self.decode)
        savedBytes = bytes
        let loaded = source ?? ""
        report?(source == nil ? .failure : .success)
        taken = loaded
        savedText = loaded
        self.pending = pending
        modified = Self.modificationDate(url)
        super.init()
        #if DEBUG
        traceScreenState()
        #endif
        #if DEBUG
        traceQuestion("open \(Self.sample(bytes))")
        #endif
        NSFileCoordinator.addFilePresenter(self)
        Self.all.add(self)
        if isLoaded {
            opened()
            checkForConflictVersions()
        } else {
            readInBackground()
        }
    }

    /// The note is left: what was typed is saved, and the note is kept until it is written. A conflict no one can be
    /// asked about any more keeps both (`keepBoth`).
    func close() {
        #if DEBUG
        traceState("close")
        #endif
        guard !isClosed else { return }
        // What was typed is the note's text from now on, and the editor may show another note next.
        takeTyped()
        typingEditor = nil
        // What was typed is kept as a version as you stop.
        keepCopyOfChanges()
        isClosed = true
        reader?.cancel()
        reader = nil
        saveTimer?.invalidate()
        saveTimer = nil
        if conflict != nil || preservation.incoming != nil {
            keepBoth()
            conflict = nil
        }
        wantsSave = true
        next()
    }

    var isEmpty: Bool { text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty }

    // MARK: - Reading and writing

    /// Reads a note in a coordinated read, which waits for iCloud to bring it down: only for a note on this device.
    nonisolated static func read(_ url: URL) -> String? {
        readBytes(url).flatMap(decode)
    }

    nonisolated private static func readBytes(_ url: URL) -> Data? {
        var result: Data?
        var error: NSError?
        #if DEBUG
        let operation = "initial \(UUID().uuidString)"
        Self.appendQuestionTrace("begin \(operation)")
        #endif
        NSFileCoordinator().coordinate(readingItemAt: url, options: [], error: &error) { url in
            #if DEBUG
            Self.appendQuestionTrace("access \(operation)")
            defer { Self.appendQuestionTrace("end \(operation)") }
            #endif
            result = try? Data(contentsOf: url)
        }
        #if DEBUG
        Self.appendQuestionTrace("returned \(operation)")
        #endif
        #if DEBUG
        appendQuestionTrace("doc readBytes \(sample(result))")
        #endif
        return result
    }

    nonisolated static func decode(_ data: Data) -> String? {
        String(data: data, encoding: .utf8) ?? String(data: data, encoding: .isoLatin1)
    }

    nonisolated static func modificationDate(_ url: URL) -> Date? {
        try? url.resourceValues(forKeys: [.contentModificationDateKey]).contentModificationDate
    }

    /// What reading a note would wait for: iCloud bringing it down (or a newer version of it), or in Debug builds the
    /// delay of `-NotebookSlowFiles`. Nil when the note is on this device in full, and is read at once as always.
    nonisolated static func wait(for url: URL) -> Pending? {
        #if DEBUG
        if FileLoading.debugDelay != nil { return .reading }
        #endif
        var url = url
        url.removeAllCachedResourceValues()
        guard let values = try? url.resourceValues(forKeys: [.isUbiquitousItemKey, .ubiquitousItemDownloadingStatusKey]),
              values.isUbiquitousItem == true, let status = values.ubiquitousItemDownloadingStatus else { return nil }
        return status == .current ? nil : .downloading
    }

    /// Reads the text off the main thread and takes it in when it comes. The coordinated read asks iCloud for the file
    /// and waits for it without keeping a thread waiting.
    private func readInBackground() {
        reads += 1
        let attempt = reads
        let report = NotebookOperation.begin?(.load)
        let coordinator = NSFileCoordinator()
        reader = coordinator
        let intent = NSFileAccessIntent.readingIntent(with: url, options: [])
        #if DEBUG
        let operation = "load \(UUID().uuidString)"
        self.traceQuestion("begin \(operation)")
        #endif
        coordinator.coordinate(with: [intent], queue: Self.fileQueue) { error in
            #if DEBUG
            self.traceQuestion("access \(operation) error=\(error != nil)")
            defer { self.traceQuestion("end \(operation)") }
            #endif
            #if DEBUG
            if let delay = FileLoading.debugDelay { Thread.sleep(forTimeInterval: delay) }
            #endif
            let bytes = error == nil ? try? Data(contentsOf: intent.url) : nil
            #if DEBUG
            self.traceQuestion("load read \(Self.sample(bytes))")
            #endif
            let text = bytes.flatMap(Self.decode)
            let modified = Self.modificationDate(intent.url)
            DispatchQueue.main.async {
                MainActor.assumeIsolated {
                    report?(attempt != self.reads || self.isClosed ? .cancelled : (text == nil ? .failure : .success))
                    self.finishReading(attempt, text: text, bytes: bytes, modified: modified)
                }
            }
        }
    }

    private func finishReading(_ attempt: Int, text loaded: String?, bytes: Data?, modified: Date?) {
        guard attempt == reads, !isClosed, !isLoaded else { return }
        reader = nil
        guard let loaded else {
            pending = .unreadable
            return
        }
        text = loaded
        savedText = loaded
        savedBytes = bytes
        if let modified { self.modified = modified }
        pending = nil
        opened()
        onLoad?(loaded)
        checkForConflictVersions()
        // It changed while it was being read: take in what it is now.
        if changedWhileReading {
            changedWhileReading = false
            fileChangedOnDisk()
        }
    }

    /// A key was typed in `editor`, which shows this note. The text stays there until the note needs it (`takeTyped`):
    /// to save it a moment later, to compare it or keep a copy of it, and as the note is moved or left. Taken with every
    /// key, the whole text was copied and compared twice, which in a long note took longer than the rest of the key.
    func typed(in editor: EditorController) {
        guard isLoaded, !isClosed else { return }
        if typingEditor !== editor { typingEditor = editor }
        typingLoad = editor.loadCount
        isTypedAhead = true
        // Another length than it had when it was opened says at once that it changed, as you type. At the same length
        // (typed back to it, a letter typed over another, Revert To › Last Opened) only the text can say, so it is taken.
        if editor.storage.length != openedLength {
            if !isChangedSinceOpening { isChangedSinceOpening = true }
        } else {
            takeTyped()
            noteWhetherChangedSinceOpening()
        }
        // Held during a move, it is written once the move is done, and quitting waits for that.
        if moves > 0 { updateWriting() }
        saveSoon()
    }

    /// Takes in the whole text: as the note is left or saved at once, or a version is restored over it. Nothing is,
    /// before the note's own text is in. It is saved a moment later.
    func update(text newText: String) {
        guard isLoaded, !isClosed else { return }
        // What was typed in the editor is in this text.
        isTypedAhead = false
        guard take(newText) else { return }
        if moves > 0 { updateWriting() }
        saveSoon()
    }

    /// Takes in what was typed in the editor since it was last taken. Not once the editor was given another note to
    /// show (leaving a note takes what was typed in it first): that text is never this note's.
    private func takeTyped() {
        guard isTypedAhead else { return }
        isTypedAhead = false
        guard let editor = typingEditor, editor.loadCount == typingLoad else { return }
        timesTaken += 1
        take(editor.text)
    }

    /// The text changed to `newText`: the note as it was before is kept as a version first, once each time it is opened.
    @discardableResult
    private func take(_ newText: String) -> Bool {
        guard isLoaded, !isClosed, newText != taken else { return false }
        if !hasBeenTypedIn {
            hasBeenTypedIn = true
            keepCopy(taken)
        }
        taken = newText
        changedSinceCopy = true
        noteWhetherChangedSinceOpening()
        return true
    }

    private func saveSoon() {
        // The renderer may drain after the background copy has started.
        if hasChoice, Self.mayBeEnded || keptCopy != nil { keepIfNotWritten() }
        saveTimer?.invalidate()
        saveTimer = Timer.scheduledTimer(withTimeInterval: Self.saveDelay, repeats: false) { [weak self] _ in
            MainActor.assumeIsolated { self?.saveNow() }
        }
    }

    /// Saves what was typed, off the main thread, after whatever is under way there.
    func saveNow() {
        saveTimer?.invalidate()
        saveTimer = nil
        // Whether there is anything to save is known once what is being written is: typed back to what was saved
        // before, the text differs from what is being written.
        guard isWorking || canSave else {
            // Typed back to what was saved, say: a copy kept meanwhile isn't needed (`next`).
            if keptCopy != nil { next() }
            return
        }
        wantsSave = true
        next()
    }

    var hasUnsavedChanges: Bool { text != savedText }

    private var canSave: Bool {
        isLoaded && moves == 0 && conflict == nil && preservation.goal == nil && (decision != nil || text != savedText) && !isDeleted.withLock { $0 }
    }

    /// Waits until what the note is writing, and whatever was asked for meanwhile, is done: written, or held for now (a
    /// conflict to settle, a move under way).
    func saved() async {
        guard isWorking else { return }
        await withCheckedContinuation { continuation in whenIdle.append { continuation.resume() } }
    }

    /// Notebook moved or renamed the file itself: follow it right away instead of waiting for the coordinator to say so.
    func moved(to newURL: URL) {
        url = newURL.standardizedFileURL
        modified = Self.modificationDate(newURL)
    }

    /// Notebook is about to rename or move the file, or the folder it is in, off the main thread: what was typed is
    /// saved first, and what is typed meanwhile once it is done (`endMove`).
    func beginMove() {
        saveNow()
        moves += 1
    }

    /// The rename or move is done: the note follows the file to `newURL` (nil when it stayed where it was) and saves
    /// what was typed meanwhile there, even when it was closed in between.
    func endMove(to newURL: URL?) {
        moves = max(moves - 1, 0)
        if let newURL { moved(to: newURL) }
        if moves == 0 {
            for copy in heldCopies { history?.keep(copy.text, of: url, at: copy.date) }
            heldCopies = []
        }
        if moves == 0, decision != nil || hasUnsavedChanges { saveNow() }
        updateWriting()
    }

    // MARK: - Version history

    /// The note's text is in: one changed by another app while Notebook was closed differs from its newest copy, and
    /// is kept as it is now.
    private func opened() {
        openedText = text
        openedLength = text.utf16.count
        noteWhetherChangedSinceOpening()
        history?.keep(text, of: url, onlyIfChanged: true)
    }

    /// As the text is taken in: lengths that differ say it at once, and a long note's text takes a while to compare.
    private func noteWhetherChangedSinceOpening() {
        let changed = openedText.map { $0.utf16.count != text.utf16.count || $0 != text } ?? false
        if changed != isChangedSinceOpening { isChangedSinceOpening = changed }
    }

    /// Hands a copy of the text to the history, which writes it in the background unless the newest copy says the same.
    /// While the file is being renamed or moved, it waits to go where the file went.
    private func keepCopy(_ copy: String) {
        guard let history else { return }
        lastCopy = Date()
        if copy == text { changedSinceCopy = false }
        if moves > 0 {
            heldCopies.append((copy, Date()))
        } else {
            history.keep(copy, of: url)
        }
    }

    /// Keeps the other text, then this one, before a change from elsewhere is merged in or a conflict is settled: what
    /// you had is the newest version, and either can be brought back.
    private func keepVersions(theirs: String) {
        keepCopy(theirs)
        keepCopy(text)
    }

    /// Keeps a copy of what changed since the last one: as you stop, the note closing or the app going away.
    func keepCopyOfChanges() {
        takeTyped()
        guard isLoaded, changedSinceCopy else { return }
        keepCopy(text)
    }

    /// Keeps the text there is now, before a version is restored over it.
    func keepCopyBeforeRestoring() {
        guard isLoaded else { return }
        keepCopy(text)
    }

    // MARK: - Off the main thread

    private enum Outcome: Sendable {
        /// This text was written.
        case written(String, Data, modified: Date?)
        /// It changed elsewhere since it was last read here, to this, and wasn't written over.
        case changed(Data, modified: Date?)
        /// What it says, read after it changed elsewhere.
        case read(Data, modified: Date?)
        /// It is still where it was when it was said to be deleted (at `at`): replaced, and says this now (nil when it
        /// can't be read).
        case replaced(Data?, modified: Date?, at: URL)
        /// It was deleted from here, or put in the Trash.
        case deleted(from: URL)
        /// It is there but can't be read, so it isn't written over.
        case unreadable
        case preserved(Preservation, disk: Data?, recovered: [URL: Data])
        /// It couldn't be written, for this reason when the system gave one; `copying`: the copy that keeps both next to
        /// it couldn't (`keepBoth`).
        case notWritten(String?, copying: Bool)
        /// The note was left and still couldn't be written, or may still be but Notebook may be ended first: this text
        /// went into a note in Notebook's own folder, here, or, nil, nowhere either.
        case keptUnsaved(String, at: URL?, mayStillBeWritten: Bool)
        /// That note in Notebook's folder was thrown away again, as the note was written after all.
        case thrownAway(URL)
        case failed
    }

    // The worker gets immutable inputs. A close can add more while that worker is running.
    private struct Preservation: Sendable {
        enum Goal: Sendable { case save, question(Conflict, Conflict), close }
        struct Item: Sendable {
            let bytes: Data
            let source: String
        }
        var goal: Goal?
        var requested = false
        var checkRecovery = false
        var owed: [Item] = []
        var verified: [Data: URL] = [:] // digest to location, always verified against the actual bytes
        var closing: Bool { if case .close = goal { return true }; return false }
        var incoming: Conflict? {
            if case .question(_, let incoming) = goal { return incoming }
            return nil
        }
        mutating func add(_ bytes: Data, from source: String) {
            if !owed.contains(where: { $0.bytes == bytes }) { owed.append(Item(bytes: bytes, source: source)) }
        }
        mutating func request(_ next: Goal) {
            goal = next
            checkRecovery = true
            requested = true
        }
    }

    /// Starts what was asked for, unless something is under way: then it comes after that.
    private func next() {
        #if DEBUG
        traceState("next")
        // Only testStressAnswered. Let the runner's replacement win before dispatching the answer's save.
        if gates.answeredRevision != nil {
            guard wantsDeletionCheck else { return }
            gates.answeredRevision = nil
        }
        #endif
        guard !isWorking else { return }
        if wantsDeletionCheck {
            wantsDeletionCheck = false
            return checkDeletion()
        }
        if preservation.requested {
            preservation.requested = false
            if case .save = preservation.goal, preservation.owed.isEmpty {
                preservation.goal = nil
                wantsSave = true
            } else { return preserve() }
        }
        if decision != nil, deletedFrom != nil, isDeleted.withLock({ $0 }) {
            decision = nil
            keepBoth()
            return next()
        }
        if wantsToKeepUnsaved {
            wantsToKeepUnsaved = false
            return keepUnsaved()
        }
        if wantsSave, canSave {
            // It reads what changed elsewhere too.
            wantsSave = false
            wantsRead = false
            cancelRetry()
            return save()
        }
        wantsSave = false
        // A note left reads nothing more: what it still has to write is checked against the file as it is written.
        if wantsRead, isLoaded, !isClosed, preservation.goal == nil {
            wantsRead = false
            return readChanges()
        }
        if preservation.goal == nil { wantsRead = false }
        // The note says what was typed after all: the copy kept meanwhile isn't needed.
        if let kept = keptCopy, isLoaded, !hasChoice, !hasUnsavedChanges {
            keptCopy = nil
            return throwAway(kept)
        }
        if !hasChoice { preservation = Preservation() }
        let waiting = whenIdle
        whenIdle = []
        updateWriting()
        for action in waiting { action() }
    }

    /// Runs `body` off the main thread, which hands over what it found: that is taken in on the main thread, and what
    /// was asked for meanwhile started.
    private func work(_ body: (@escaping @Sendable (Outcome) -> Void) -> Void) {
        isWorking = true
        updateWriting()
        body { outcome in
            #if DEBUG
            self.traceQuestion("worker done \(Self.resultLine(outcome))")
            #endif
            DispatchQueue.main.async { MainActor.assumeIsolated { self.finish(outcome) } }
        }
    }

    private func finish(_ outcome: Outcome) {
        #if DEBUG
        traceQuestion("finish \(Self.resultLine(outcome))")
        #endif
        #if DEBUG
        if case .read(let data, _) = outcome, let hold = gates.read {
            gates.read = nil
            hold(data) { [weak self] failed in self?.finish(failed ? .failed : outcome) }
            return
        }
        #endif
        isWorking = false
        switch outcome {
        case .written(let written, let bytes, let modified):
            savedText = written
            savedBytes = bytes
            if decision != nil, preservation.goal == nil {
                decision = nil
                if !isClosed { checkForConflictVersions() }
            }
            failedWrites = 0
            if let modified { self.modified = modified }
            onSave?()
            // While you write, now and then: the text as it was written.
            if changedSinceCopy, let lastCopy, Date().timeIntervalSince(lastCopy) >= copyInterval { keepCopy(written) }
        case .changed(let disk, let modified):
            takeIn(disk, modified: modified)
        case .read(let disk, let modified):
            takeIn(disk, modified: modified)
            if !isClosed, !isWorking { checkForConflictVersions() }
        case .replaced(_, _, let original) where !Self.sameFile(url, original):
            // Moved away as it went, as into the Trash.
            deletedFrom = original
            if !isClosed { onDelete?() }
        case .replaced(let disk, let modified, _):
            isDeleted.withLock { $0 = false }
            if let disk, isLoaded { takeIn(disk, modified: modified) }
            // What was typed here meanwhile, held until it was known, is written now.
            if decision != nil || hasUnsavedChanges { wantsSave = true }
        case .deleted(let original):
            deletedFrom = original
            if !isClosed { onDelete?() }
        case .unreadable:
            // Kept until the file can be read again, or as a copy once no one can wait for that.
            if isClosed { keepBoth() }
        case .preserved(let result, let disk, let recovered):
            finishPreserving(result, disk: disk, recovered: recovered)
        case .notWritten(let why, let copying):
            whyNotWritten = why
            failedCopying = copying
            failedWrites += 1
            // The note stays as it is on disk while the copy that keeps both waits to be written.
            if copying { wantsSave = false }
            if failedWrites <= Self.retryDelays.count {
                tryAgain(after: Self.retryDelays[failedWrites - 1])
            } else if isClosed, !isEmpty {
                // Nothing more is typed here: never let go of it without keeping it. A note still open keeps it on
                // screen, and its saves go on as you type, until it is left.
                wantsToKeepUnsaved = true
            }
            // Unless Notebook may be ended any moment: then it is kept at once, open or not, and tried again meanwhile.
            if !copying, Self.mayBeEnded, !isEmpty, keptCopy?.text != text { wantsToKeepUnsaved = true }
        case .keptUnsaved(let mine, let copy, let mayStillBeWritten):
            let unsaved = UnsavedNote(note: url, copy: copy, reason: whyNotWritten, text: mine, mayStillBeWritten: mayStillBeWritten, document: self)
            // The copy kept before was changed there, and what was typed went into another: that one is someone's own.
            if let earlier = keptCopy, let copy, !FileNode.samePath(copy, earlier.url) {
                keptCopy = nil
                Self.onCopyLetGo?(earlier.url)
            }
            if mayStillBeWritten {
                // Said only at the next launch, should Notebook be ended before the note is written. With no copy, it
                // is still on screen, or tried again.
                guard let copy else { break }
                keptCopy = UnsavedNotes.Copy(url: copy, text: mine)
                if hasChoice, mine != text { wantsToKeepUnsaved = true }
                Self.onUnsaved?(unsaved)
            } else {
                wantsSave = false
                // Said now, it stays.
                if copy != nil { keptCopy = nil }
                // Nowhere to keep it: it waits for an answer, unless there is no one to ask.
                if copy == nil, Self.onUnsaved != nil { isAskingAboutUnsaved = true }
                Self.onUnsaved?(unsaved)
            }
        case .thrownAway(let copy):
            Self.onCopyLetGo?(copy)
        case .failed:
            break
        }
        next()
    }

    /// Tries the write that failed again in a while, and the note stays among those being written meanwhile: quitting
    /// waits for it. The timer fires in every mode, also while the Mac waits to quit.
    private func tryAgain(after delay: TimeInterval) {
        cancelRetry()
        let timer = Timer(timeInterval: delay, repeats: false) { [weak self] _ in
            MainActor.assumeIsolated { self?.retry() }
        }
        retryTimer = timer
        #if DEBUG
        if let hold = gates.retry {
            gates.retry = nil
            return hold { [weak self] in self?.retry() }
        }
        #endif
        RunLoop.main.add(timer, forMode: .common)
    }

    private func retry() {
        cancelRetry()
        if failedCopying {
            preservation.requested = true
        } else if canSave || moves > 0 {
            wantsSave = true
        } else if isClosed, hasUnsavedChanges, !isEmpty {
            // Gone meanwhile, say: what was typed is kept all the same.
            wantsToKeepUnsaved = true
        }
        next()
    }

    private func cancelRetry() {
        retryTimer?.invalidate()
        retryTimer = nil
    }

    /// The note was left and couldn't be written, also when tried again: what was typed goes into a note of its own in
    /// Notebook's folder (`UnsavedNotes`), and the app says where; or, when that can't be written either, asks. Kept
    /// before that, as Notebook may be ended, it goes over the copy kept then.
    private func keepUnsaved() {
        let (mine, url, earlier) = (text, url, keptCopy)
        let mayStillBeWritten = !isClosed || retryTimer != nil || (decision != nil && wantsSave)
        work { finish in
            Self.fileQueue.addOperation {
                finish(.keptUnsaved(mine, at: UnsavedNotes.keep(mine, of: url, over: earlier), mayStillBeWritten: mayStillBeWritten))
            }
        }
    }

    /// Notebook went out of sight: a note that couldn't be written as it went, still open or still to be tried again,
    /// keeps what was typed now. A conflict also holds a save, even before any write has failed.
    private func keepIfNotWritten() {
        guard hasChoice || (failedWrites > 0 && hasUnsavedChanges),
              !isEmpty, !isAskingAboutUnsaved, keptCopy?.text != text else { return }
        wantsToKeepUnsaved = true
        next()
    }

    /// The note was written after all: the copy kept in Notebook's folder meanwhile goes, unless it was changed there.
    private func throwAway(_ copy: UnsavedNotes.Copy) {
        let original = url, receipts = preservation.verified, check = preservation.checkRecovery
        work { finish in
            Self.fileQueue.addOperation {
                let bytes = Data(copy.text.utf8)
                let saved = receipts[Data(SHA256.hash(data: bytes))]
                // An unmodified recovery may be the only remaining copy of a displaced base.
                if check {
                    let elsewhere = saved.map { !Self.sameFile($0, copy.url) && (try? Data(contentsOf: $0)) == bytes } ?? false
                    guard elsewhere || (!Self.sameFile(original, copy.url) && self.currentBytes(at: original) == bytes)
                    else { return finish(.failed) }
                }
                UnsavedNotes.throwAway(copy)
                finish(.thrownAway(copy.url))
            }
        }
    }

    /// Try Again, asked about a note left that couldn't be written or kept: written once more, tried again a little
    /// later as before, then kept or asked about again.
    func tryAgainToSave() {
        guard isAskingAboutUnsaved else { return }
        isAskingAboutUnsaved = false
        failedWrites = 0
        retry()
    }

    /// What was typed went elsewhere (Copy Text): the note is let go.
    func letGoOfUnsaved() {
        guard isAskingAboutUnsaved else { return }
        isAskingAboutUnsaved = false
        next()
    }

    /// Writes what was typed in a coordinated write, which waits for iCloud or another app holding the file without the
    /// window waiting. The text being saved is kept as it is until it is written; what is typed meanwhile is saved after
    /// it. The file is read in the same go: changed elsewhere since it was last read here, it isn't written over, and
    /// what it says is taken in first (`takeIn`).
    ///
    /// Neither asks anything of another note open on the file, which is told things on the main thread: the read doesn't
    /// ask it to save first (`.withoutChanges`), and a plain write, unlike one `.forReplacing`, is no deletion to it. So
    /// nothing here waits for the main thread. The read makes iCloud bring down a newer version first.
    private func save() {
        #if DEBUG
        traceState("coordinate save")
        #endif
        let report = NotebookOperation.begin?(.save)
        let (base, bytes, mine, choice) = (savedText, savedBytes, text, decision)
        let read = NSFileAccessIntent.readingIntent(with: url, options: .withoutChanges)
        let write = NSFileAccessIntent.writingIntent(with: url, options: [])
        work { finish in
            #if DEBUG
            let operation = "save \(UUID().uuidString)"
            self.traceQuestion("begin \(operation)")
            #endif
            NSFileCoordinator(filePresenter: self).coordinate(with: [read, write], queue: Self.fileQueue) { error in
                #if DEBUG
                self.traceQuestion("access \(operation) error=\(error != nil)")
                defer { self.traceQuestion("end \(operation)") }
                #endif
                let outcome = error.map { Outcome.notWritten($0.localizedDescription, copying: false) } ?? self.write(mine, over: base, bytes: bytes, at: write.url, choice: choice)
                #if DEBUG
                self.traceQuestion("save result \(Self.resultLine(outcome))")
                #endif
                if let report {
                    let status: NotebookOperation.Result
                    switch outcome {
                    case .written: status = .success
                    case .changed: status = .cancelled
                    default: status = .failure
                    }
                    DispatchQueue.main.async { report(status) }
                }
                guard let choice, case .written(_, let output, _) = outcome else { return finish(outcome) }
                // Resolve only after success, outside the coordinated write.
                Self.fileQueue.addOperation {
                    Self.resolveVersions(at: write.url, matching: choice.other.bytes, or: output)
                    finish(outcome)
                }
            }
        }
    }

    nonisolated private func write(_ mine: String, over base: String, bytes baseBytes: Data?, at url: URL, choice: Decision?) -> Outcome {
        FileOperations.debugWait("saved", url)
        guard !isDeleted.withLock({ $0 }) else { return .failed }
        // Never written over a change made elsewhere, nor over what can't be read to see. (Gone without a word, it is
        // written again.)
        var output = Data(mine.utf8)
        if let choice {
            let other = choice.answer == .takeOther
            let original = other ? choice.other.bytes : baseBytes
            if let original, output.elementsEqual((other ? choice.other.otherText : base).utf8) { output = original }
        }
        #if DEBUG
        traceQuestion("begin save read")
        #endif
        let current = try? Data(contentsOf: url)
        #if DEBUG
        traceQuestion("save read \(Self.sample(current)) output=\(Self.sample(output)) choice=\(Self.choice(choice))")
        #endif
        if let bytes = current, let disk = Self.decode(bytes) {
            if let choice {
                guard choice.other.matches(bytes, base: baseBytes) else { return .changed(bytes, modified: Self.modificationDate(url)) }
                #if DEBUG
                if bytes == output { traceQuestion("already equal, no write") }
                #endif
                if bytes == output { return .written(mine, output, modified: Self.modificationDate(url)) }
                // Atomic replacement can otherwise replace a read-only item in a writable folder.
                guard FileManager.default.isWritableFile(atPath: url.path) else { return .notWritten(nil, copying: false) }
            } else if disk != base { return .changed(bytes, modified: Self.modificationDate(url)) }
        } else if current != nil || FileManager.default.fileExists(atPath: url.path) {
            return choice == nil ? .unreadable : .notWritten(nil, copying: false)
        }
        do {
            // Gone without a deletion notice. If another writer gets there first, retry and compare.
            #if DEBUG
            traceQuestion("write original \(Self.sample(output))")
            #endif
            if current == nil, choice != nil { try output.write(to: url, options: .withoutOverwriting) }
            else { try FileOperations.replace(url, with: output) }
        } catch {
            return .notWritten(error.localizedDescription, copying: false)
        }
        return .written(mine, output, modified: Self.modificationDate(url))
    }

    /// Reads the file after it changed elsewhere, without asking another note open on it to save first: it has changed
    /// already.
    private func readChanges() {
        #if DEBUG
        traceState("coordinate change read")
        #endif
        let intent = NSFileAccessIntent.readingIntent(with: url, options: .withoutChanges)
        work { finish in
            #if DEBUG
            let operation = "read \(UUID().uuidString)"
            self.traceQuestion("begin \(operation)")
            #endif
            NSFileCoordinator(filePresenter: self).coordinate(with: [intent], queue: Self.fileQueue) { error in
                #if DEBUG
                self.traceQuestion("access \(operation) error=\(error != nil)")
                defer { self.traceQuestion("end \(operation)") }
                #endif
                #if DEBUG
                self.traceQuestion("begin change read")
                #endif
                let disk = error == nil ? try? Data(contentsOf: intent.url) : nil
                #if DEBUG
                self.traceQuestion("change read \(Self.sample(disk)) error=\(error != nil)")
                #endif
                finish(disk.map { .read($0, modified: Self.modificationDate(intent.url)) } ?? .failed)
            }
        }
    }

    /// Finds out whether the file went or was replaced (a `.forReplacing` write is a deletion to everyone else), once
    /// the writer that said so is done: with a coordinator of its own, which waits for that writer, where this note's
    /// own would be let through before it. It looks where the file was when the notice came, not where the coordinator
    /// followed it: put in the Trash, a file is moved there and found, but it went all the same.
    private func checkDeletion() {
        let original = noticedAt ?? url
        noticedAt = nil
        #if DEBUG
        traceState("coordinate deletion")
        #endif
        let intent = NSFileAccessIntent.readingIntent(with: original, options: .withoutChanges)
        work { finish in
            // Even when the coordinator fails, the file itself says whether it is still there.
            #if DEBUG
            let operation = "deletion \(UUID().uuidString)"
            self.traceQuestion("begin \(operation)")
            #endif
            NSFileCoordinator().coordinate(with: [intent], queue: Self.fileQueue) { error in
                #if DEBUG
                self.traceQuestion("access \(operation) error=\(error != nil)")
                defer { self.traceQuestion("end \(operation)") }
                #endif
                guard FileManager.default.fileExists(atPath: original.path) else { return finish(.deleted(from: original)) }
                #if DEBUG
                self.traceQuestion("begin deletion read")
                #endif
                let disk = try? Data(contentsOf: original)
                #if DEBUG
                self.traceQuestion("deletion read \(Self.sample(disk))")
                #endif
                finish(.replaced(disk, modified: Self.modificationDate(original), at: original))
            }
        }
    }

    /// Where a change made elsewhere meets what was typed here. Taken as it is when nothing typed here is unsaved,
    /// merged when the two touched different lines (and the merge saved), else asked about, or, with no one left to ask,
    /// both kept (`keepBoth`).
    private func takeIn(_ bytes: Data, modified: Date?) {
        #if DEBUG
        traceState("takeIn \(Self.sample(bytes)) mtime=\(modified?.timeIntervalSince1970 ?? -1)")
        #endif
        guard let disk = Self.decode(bytes) else { return }
        var incoming: Conflict {
            Conflict(otherText: disk, bytes: bytes, source: String(localized: "another device", bundle: .module), date: modified ?? self.modified)
        }
        if let goal = preservation.goal {
            switch goal {
            case .close:
                // This read may already have been displaced. The close worker checks the original again.
                preservation.add(bytes, from: incoming.source)
                return
            case .question(_, let latest):
                if latest.bytes != bytes { preservation.add(bytes, from: latest.source) }
                wantsRead = true
                return
            case .save: break
            }
        }
        if let previous = decision?.other ?? conflict {
            guard !previous.matches(bytes, base: savedBytes) else { return }
            // Use Other already installed a live draft. Protect the earlier local text without touching the editor.
            let local = decision.flatMap { $0.answer == .takeOther ? $0.local : nil } ?? localBytes
            versionQuery += 1
            preservation.add(previous.bytes, from: previous.source)
            preservation.add(local, from: Self.deviceName)
            preservation.request(.question(previous, incoming))
            decision = nil
            if isClosed { keepBoth() }
            if conflict != nil { conflict = nil }
            return
        }
        guard disk != savedText else { savedBytes = bytes; return }
        if let modified { self.modified = modified }
        // Native source can still equal its saved version while an original renderer owns uncommitted fields.
        // Keep the incoming source in the original conflict instead of replacing the editor beneath that input.
        if disk != text, hasPendingEmbeddedInput?() == true, !isClosed {
            conflict = incoming
            return
        }
        if disk == text {
            savedBytes = bytes
            savedText = disk
        } else if text == savedText {
            // What you wrote here since the last copy is kept with what replaces it. A change from elsewhere alone is
            // that device's or app's to keep; another app's is kept when the note opens next (`opened`).
            if changedSinceCopy { keepVersions(theirs: disk) }
            text = disk
            savedText = disk
            savedBytes = bytes
            changedSinceCopy = false
            noteWhetherChangedSinceOpening()
            if !isClosed { onExternalChange?(disk) }
        } else if let merged = Diff3.merge(base: savedText, mine: text, theirs: disk) {
            // Edits here and there touched different lines: keep both, and the two texts as versions first.
            keepVersions(theirs: disk)
            savedText = disk
            savedBytes = bytes
            text = merged
            changedSinceCopy = true
            noteWhetherChangedSinceOpening()
            if !isClosed { onExternalChange?(merged) }
            if merged != disk { wantsSave = true }
        } else if isClosed {
            keepBoth()
        } else {
            conflict = incoming
        }
    }

    private func keepBoth() {
        // A separate system version still exists. A confirmed deletion must not recreate the deleted file.
        if deletedFrom == nil, let other = conflict, !other.separateVersion { preservation.add(other.bytes, from: other.source) }
        if let incoming = preservation.incoming { preservation.add(incoming.bytes, from: incoming.source) }
        preservation.add(localBytes, from: Self.deviceName)
        preservation.request(.close)
    }

    nonisolated private func currentBytes(at url: URL) -> Data? {
        #if DEBUG
        traceQuestion("coordinate recheck")
        #endif
        var result: Data?
        #if DEBUG
        let operation = "recheck \(UUID().uuidString)"
        self.traceQuestion("begin \(operation)")
        #endif
        NSFileCoordinator(filePresenter: self).coordinate(readingItemAt: url, options: .withoutChanges, error: nil) {
            #if DEBUG
            self.traceQuestion("access \(operation)")
            defer { self.traceQuestion("end \(operation)") }
            #endif
            #if DEBUG
            self.traceQuestion("begin recheck read")
            #endif
            result = try? Data(contentsOf: $0)
        }
        #if DEBUG
        self.traceQuestion("returned \(operation)")
        #endif
        #if DEBUG
        traceQuestion("recheck read \(Self.sample(result))")
        #endif
        return result
    }

    private func preserve() {
        #if DEBUG
        traceState("preserve")
        #endif
        let plan = preservation, url = url, original = deletedFrom ?? noticedAt ?? url, temporary = keptCopy
        if plan.incoming != nil || plan.closing { wantsRead = false }
        work { finish in
            #if DEBUG
            if plan.incoming != nil, let hook = gates.protect {
                gates.protect = nil
                hook(offerVersion)
            }
            #endif
            Self.fileQueue.addOperation {
                var result = plan, recovered: [URL: Data] = [:]
                let disk = plan.closing ? self.currentBytes(at: url) : nil
                result.owed = []
                for item in plan.owed where item.bytes != disk {
                    let key = Data(SHA256.hash(data: item.bytes))
                    func matches(_ file: URL?) -> Bool {
                        guard let file, !Self.sameFile(file, original) else { return false }
                        let actual = try? Data(contentsOf: file)
                        #if DEBUG
                        self.traceQuestion("verify copy \(Self.sample(actual)) expected=\(Self.sample(item.bytes))")
                        #endif
                        return actual == item.bytes
                    }
                    if matches(result.verified[key]) { continue }
                    #if DEBUG
                    self.traceQuestion("sibling write begin \(Self.sample(item.bytes))")
                    #endif
                    let sibling = self.writeCopy(of: original, item: item)
                    #if DEBUG
                    self.traceQuestion("sibling write ok=\(sibling != nil) \(Self.sample(item.bytes))")
                    #endif
                    if matches(sibling) { result.verified[key] = sibling; continue }
                    let rescue = matches(temporary?.url) ? temporary?.url : UnsavedNotes.keep(item.bytes, of: original)
                    #if DEBUG
                    self.traceQuestion("recovery ok=\(rescue != nil) \(Self.sample(item.bytes))")
                    #endif
                    guard let rescue, matches(rescue) else { result.owed.append(item); continue }
                    result.verified[key] = rescue
                    recovered[rescue] = item.bytes
                }
                if case .question(let previous, _) = plan.goal, result.owed.isEmpty, previous.separateVersion {
                    Self.resolveVersions(at: url, matching: previous.bytes)
                }
                let reread = plan.incoming != nil && result.owed.isEmpty
                finish(.preserved(result, disk: reread ? self.currentBytes(at: url) : disk, recovered: recovered))
            }
        }
    }

    nonisolated private func writeCopy(of url: URL, item: Preservation.Item) -> URL? {
        #if DEBUG
        if gates.copy.withLock({ $0 })?(item.bytes) == true { return nil }
        #endif
        let name = "\(url.deletingPathExtension().lastPathComponent) (\(item.source))"
        return FileOperations.createNoteWithoutOverwriting(in: url.deletingLastPathComponent(), title: name,
                                                          data: item.bytes, syntax: NoteSyntax(url: url))
    }

    private func finishPreserving(_ result: Preservation, disk: Data?, recovered: [URL: Data]) {
        preservation.verified = result.verified
        for (file, bytes) in recovered {
            if keptCopy?.url == file { keptCopy = nil }
            Self.onUnsaved?(UnsavedNote(note: url, copy: file, reason: nil, text: Self.decode(bytes) ?? "", mayStillBeWritten: false, document: self))
        }
        // Carry the worker's read into a queued close or recheck. The next pass skips it if still on disk.
        if result.closing, result.owed.isEmpty, wantsRead || wantsDeletionCheck { preservation.requested = true }
        if preservation.requested || (result.closing && !result.owed.isEmpty) {
            if let disk { preservation.add(disk, from: result.incoming?.source ?? Self.deviceName) }
            if preservation.requested { return }
        } else { preservation.owed = result.owed }
        if result.owed.isEmpty { preservation.goal = nil }
        switch result.goal {
        case .save:
            if result.owed.isEmpty { wantsSave = true }
            else {
                let other = decision?.other
                decision = nil
                if isClosed { keepBoth() }
                else {
                    preservation.goal = nil
                    preservation.owed = []
                    conflict = other
                }
            }
        case .question(let previous, let incoming):
            if !result.owed.isEmpty { conflict = previous; return }
            if let disk, disk != incoming.bytes, let changed = Self.decode(disk) {
                preservation.add(incoming.bytes, from: incoming.source)
                preservation.add(localBytes, from: Self.deviceName)
                let newer = Conflict(otherText: changed, bytes: disk, source: incoming.source, date: nil)
                preservation.request(.question(incoming, newer))
            } else if wantsRead || wantsDeletionCheck {
                preservation.request(.question(previous, incoming))
            } else { conflict = incoming }
        case .close:
            guard result.owed.isEmpty else { return finish(.notWritten(nil, copying: true)) }
            wantsToKeepUnsaved = false
            decision = nil
            savedBytes = disk
            savedText = disk.flatMap(Self.decode) ?? text
            text = savedText
            failedWrites = 0
            noteWhetherChangedSinceOpening()
        case nil: break
        }
    }

    /// This Mac's or device's name, as the Finder and the Files app say it.
    private static var deviceName: String {
        #if os(macOS)
        (SCDynamicStoreCopyComputerName(nil, nil) as String?) ?? String(localized: "this Mac", bundle: .module)
        #else
        UIDevice.current.name
        #endif
    }

    // MARK: - Conflicts

    nonisolated private static func resolveVersions(at url: URL, matching approved: Data, or written: Data? = nil) {
        #if DEBUG
        appendQuestionTrace("doc resolveVersions begin \(sample(approved))")
        defer { appendQuestionTrace("doc resolveVersions end \(sample(approved))") }
        #endif
        for version in NSFileVersion.unresolvedConflictVersionsOfItem(at: url) ?? [] {
            if let bytes = readBytes(version.url), bytes == approved || bytes == written { version.isResolved = true }
        }
    }

    /// An unreadable version stays unresolved for a later notice. Neither it nor a duplicate can hide the next one.
    private func checkForConflictVersions() {
        #if DEBUG
        traceQuestion("checkForConflictVersions")
        #endif
        guard !hasChoice else { return }
        let url = url, query = versionQuery, local = localBytes
        #if DEBUG
        traceQuestion("start version query \(query)")
        #endif
        Self.fileQueue.addOperation {
            #if DEBUG
            self.traceQuestion("version check begin")
            defer { self.traceQuestion("version check end") }
            #endif
            for other in NSFileVersion.unresolvedConflictVersionsOfItem(at: url) ?? [] {
                guard let bytes = Self.readBytes(other.url), bytes != local,
                      let otherText = Self.decode(bytes) else { continue }
                let source = other.localizedNameOfSavingComputer ?? String(localized: "another device", bundle: .module)
                let found = Conflict(otherText: otherText, bytes: bytes, separateVersion: true, source: source, date: other.modificationDate)
                #if DEBUG
                self.traceQuestion("version query \(query) found \(Self.sample(bytes))")
                #endif
                DispatchQueue.main.async {
                    if self.url == url, self.versionQuery == query { self.offerVersion(found) }
                }
                return
            }
        }
    }

    private var localBytes: Data {
        if let savedBytes, text.utf8.elementsEqual(savedText.utf8) { return savedBytes }
        return Data(text.utf8)
    }

    private func offerVersion(_ found: Conflict) {
        #if DEBUG
        traceState("offerVersion \(Self.sample(found.bytes))")
        #endif
        guard !isClosed, !hasChoice else { return }
        if found.bytes == localBytes { return checkForConflictVersions() }
        conflict = found
    }

    func accepts(_ displayed: Conflict) -> Bool { !isClosed && conflict?.bytes == displayed.bytes }

    // A dismissed button can leave the same conflict pending. Republish without ever enabling a write over it.
    private(set) var conflictRevision = 0 {
        didSet {
            #if DEBUG
            traceQuestion("revision \(oldValue) -> \(conflictRevision)")
            #endif
        }
    }
    func republishConflict() {
        #if DEBUG
        traceState("republish")
        #endif
        if conflict != nil { conflictRevision &+= 1 }
    }

    enum Resolution { case keepThis, takeOther, keepBoth }

    /// Return the chosen draft now. A coordinated save checks the decision against the file again.
    func resolve(_ resolution: Resolution) -> String {
        #if DEBUG
        traceState("resolve \(resolution)")
        #endif
        guard let conflict, accepts(conflict) else { return text }
        if preservation.incoming != nil {
            preservation.requested = true
        } else {
            versionQuery += 1
            decision = (conflict, localBytes, resolution)
            keepVersions(theirs: conflict.otherText)
            if resolution == .takeOther {
                text = conflict.otherText
                noteWhetherChangedSinceOpening()
            }
            if resolution == .keepBoth { preservation.add(conflict.bytes, from: conflict.source) }
            preservation.request(.save)
        }
        self.conflict = nil
        #if DEBUG
        let folder = url.deletingLastPathComponent().lastPathComponent
        if decision != nil, folder.hasPrefix("ConflictScreen-"), url.lastPathComponent == "Test.md",
           ProcessInfo.processInfo.arguments.contains("-NotebookStressAnswered") {
            let revision = conflictRevision
            gates.answeredRevision = revision
            // Publish after the button handler has returned to the main queue. Never block a coordinator.
            DispatchQueue.main.async { [self] in
                traceQuestion("handled \(folder) \(resolution) rev=\(revision)")
            }
            DispatchQueue.main.asyncAfter(deadline: .now() + 15) { [weak self] in
                guard let self, gates.answeredRevision == revision else { return }
                traceQuestion("answered gate timeout \(folder) rev=\(revision)")
                gates.answeredRevision = nil
                next()
            }
        }
        #endif
        next()
        return text
    }

    // MARK: - Notes being written

    /// Every note open now, and those left that are still writing: renames, moves and the Trash look for them here.
    private static let all = NSHashTable<NoteDocument>.weakObjects()
    /// The notes with something to write, left ones too, which are kept here until it is written.
    private static var writing: [NoteDocument] = []
    private static var whenNothingWriting: [() -> Void] = []
    #if os(iOS)
    private static var backgroundTask = UIBackgroundTaskIdentifier.invalid
    #endif

    /// Whether a note, open or left, still has something to write: quitting waits for it.
    static var isWriting: Bool { !writing.isEmpty }

    /// Calls `then` once no note has anything left to write.
    static func whenAllWritten(_ then: @escaping () -> Void) {
        if writing.isEmpty { then() } else { whenNothingWriting.append(then) }
    }

    static func allWritten() async {
        await withCheckedContinuation { continuation in whenAllWritten { continuation.resume() } }
    }

    /// The notes open on `url` or in it (a folder), and those left there that are still writing.
    static func documents(atOrInside url: URL) -> [NoteDocument] {
        all.allObjects.filter { (!$0.isClosed || writing.contains($0)) && FileNode.isSameOrInside($0.url, url) }
    }

    /// What was typed in the notes at `url` or in it is written, and kept as a version: before it goes to the Trash, so
    /// both go along. A note open in a window of its own there closes once it is gone, with nothing left to keep.
    static func save(atOrInside url: URL) async {
        let documents = documents(atOrInside: url)
        for document in documents {
            document.keepCopyOfChanges()
            document.saveNow()
        }
        for document in documents { await document.saved() }
    }

    /// Notebook is about to rename or move `url`, a note or a folder, off the main thread: the notes on it or in it save
    /// what was typed and hold what is typed meanwhile (`beginMove`). Returns them once that is written, where they are
    /// still, for `endMoving`.
    static func beginMoving(_ url: URL) async -> [NoteDocument] {
        let documents = documents(atOrInside: url)
        for document in documents { document.beginMove() }
        for document in documents { await document.saved() }
        return documents
    }

    /// The rename or move of `url` is done, to `new` (nil when it couldn't be): each note follows its file there and
    /// saves what was typed meanwhile.
    static func endMoving(_ documents: [NoteDocument], from url: URL, to new: URL?) {
        for document in documents {
            document.endMove(to: new.map { Workspace.relocated(document.url, from: url, to: $0) })
        }
    }

    /// The same file by path, as the Mac's disks take it: "groceries.md" and "Groceries.md" are one file.
    nonisolated static func sameFile(_ a: URL, _ b: URL) -> Bool {
        HiddenFolders.withoutPrivate(a.standardizedFileURL.path).compare(HiddenFolders.withoutPrivate(b.standardizedFileURL.path), options: .caseInsensitive) == .orderedSame
    }

    private static func isBeingWritten(_ url: URL) -> Bool {
        writing.contains { FileNode.samePath($0.url, url) }
    }

    /// Keeps the note among those quitting waits for while it is writing, or holds what was typed during a move. A note
    /// left stops hearing about its file once it is done.
    private func updateWriting() {
        if isWorking || retryTimer != nil || isAskingAboutUnsaved || (moves > 0 && (decision != nil || hasUnsavedChanges)) {
            guard !Self.writing.contains(self) else { return }
            Self.writing.append(self)
            #if os(iOS)
            // Going to the background, the app is suspended a moment later: it stays awake until the notes are written.
            if Self.backgroundTask == .invalid {
                Self.backgroundTask = UIApplication.shared.beginBackgroundTask(withName: "Saving notes") {
                    MainActor.assumeIsolated { Self.endBackgroundTask() }
                }
            }
            #endif
        } else {
            if isClosed, isPresenting {
                isPresenting = false
                NSFileCoordinator.removeFilePresenter(self)
            }
            guard let index = Self.writing.firstIndex(of: self) else { return }
            Self.writing.remove(at: index)
            guard Self.writing.isEmpty else { return }
            #if os(iOS)
            Self.endBackgroundTask()
            #endif
            let waiting = Self.whenNothingWriting
            Self.whenNothingWriting = []
            for action in waiting { action() }
        }
    }

    #if os(iOS)
    private static func endBackgroundTask() {
        guard backgroundTask != .invalid else { return }
        UIApplication.shared.endBackgroundTask(backgroundTask)
        backgroundTask = .invalid
    }
    #endif

    // MARK: - NSFilePresenter

    nonisolated public var presentedItemURL: URL? {
        presentedURL.withLock { $0 }
    }

    nonisolated public var presentedItemOperationQueue: OperationQueue { .main }

    nonisolated public func presentedItemDidChange() {
        #if DEBUG
        traceQuestion("presentedItemDidChange")
        #endif
        MainActor.assumeIsolated { fileChangedOnDisk() }
    }

    nonisolated public func presentedItemDidMove(to newURL: URL) {
        MainActor.assumeIsolated {
            url = newURL
            if !isClosed { onMove?(newURL) }
        }
    }

    /// The file is about to be deleted, or replaced by another version of it: nothing is written until the writer is
    /// done and it is known which (`checkDeletion`).
    nonisolated public func accommodatePresentedItemDeletion(completionHandler: @escaping (Error?) -> Void) {
        #if DEBUG
        traceQuestion("accommodatePresentedItemDeletion")
        #endif
        isDeleted.withLock { $0 = true }
        completionHandler(nil)
        MainActor.assumeIsolated {
            saveTimer?.invalidate()
            if noticedAt == nil { noticedAt = url }
            wantsDeletionCheck = true
            next()
        }
    }

    nonisolated public func presentedItemDidGain(_ version: NSFileVersion) {
        #if DEBUG
        traceQuestion("presentedItemDidGain")
        #endif
        MainActor.assumeIsolated {
            if isLoaded, !isClosed { checkForConflictVersions() }
        }
    }

    /// Another app, or Notebook itself, is about to read or change the file: it waits until what was typed is written.
    /// (The coordinator lets this note's own write through meanwhile.)
    nonisolated public func savePresentedItemChanges(completionHandler: @escaping (Error?) -> Void) {
        #if DEBUG
        traceQuestion("presenter requests save")
        #endif
        MainActor.assumeIsolated {
            saveNow()
            let complete = {
                #if DEBUG
                self.traceQuestion("presenter save completion")
                #endif
                completionHandler(nil)
            }
            if isWorking { whenIdle.append(complete) } else { complete() }
        }
    }

    private func fileChangedOnDisk() {
        #if DEBUG
        traceState("fileChangedOnDisk")
        #endif
        switch pending {
        case nil:
            break
        case .unreadable:
            // iCloud may have it now.
            pending = .reading
            readInBackground()
            return
        case .reading, .downloading:
            changedWhileReading = true
            return
        }
        wantsRead = true
        next()
    }
}


// MARK: - Original native document persistence for inline content

extension NoteDocument {
    var isEmbeddedContentDraftEditable: Bool {
        isLoaded && !isClosed && !isDeleted.withLock { $0 }
    }

    var isEmbeddedContentWritable: Bool {
        isLoaded && !isClosed && conflict == nil && !isDeleted.withLock { $0 }
    }

    /// This waits for the existing file coordinator, atomic replacement, conflict handling and
    /// recovery queue. It never publishes a renderer ACK for a move, conflict or failed write.
    @MainActor
    func persistEmbeddedContent(_ receipts: [NotebookEmbeddedContentCommit], from editor: EditorController,
                                generation: Int) async throws {
        guard isLoaded, !isClosed, conflict == nil, editor.loadCount == generation,
              editor.embeddedContentBinding?.document === self else {
            throw NotebookEmbeddedContentError.closed
        }
        typed(in: editor)
        saveNow()
        await saved()
        try Task.checkCancellation()
        guard isLoaded, !isClosed, conflict == nil, decision == nil, !hasUnsavedChanges,
              moves == 0, !isDeleted.withLock({ $0 }), editor.loadCount == generation,
              editor.embeddedContentBinding?.document === self else {
            throw NotebookEmbeddedContentError.notDurable
        }
        let saved = NotebookEmbeddedContentFormat.scan(savedText, syntax: editor.syntax)
        guard !saved.hasInvalidDocumentIdentity else {
            throw NotebookEmbeddedContentError.ambiguousDocumentIdentity
        }
        for receipt in receipts {
            guard saved.documentID == receipt.reference.documentID,
                  saved.blocks.contains(where: {
                      $0.content.reference == receipt.reference && $0.content.operationID == receipt.operationID
                  }) else { throw NotebookEmbeddedContentError.notDurable }
        }
    }
}
