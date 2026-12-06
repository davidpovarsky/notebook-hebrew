import Foundation

enum ICloudDownloadStatus: Equatable, Sendable {
    case remote, downloading(Double?), local, failed
}

struct ICloudDownloadReading: Sendable {
    let local: Bool
    let downloading: Bool
    let downloadRequested: Bool
    let failed: Bool

    func status(percent: Double?, awaitingStart: Bool) -> ICloudDownloadStatus {
        if local { return .local }
        if awaitingStart && !downloading { return .downloading(nil) }
        if failed && !downloading { return .failed }
        if downloading || downloadRequested {
            let fraction = percent.flatMap { $0.isFinite && (0...100).contains($0) ? $0 / 100 : nil }
            return .downloading(fraction)
        }
        return .remote
    }
}

#if os(iOS)
import Observation

/// Live availability for visible iCloud rows. Folder listings still provide the initial state.
@MainActor @Observable
final class ICloudDownloads {
    private(set) var statuses: [URL: ICloudDownloadStatus] = [:]
    @ObservationIgnored private var visible: [URL: Int] = [:]
    @ObservationIgnored private var starting: [URL: ContinuousClock.Instant] = [:]
    @ObservationIgnored private var poll: Task<Void, Never>?
    @ObservationIgnored private var query: NSMetadataQuery?
    @ObservationIgnored private var queryURLs: Set<URL> = []

    func status(for url: URL) -> ICloudDownloadStatus? { statuses[url.standardizedFileURL] }

    func observe(_ url: URL) {
        let key = url.standardizedFileURL
        visible[key, default: 0] += 1
        startPolling()
    }

    func stopObserving(_ url: URL) {
        let key = url.standardizedFileURL
        guard let count = visible[key] else { return }
        if count > 1 { visible[key] = count - 1 }
        else { visible[key] = nil }
        discardUnobserved()
    }

    func download(_ url: URL) {
        let key = url.standardizedFileURL
        guard starting[key] == nil else { return }
        if case .downloading = statuses[key] { return }
        starting[key] = .now.advanced(by: .seconds(6))
        statuses[key] = .downloading(nil)
        startPolling()
        Task { [weak self] in
            let accepted = await Task.detached(priority: .userInitiated) {
                do { try FileManager.default.startDownloadingUbiquitousItem(at: key); return true }
                catch { return false }
            }.value
            guard !accepted, let self else { return }
            // A coalesced provider request can already have completed by the time an error arrives.
            if statuses[key] != .local { statuses[key] = .failed }
            starting[key] = nil
            discardUnobserved()
        }
    }

    private func startPolling() {
        guard poll == nil else { return }
        poll = Task { [weak self] in
            while !Task.isCancelled, self != nil {
                await self?.refresh()
                try? await Task.sleep(for: .milliseconds(800))
            }
        }
    }

    private func discardUnobserved() {
        let tracked = Set(visible.keys).union(starting.keys)
        statuses = statuses.filter { tracked.contains($0.key) }
        guard tracked.isEmpty else { return }
        poll?.cancel()
        poll = nil
        updateQuery(for: [])
    }

    private func refresh() async {
        let tracked = Set(visible.keys).union(starting.keys)
        let readings = await Task.detached(priority: .utility) {
            Dictionary(uniqueKeysWithValues: tracked.map { ($0, Self.read($0)) })
        }.value
        guard !Task.isCancelled else { return }
        let stillTracked = Set(visible.keys).union(starting.keys)
        let now = ContinuousClock.now
        let active = Set(readings.compactMap { url, reading -> URL? in
            guard stillTracked.contains(url), !reading.local,
                  reading.downloading || reading.downloadRequested || starting[url].map({ $0 > now }) == true
            else { return nil }
            return url
        })
        updateQuery(for: active)
        let percentages = reportedPercentages()
        var next = statuses
        for (url, reading) in readings where stillTracked.contains(url) {
            let awaitingStart = starting[url].map { $0 > now } ?? false
            let status = reading.status(percent: percentages[url], awaitingStart: awaitingStart)
            if reading.local || reading.downloading || reading.downloadRequested || !awaitingStart {
                starting[url] = nil
            }
            // Retain a failed start until the user retries or the provider reports a new transfer.
            if next[url] == .failed, status == .remote { continue }
            next[url] = status
        }
        let trackedNow = Set(visible.keys).union(starting.keys)
        next = next.filter { trackedNow.contains($0.key) }
        if next != statuses { statuses = next }
        if trackedNow.isEmpty { discardUnobserved() }
    }

    private func updateQuery(for urls: Set<URL>) {
        guard urls != queryURLs else { return }
        query?.stop()
        query = nil
        queryURLs = urls
        guard !urls.isEmpty else { return }
        let metadata = NSMetadataQuery()
        metadata.operationQueue = .main
        metadata.searchScopes = [
            NSMetadataQueryUbiquitousDocumentsScope,
            NSMetadataQueryAccessibleUbiquitousExternalDocumentsScope,
        ]
        metadata.predicate = NSCompoundPredicate(orPredicateWithSubpredicates: urls.map {
            NSPredicate(format: "%K == %@", NSMetadataItemPathKey, $0.path)
        })
        if metadata.start() { query = metadata }
    }

    private func reportedPercentages() -> [URL: Double] {
        guard let query, !query.isGathering else { return [:] }
        query.disableUpdates()
        defer { query.enableUpdates() }
        var result: [URL: Double] = [:]
        for case let item as NSMetadataItem in query.results {
            guard let url = item.value(forAttribute: NSMetadataItemURLKey) as? URL,
                  let percent = item.value(forAttribute: NSMetadataUbiquitousItemPercentDownloadedKey) as? NSNumber
            else { continue }
            result[url.standardizedFileURL] = percent.doubleValue
        }
        return result
    }

    nonisolated private static func read(_ url: URL) -> ICloudDownloadReading {
        let fresh = URL(fileURLWithPath: url.path)
        let values = try? fresh.resourceValues(forKeys: [.isUbiquitousItemKey, .ubiquitousItemDownloadingStatusKey,
            .ubiquitousItemIsDownloadingKey, .ubiquitousItemDownloadRequestedKey, .ubiquitousItemDownloadingErrorKey])
        let status = values?.ubiquitousItemDownloadingStatus
        let local = status == .current || status == .downloaded ||
            (status == nil && values?.isUbiquitousItem != true && FileManager.default.fileExists(atPath: fresh.path))
        return ICloudDownloadReading(local: local, downloading: values?.ubiquitousItemIsDownloading == true,
                       downloadRequested: values?.ubiquitousItemDownloadRequested == true,
                       failed: values?.ubiquitousItemDownloadingError != nil)
    }
}
#endif
