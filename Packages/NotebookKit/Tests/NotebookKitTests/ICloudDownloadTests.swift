import XCTest
@testable import NotebookKit

final class ICloudDownloadTests: XCTestCase {
    func testCloudFileTransitionsFromRemoteToDownloadingToLocal() {
        let remote = ICloudDownloadReading(local: false, downloading: false, downloadRequested: false, failed: false)
        XCTAssertEqual(remote.status(percent: nil, awaitingStart: false), .remote)
        XCTAssertEqual(remote.status(percent: nil, awaitingStart: true), .downloading(nil))

        let transfer = ICloudDownloadReading(local: false, downloading: true, downloadRequested: true, failed: false)
        XCTAssertEqual(transfer.status(percent: 37, awaitingStart: false), .downloading(0.37))
        XCTAssertEqual(transfer.status(percent: nil, awaitingStart: false), .downloading(nil))
        XCTAssertEqual(transfer.status(percent: 120, awaitingStart: false), .downloading(nil))

        let ready = ICloudDownloadReading(local: true, downloading: false, downloadRequested: true, failed: false)
        XCTAssertEqual(ready.status(percent: 100, awaitingStart: false), .local)
    }

    func testTheFilesOwnTransferSaysHowFarItIsWhereICloudsSearchDoesNot() {
        let transfer = ICloudDownloadReading(local: false, downloading: true, downloadRequested: true, failed: false)
        XCTAssertEqual(transfer.status(transferred: 0.4, percent: nil, awaitingStart: false), .downloading(0.4))
        XCTAssertEqual(transfer.status(transferred: 0.4, percent: 10, awaitingStart: false), .downloading(0.4))
        XCTAssertEqual(transfer.status(transferred: .nan, percent: 10, awaitingStart: false), .downloading(0.1))
    }

    func testAStoppedDownloadShowsTheCloudWhileICloudStillCallsItRequested() {
        let lingering = ICloudDownloadReading(local: false, downloading: true, downloadRequested: true, failed: false)
        XCTAssertEqual(lingering.status(percent: 50, awaitingStart: false, stopping: true), .remote)

        let finished = ICloudDownloadReading(local: true, downloading: false, downloadRequested: false, failed: false)
        XCTAssertEqual(finished.status(percent: nil, awaitingStart: false, stopping: true), .local)
    }

    func testAFileWithItsContentsOnDiskIsLocalWhateverICloudStillSays() {
        func local(reported: Bool = false, status: Bool = true, ubiquitous: Bool = true, exists: Bool = true, regular: Bool = true, dataless: Bool) -> Bool {
            ICloudDownloadReading.isLocal(reportedLocal: reported, reportedStatus: status, ubiquitous: ubiquitous, exists: exists, regularFile: regular, dataless: dataless)
        }
        XCTAssertTrue(local(dataless: false), "iCloud still calls it not downloaded, but its contents are here")
        XCTAssertFalse(local(dataless: true))
        XCTAssertFalse(local(exists: false, regular: false, dataless: false), "an older placeholder: no file under its name yet")
        XCTAssertTrue(local(reported: true, regular: false, dataless: false), "a package iCloud calls current")
        XCTAssertFalse(local(regular: false, dataless: false), "a package is only down when iCloud says so")
        XCTAssertTrue(local(status: false, ubiquitous: false, dataless: false), "a file outside iCloud")
    }

    func testAFileThatCameDownStaysKnownAfterItsRowStopsWatching() {
        let down = URL(fileURLWithPath: "/notes/down.md"), away = URL(fileURLWithPath: "/notes/away.md")
        let shown = URL(fileURLWithPath: "/notes/shown.md"), coming = URL(fileURLWithPath: "/notes/coming.md")
        let statuses: [URL: ICloudDownloadStatus] = [down: .local, away: .remote, shown: .remote, coming: .downloading(0.5)]
        XCTAssertEqual(ICloudDownloadStatus.kept(statuses, watched: [shown]), [down: .local, shown: .remote])
        XCTAssertEqual(ICloudDownloadStatus.kept(statuses, watched: [shown], limit: 1), [shown: .remote], "never more than a few thousand")
    }

    func testProviderErrorWinsOverStaleDownloadRequestAndRetryShowsProgress() {
        let failed = ICloudDownloadReading(local: false, downloading: false, downloadRequested: true, failed: true)
        XCTAssertEqual(failed.status(percent: 27, awaitingStart: false), .failed)
        XCTAssertEqual(failed.status(percent: 27, awaitingStart: true), .downloading(nil))

        let resumed = ICloudDownloadReading(local: false, downloading: true, downloadRequested: true, failed: true)
        XCTAssertEqual(resumed.status(percent: 29, awaitingStart: false), .downloading(0.29))
    }
}
