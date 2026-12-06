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

    func testProviderErrorWinsOverStaleDownloadRequestAndRetryShowsProgress() {
        let failed = ICloudDownloadReading(local: false, downloading: false, downloadRequested: true, failed: true)
        XCTAssertEqual(failed.status(percent: 27, awaitingStart: false), .failed)
        XCTAssertEqual(failed.status(percent: 27, awaitingStart: true), .downloading(nil))

        let resumed = ICloudDownloadReading(local: false, downloading: true, downloadRequested: true, failed: true)
        XCTAssertEqual(resumed.status(percent: 29, awaitingStart: false), .downloading(0.29))
    }
}
