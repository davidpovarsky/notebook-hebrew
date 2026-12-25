import Foundation
import NotebookKit
import OtzariaSharedCorpus
import OtzariaSharedZayit
import PinkhaSharedTorah
import Synchronization
import TorahInspectorCore
import TorahInspectorUI
#if os(iOS)
import UIKit
#endif

public enum NotebookTorahCorpusError: LocalizedError, Equatable, Sendable {
    case notInstalled, noAccess, folderNotConnected, notACorpusFolder, updating, incompatible, damaged
    case interrupted, unreadable, maayanotMissing, badLink, anotherBook

    public var errorDescription: String? {
        switch self {
        case .notInstalled:
            String(localized: "The \(NotebookNames.library) isn't on this device yet. Download it in \(NotebookNames.libraryApp).", bundle: .module)
        case .noAccess:
            String(localized: "This build of Notebook has no access to the library shared with \(NotebookNames.libraryApp).", bundle: .module)
        case .folderNotConnected:
            String(localized: "No \(NotebookNames.library) folder is connected. Choose one in Settings › \(NotebookNames.library).", bundle: .module)
        case .notACorpusFolder:
            String(localized: "Choose the folder that contains the “Otzaria” folder with the installed library.", bundle: .module)
        case .updating:
            String(localized: "The \(NotebookNames.library) is being updated. Try again when the update is done.", bundle: .module)
        case .incompatible:
            String(localized: "The installed \(NotebookNames.library) doesn't match this version of Notebook. Update both apps.", bundle: .module)
        case .damaged:
            String(localized: "The installed \(NotebookNames.library) is damaged. Repair it in \(NotebookNames.libraryApp).", bundle: .module)
        case .interrupted:
            String(localized: "Reading the \(NotebookNames.library) was interrupted. Try again.", bundle: .module)
        case .unreadable:
            String(localized: "The \(NotebookNames.library) couldn’t be opened. Try again.", bundle: .module)
        case .maayanotMissing:
            String(localized: "\(NotebookNames.libraryApp) isn't installed on this device.", bundle: .module)
        case .badLink:
            String(localized: "This link doesn’t lead to a source in a library on this device.", bundle: .module)
        case .anotherBook:
            String(localized: "The book this link was made for isn’t at its place in the installed library.", bundle: .module)
        }
    }

    /// Why something couldn't be done, in the app's language, for errors that say so; nil for the rest. The source
    /// packages' own descriptions are English only.
    static func message(for error: any Error) -> String? {
        switch error {
        case let error as TorahCorpusAccessError: Self(error).errorDescription
        case is TorahProviderError, is TorahError: TorahStrings.message(for: error, locale: NotebookLocalization.locale)
        case is CancellationError: interrupted.errorDescription
        default: (error as? any LocalizedError)?.errorDescription
        }
    }

    init(_ error: TorahCorpusAccessError) {
        switch error {
        case .appGroupUnavailable, .invalidPath: self = .noAccess
        case .missing: self = .notInstalled
        case .staleGeneration, .leaseUnavailable: self = .updating
        case .incompatible, .checksumUnavailable: self = .incompatible
        case .corrupt: self = .damaged
        }
    }
}

/// The library Maayanot installs: texts and links in `seforim.db`, with its Zayit search index. Notebook opens that
/// one copy, read-only, through the original reader, manifest checks and leases; it never downloads or writes one.
public enum NotebookTorahCorpus {
    /// The search engine's binary has iPhone, iPad and Simulator slices only, and is in the build only when
    /// Tools/Torah/prepare-corpus.py prepared it. Without it texts and links still work.
    public static var hasSearchEngine: Bool { OtzariaSharedZayitRuntime.isNativeArtifactAvailable }

    /// A look at the manifests, for the order of the sources. Opening is what validates the library.
    static var isInstalled: Bool {
        // Asked on the main thread as the app opens, where a folder on a disk that isn't there must not be waited for.
        guard let paths = try? locate(mayMount: false) else { return false }
        return isInstalled(at: paths)
    }

    static func isInstalled(at paths: TorahCorpusPaths) -> Bool {
        [paths.databaseURL, paths.databaseManifestURL].allSatisfy { FileManager.default.fileExists(atPath: $0.path) }
    }

    @Sendable static func openInstalled() async throws -> PinkhaSharedCorpusRuntime {
        try await open(locate())
    }

    static func open(_ paths: TorahCorpusPaths,
                     withSearch: Bool = hasSearchEngine) async throws -> PinkhaSharedCorpusRuntime {
        let attribution = [TorahSourceAttribution(title: "אוצריא")]
        do {
            return try await NotebookTorahReading.run {
                if withSearch {
                    let original = try await OtzariaSharedZayitRuntime(paths: paths, attribution: attribution)
                    return PinkhaSharedCorpusRuntime(reader: original.reader,
                        registrations: try original.providerRegistrations().map(NotebookTorahReading.protecting),
                        availability: { try await NotebookTorahReading.run { try await original.availability() } },
                        retire: { await original.retire() })
                }
                // Nothing here opens the index, so there is no engine to validate it with. The access object still
                // checks the database's checksum and that its manifests belong together.
                let access = TorahCorpusAccess(paths: paths, leaseProvider: TorahCorpusFileLeaseProvider(),
                                               attribution: attribution, indexValidator: { _ in })
                _ = try await access.withSnapshot { $0.generation }
                let reader = OtzariaCorpusReader(access: access)
                return PinkhaSharedCorpusRuntime(reader: reader,
                    registrations: [NotebookTorahReading.protecting(
                        reader.providerRegistration(attribution: attribution[0]))],
                    availability: { try await NotebookTorahReading.run { try await access.availability() } },
                    retire: { await reader.retire() })
            }
        } catch let error as TorahCorpusAccessError {
            throw NotebookTorahCorpusError(error)
        } catch let error as NotebookTorahCorpusError {
            throw error
        } catch is CancellationError {
            throw CancellationError()
        } catch {
            // The source service keeps only an error's words, which here would be English.
            throw NotebookTorahCorpusError.unreadable
        }
    }

    // MARK: Where it is

    #if os(macOS)
    private static let folderKey = "NotebookTorahLibraryFolder"
    /// The chosen folder, its access kept for the run: once the folder panel's URL has stopped its access, no other URL
    /// to the folder gets it back (see `Location.keepAccess`).
    private static let folder = Mutex<URL?>(nil)

    /// Maayanot has no Mac app that shares an App Group, and asking for a group's folder there would bring up the
    /// question about other apps' data. The folder is one you choose.
    private static func locate(mayMount: Bool = true) throws -> TorahCorpusPaths {
        let folder = try Self.folder.withLock { open in
            if let open { return open }
            var isStale = false
            guard let bookmark = UserDefaults.standard.data(forKey: folderKey),
                  let url = try? URL(resolvingBookmarkData: bookmark, options: mayMount ? .withSecurityScope : [.withSecurityScope, .withoutMounting],
                                     bookmarkDataIsStale: &isStale) else {
                throw NotebookTorahCorpusError.folderNotConnected
            }
            _ = url.startAccessingSecurityScopedResource()
            if isStale { try? remember(url) }
            open = url
            return url
        }
        return try TorahCorpusPaths(rootURL: folder)
    }

    static func connect(_ chosen: URL) throws {
        _ = chosen.startAccessingSecurityScopedResource()
        guard let paths = try? TorahCorpusPaths(rootURL: chosen), isInstalled(at: paths) else {
            chosen.stopAccessingSecurityScopedResource()
            throw NotebookTorahCorpusError.notACorpusFolder
        }
        try remember(chosen)
        folder.withLock { $0 = chosen }
    }

    private static func remember(_ folder: URL) throws {
        let bookmark = try folder.bookmarkData(options: .withSecurityScope, includingResourceValuesForKeys: nil,
                                               relativeTo: nil)
        UserDefaults.standard.set(bookmark, forKey: folderKey)
    }
    #else
    private static func locate(mayMount: Bool = true) throws -> TorahCorpusPaths {
        do { return try .resolveAppGroup() }
        catch let error as TorahCorpusAccessError { throw NotebookTorahCorpusError(error) }
    }
    #endif
}

/// iOS ends an app that is suspended while it holds a file lock in a shared container (0xdead10cc), and every read
/// of the library holds the installer's locks. So a read asks for time to finish, and stops when that runs out.
enum NotebookTorahReading {
    static func run<Value: Sendable>(
        _ operation: @escaping @Sendable () async throws -> Value
    ) async throws -> Value {
        do {
            #if os(iOS)
            let task = Task { try await operation() }
            let time = await BackgroundTime { task.cancel() }
            let result = await withTaskCancellationHandler { await task.result } onCancel: { task.cancel() }
            await time.end()
            return try result.get()
            #else
            return try await operation()
            #endif
        } catch is CancellationError {
            // The read ran out of time; whoever asked didn't give up. As a cancellation nobody would be told, and the
            // source service would keep a cancelled opening for good, with Sefaria failing along with it.
            try Task.checkCancellation()
            throw NotebookTorahCorpusError.interrupted
        }
    }

    @Sendable static func protecting(_ original: TorahProviderRegistration) -> TorahProviderRegistration {
        TorahProviderRegistration(descriptor: original.descriptor,
            read: finishing(original.read), links: finishing(original.links),
            topics: finishing(original.topics), search: finishing(original.search))
    }

    /// Its types are written out: as closures inside the call above, the compiler gave up on them without saying why.
    private static func finishing<Request: Sendable, Value: Sendable>(
        _ read: (@Sendable (Request) async throws -> Value)?
    ) -> (@Sendable (Request) async throws -> Value)? {
        guard let read else { return nil }
        return { request in try await run { try await read(request) } }
    }

    #if os(iOS)
    @MainActor
    final class BackgroundTime {
        private var id = UIBackgroundTaskIdentifier.invalid

        /// `onExpiry` only cancels. Ending the time there too would let iOS suspend the app with the lock still held,
        /// which ends the app; a cancelled read lets go within the seconds iOS leaves, and then `run` ends the time.
        init(onExpiry: @escaping @MainActor @Sendable () -> Void) {
            id = UIApplication.shared.beginBackgroundTask(withName: "Torah library read", expirationHandler: onExpiry)
        }

        func end() {
            guard id != .invalid else { return }
            UIApplication.shared.endBackgroundTask(id)
            id = .invalid
        }
    }
    #endif
}
