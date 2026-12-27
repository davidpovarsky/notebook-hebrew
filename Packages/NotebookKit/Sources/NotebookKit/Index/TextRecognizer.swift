#if os(macOS)
import AppKit
#else
import UIKit
#endif
import ImageIO
import PDFKit
import PencilKit
import Vision

/// Text read in a picture, a scan or a drawing, for search.
struct PictureText: Sendable {
    let text: String
    let folded: String
    /// Handwriting in a drawing, rather than text in a picture.
    let isHandwriting: Bool

    init(_ text: String, isHandwriting: Bool) {
        self.text = text
        self.folded = SearchIndex.fold(text)
        self.isHandwriting = isHandwriting
    }
}

/// Reads the words in pictures with Vision, as Live Text does, in the pages of PDFs that have no text of their own,
/// and the handwriting in drawings with PencilKit, so search finds them. Pictures in the locations count, and those in
/// notes (in `.assets`), whose words are found as the note's.
///
/// It goes one file at a time in the background, waits in Low Power Mode and while the device is hot, reads only what
/// is on this device, and keeps what it read between launches, retrying unfinished readings on later passes.
@MainActor
final class TextRecognizer {
    enum Kind: Sendable, Hashable {
        case picture
        /// A drawing's picture: the strokes next to it are read for handwriting.
        case drawing
        /// A PDF, with the pages that have no text, counted from 0.
        case scan(pages: [Int], modified: Date?, size: Int?)
    }

    struct Job: Sendable, Hashable {
        let url: URL
        /// Where the text goes in the index: the file's address, or `folder/.assets/name` for a picture in a note.
        let key: String
        let kind: Kind
    }

    private struct Record: Sendable {
        var modified: Double
        var size: Int
        var reading: PictureText
        var partial = false
        var fallbackFor: Version?
    }

    private struct Version: Hashable, Sendable {
        let key: String
        let modified: Double
        let size: Int
    }

    private struct Attempts: Sendable {
        var count = 0
        var retryAfter: ContinuousClock.Instant?
        var pages: [Int: String] = [:]
    }

    // The four-field cache uses an impossible file size for unfinished scans.
    nonisolated private static let partialSize = -1
    private var attempts: [Version: Attempts] = [:]
    private let now: @Sendable () -> ContinuousClock.Instant
    private let readImage: @Sendable (CGImage) throws -> String
    private let readStrokes: @Sendable (URL) async -> String?

    /// Weak, so reading that finishes after its index is gone (in tests) is dropped rather than crashing.
    private weak var index: SearchIndex?
    private let storeURL: URL?
    private var records: [String: Record] = [:]
    /// What is still to be read, the next last, so taking it is quick with tens of thousands.
    private var queue: [Job] = []
    private var queued: [Job: ContinuousClock.Instant] = [:]
    private var worker: Task<Void, Never>?
    private var isLoaded = false
    private var unsaved = 0
    private let writes = DispatchQueue(label: "Notebook.TextRecognizer.save", qos: .background)
    private var publishScheduled = false
    private(set) var isEnabled = false
    /// How many files were read since launch, for the debug remote.
    private(set) var readCount = 0

    /// Pictures smaller than this, on their longer side, are icons and the like: nothing to read.
    nonisolated static let smallestPicture = 64
    /// Pages of a scan read at most, from the first.
    nonisolated static let mostPages = 60

    init(index: SearchIndex, storeURL: URL? = TextRecognizer.defaultStoreURL,
         now: @escaping @Sendable () -> ContinuousClock.Instant = { .now },
         readImage: @escaping @Sendable (CGImage) throws -> String = { try TextRecognizer.recognize($0) },
         readStrokes: @escaping @Sendable (URL) async -> String? = { await TextRecognizer.handwriting(in: $0) }) {
        self.now = now
        self.readImage = readImage
        self.readStrokes = readStrokes
        self.index = index
        self.storeURL = storeURL
    }

    /// In the app's caches: what was read can always be read again.
    nonisolated static var defaultStoreURL: URL? {
        guard let caches = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask).first else { return nil }
        return caches.appendingPathComponent(Bundle.main.bundleIdentifier ?? "Notebook", isDirectory: true)
            .appendingPathComponent("Text in pictures.plist")
    }

    /// Starts reading, with what was read before going to search at once.
    func start() {
        guard !isEnabled else { return }
        isEnabled = true
        guard !isLoaded else {
            publish()
            run()
            return
        }
        let url = storeURL
        Task.detached(priority: .utility) { [weak self] in
            let loaded = url.flatMap(Self.load) ?? [:]
            await MainActor.run { [weak self] in
                guard let self else { return }
                for (key, record) in loaded where self.records[key] == nil { self.records[key] = record }
                self.isLoaded = true
                self.publish()
                self.run()
            }
        }
    }

    /// Stops reading, and search no longer finds what was read; it stays kept for when it starts again.
    func stop() {
        isEnabled = false
        worker?.cancel()
        queue = []
        queued = [:]
        index?.recognized = [:]
    }

    /// Looks for what to read among files the index found or read again: pictures, the pictures and drawings in
    /// notes, and PDFs with pages without text. Sorted out in the background, as there can be a hundred thousand.
    func consider(_ entries: [String: SearchIndex.Entry]) {
        guard isEnabled else { return }
        // A long queue must not turn an early request into an eligible retry.
        let requested = now()
        Task.detached(priority: .utility) { [weak self] in
            let jobs = Self.jobs(in: entries.values)
            await MainActor.run { [weak self] in self?.add(jobs, requested: requested) }
        }
    }

    /// What to read among some files, in the order to read it: the pictures and drawings in notes and the scans first,
    /// then the pictures in the folders, which can be thousands of photos.
    nonisolated static func jobs(in entries: some Sequence<SearchIndex.Entry>) -> [Job] {
        var first: [Job] = [], later: [Job] = []
        for entry in entries where !entry.isInCloud {
            switch entry.kind {
            case .image where isReadable(entry.url):
                later.append(Job(url: entry.url, key: entry.path, kind: .picture))
            case .pdf where !entry.pagesWithoutText.isEmpty:
                let kind = Kind.scan(pages: entry.pagesWithoutText, modified: entry.modified, size: entry.size)
                first.append(Job(url: entry.url, key: entry.path, kind: kind))
            case .note:
                for asset in entry.assets {
                    let url = URL(fileURLWithPath: entry.folder).appendingPathComponent(".assets").appendingPathComponent(asset)
                    guard isReadable(url) else { continue }
                    first.append(Job(url: url, key: entry.folder + "/.assets/" + asset, kind: DrawingFile.isDrawing(url) ? .drawing : .picture))
                }
            default:
                break
            }
        }
        return first + later
    }

    /// Pictures Vision reads: not vector art or animations.
    nonisolated private static func isReadable(_ url: URL) -> Bool {
        ["png", "jpg", "jpeg", "heic", "heif", "tiff", "tif", "bmp", "webp"].contains(url.pathExtension.lowercased())
    }

    private func add(_ jobs: [Job], requested: ContinuousClock.Instant) {
        let fresh = jobs.filter { job in
            if let latest = queued[job], latest >= requested { return false }
            return queued.updateValue(requested, forKey: job) == nil
        }
        // After what is waiting already, which is at the front.
        queue.insert(contentsOf: fresh.reversed(), at: 0)
        run()
    }

    // MARK: - Reading

    private func run() {
        guard isEnabled, isLoaded, worker == nil, !queue.isEmpty else { return }
        // Turning the setting on comes from the main thread: at its priority, reading would compete with typing.
        worker = Task(priority: .utility) { [weak self] in
            while let self, !Task.isCancelled, self.isEnabled, let job = self.queue.popLast(),
                  let requested = self.queued.removeValue(forKey: job) {
                let outcome = await self.read(job, requested: requested, known: self.records[job.key])
                switch outcome {
                case .unchanged:
                    continue
                case .gone:
                    if !Task.isCancelled, self.records.removeValue(forKey: job.key) != nil { self.changed() }
                case .attempted(let version, let reading, let partial):
                    self.attempts[version, default: Attempts()].count += 1
                    if Task.isCancelled || reading == nil || partial != nil {
                        self.attempts[version]?.retryAfter = self.now().advanced(by: .seconds(60))
                    }
                    guard !Task.isCancelled else { break }
                    guard let reading else {
                        self.records[job.key]?.fallbackFor = version
                        continue
                    }
                    let record = Record(modified: version.modified, size: version.size, reading: reading, partial: partial != nil)
                    let old = self.records.updateValue(record, forKey: job.key)
                    if let old, old.partial { self.attempts[Version(key: job.key, modified: old.modified, size: old.size)]?.pages = [:] }
                    self.attempts[version]?.pages = partial ?? [:]
                    if partial == nil { self.readCount += 1 }
                    self.changed()
                }
            }
            guard let self else { return }
            self.worker = nil
            // If turned off and on mid-read, let the old worker finish before starting another.
            if Task.isCancelled { self.run() }
            self.publish()
            self.save()
        }
    }

    private enum Outcome: Sendable {
        case unchanged, gone
        case attempted(Version, PictureText?, partial: [Int: String]? = nil)
    }

    nonisolated private static func version(of job: Job) throws -> Version? {
        var url = job.url
        url.removeAllCachedResourceValues()
        let values = try url.resourceValues(forKeys: [.contentModificationDateKey, .fileSizeKey, .ubiquitousItemDownloadingStatusKey])
        if values.ubiquitousItemDownloadingStatus == .notDownloaded { return nil }
        guard let date = values.contentModificationDate, let size = values.fileSize else { return nil }
        if case .scan(_, let expectedDate, let expectedSize) = job.kind, expectedDate != date || expectedSize != size { return nil }
        return Version(key: job.key, modified: date.timeIntervalSinceReferenceDate, size: size)
    }

    nonisolated private func read(_ job: Job, requested: ContinuousClock.Instant, known: Record?) async -> Outcome {
        let version: Version
        do {
            guard let current = try Self.version(of: job) else { return .unchanged }
            version = current
        } catch CocoaError.fileReadNoSuchFile, CocoaError.fileNoSuchFile {
            let placeholder = job.url.deletingLastPathComponent().appendingPathComponent(".\(job.url.lastPathComponent).icloud")
            return FileManager.default.fileExists(atPath: placeholder.path) ? .unchanged : .gone
        } catch { return .unchanged }
        let matches = known?.modified == version.modified && (known?.size == version.size || known?.size == Self.partialSize)
        if matches, known?.partial == false { return .unchanged }
        let prior = await attempts[version] ?? Attempts()
        guard prior.count < 2, prior.retryAfter.map({ requested >= $0 }) ?? true else {
            // Keep the fallback from this version's failed read, never an unrelated intervening success.
            return matches || known?.fallbackFor == version ? .unchanged : .gone
        }
        await Self.waitForGoodTime()
        guard (try? Self.version(of: job)) == version, !Task.isCancelled else { return .unchanged }

        // Remember when recognition starts. The single worker counts it only after confirming the version.
        var started = false
        func recognize(_ image: CGImage) throws -> String {
            try Task.checkCancellation()
            started = true
            return try readImage(image)
        }
        let outcome: Outcome
        switch job.kind {
        case .picture, .drawing:
            var text: String? = ""
            if job.kind == .drawing {
                started = true
                text = await readStrokes(job.url) ?? ""
            }
            if text == "", !Task.isCancelled, let image = Self.picture(job.url) { text = try? recognize(image) }
            outcome = .attempted(version, text.map { PictureText($0, isHandwriting: job.kind == .drawing) })
        case .scan(let pages, _, _):
            outcome = scan(job, pages: pages, version: version, known: known, finished: prior.pages, recognize: recognize)
        }
        guard (try? Self.version(of: job)) == version else { return .unchanged }
        if Task.isCancelled { return started ? .attempted(version, nil) : .unchanged }
        return outcome
    }

    /// Not on battery saver, and not while the device is hot: this can wait.
    nonisolated private static func waitForGoodTime() async {
        while ProcessInfo.processInfo.isLowPowerModeEnabled || ProcessInfo.processInfo.thermalState.rawValue >= ProcessInfo.ThermalState.serious.rawValue {
            try? await Task.sleep(for: .seconds(60))
            if Task.isCancelled { return }
        }
    }

    /// The picture, turned as it is shown and at most so large that Vision reads it quickly.
    nonisolated static func picture(_ url: URL) -> CGImage? {
        guard let source = CGImageSourceCreateWithURL(url as CFURL, [kCGImageSourceShouldCache: false] as CFDictionary),
              let properties = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any],
              let width = properties[kCGImagePropertyPixelWidth] as? Int, let height = properties[kCGImagePropertyPixelHeight] as? Int,
              max(width, height) >= smallestPicture else { return nil }
        let options: [CFString: Any] = [
            kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true,
            kCGImageSourceThumbnailMaxPixelSize: 2600,
            kCGImageSourceShouldCacheImmediately: true,
        ]
        return CGImageSourceCreateThumbnailAtIndex(source, 0, options as CFDictionary)
    }

    private enum RecognitionError: Error { case missingResults }

    /// The lines of text Vision finds in a picture, top to bottom.
    nonisolated static func recognize(_ image: CGImage) throws -> String {
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.usesLanguageCorrection = true
        request.automaticallyDetectsLanguage = true
        // Prefer the app's language without requesting a language unavailable on this OS/runtime.
        // English remains available for mixed Hebrew/English notes, URLs and scanned documents.
        if let supported = try? request.supportedRecognitionLanguages() {
            let preferred = [NotebookLocalization.language, "he", "en"]
            let languages = preferred.compactMap { language in
                supported.first { $0 == language || $0.hasPrefix(language + "-") }
            }
            var seen = Set<String>()
            let unique = languages.filter { seen.insert($0).inserted }
            if !unique.isEmpty { request.recognitionLanguages = unique }
        }
        let handler = VNImageRequestHandler(cgImage: image)
        try handler.perform([request])
        guard let results = request.results else { throw RecognitionError.missingResults }
        return results.compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
    }

    /// What is written in a drawing, read from its strokes.
    nonisolated private static func handwriting(in picture: URL) async -> String? {
        guard let file = DrawingFile.read(picture: picture), !file.drawing.strokes.isEmpty else { return nil }
        let recognizer = PKStrokeRecognizer()
        await recognizer.updateDrawing(file.drawing)
        guard let text = await recognizer.indexableContent?.trimmingCharacters(in: .whitespacesAndNewlines), !text.isEmpty else { return nil }
        return text
    }

    nonisolated private func scan(_ job: Job, pages: [Int], version: Version, known: Record?, finished: [Int: String],
                                  recognize: (CGImage) throws -> String) -> Outcome {
        let document = PDFDocument(url: job.url)
        // The file may have changed during the power wait or while PDFKit opened it.
        guard (try? Self.version(of: job)) == version else { return .unchanged }
        guard let document else { return .attempted(version, nil) }
        guard !document.isLocked else { return .unchanged }
        let count = min(document.pageCount, Self.mostPages)
        let wanted = Set(pages.filter { (0..<count).contains($0) })
        let previous = known?.reading.text.components(separatedBy: "\u{0C}") ?? []
        var texts = Array(repeating: "", count: count)
        var done = finished
        for index in 0..<count where wanted.contains(index) {
            guard !Task.isCancelled else { return .unchanged }
            let old = index < previous.count ? previous[index] : ""
            // Only a disk partial lacks the real size. Within this launch even a blank success is in done.
            if known?.size == Self.partialSize, known?.modified == version.modified, !old.isEmpty {
                done[index] = old
            }
            if done[index] == nil, let page = document.page(at: index), let image = Self.render(page) {
                done[index] = try? recognize(image)
            }
            texts[index] = done[index] ?? old
        }
        let complete = wanted.isSubset(of: done.keys)
        let text = texts.joined(separator: "\u{0C}")
        if !complete && done.isEmpty && (known == nil || known?.reading.text == text) { return .attempted(version, nil) }
        let reading = PictureText(text, isHandwriting: false)
        return .attempted(version, reading, partial: complete ? nil : done)
    }

    /// A page as a picture about 2000 pixels on its longer side, on white.
    nonisolated private static func render(_ page: PDFPage) -> CGImage? {
        let box = page.bounds(for: .mediaBox)
        guard box.width > 0, box.height > 0 else { return nil }
        let scale = min(4, 2000 / max(box.width, box.height))
        let width = Int(box.width * scale), height = Int(box.height * scale)
        guard let context = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0,
                                      space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
        context.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
        context.fill(CGRect(x: 0, y: 0, width: width, height: height))
        context.scaleBy(x: scale, y: scale)
        context.translateBy(x: -box.minX, y: -box.minY)
        page.draw(with: .mediaBox, to: context)
        return context.makeImage()
    }

    // MARK: - Search and the disk

    /// Hands what was read to search: soon after the first file, then at most every few seconds, as each new set makes
    /// search's corpus again.
    private func changed() {
        unsaved += 1
        if unsaved >= 50 { save() }
        guard !publishScheduled else { return }
        publishScheduled = true
        DispatchQueue.main.asyncAfter(deadline: .now() + (queue.isEmpty ? 0.3 : 8)) { [weak self] in
            self?.publishScheduled = false
            self?.publish()
        }
    }

    private func publish() {
        guard isEnabled else { return }
        index?.recognized = records.mapValues(\.reading)
    }

    private func save() {
        unsaved = 0
        guard let storeURL else { return }
        let list = records.mapValues { [$0.modified, $0.partial ? Self.partialSize : $0.size, $0.reading.text, $0.reading.isHandwriting] as [Any] }
        guard let data = try? PropertyListSerialization.data(fromPropertyList: list, format: .binary, options: 0) else { return }
        writes.async {
            try? FileManager.default.createDirectory(at: storeURL.deletingLastPathComponent(), withIntermediateDirectories: true)
            try? data.write(to: storeURL, options: .atomic)
        }
    }

    nonisolated private static func load(_ url: URL) -> [String: Record]? {
        guard let data = try? Data(contentsOf: url),
              let list = try? PropertyListSerialization.propertyList(from: data, format: nil) as? [String: [Any]] else { return nil }
        var records: [String: Record] = [:]
        for (key, values) in list where values.count == 4 {
            guard let modified = values[0] as? Double, let size = values[1] as? Int, let text = values[2] as? String,
                  let handwriting = values[3] as? Bool else { continue }
            records[key] = Record(modified: modified, size: size, reading: PictureText(text, isHandwriting: handwriting), partial: size == partialSize)
        }
        return records
    }

    #if DEBUG
    /// What it is doing, for the debug remote.
    var status: String {
        "enabled=\(isEnabled) loaded=\(isLoaded) queued=\(queue.count) reading=\(worker != nil) read=\(readCount) kept=\(records.count)"
    }

    /// What was read in a file, for the debug remote.
    func text(for key: String) -> String? { records[key]?.reading.text }
    #endif
}
