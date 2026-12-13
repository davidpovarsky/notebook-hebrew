# Original full SDK producer and isolated actor correction

The unchanged 621ab8ce original locked-input producer ran as 49130204942.
It prepared native assets, then failed the actual app compile with 18 Swift
actor-isolation diagnostics in ChatView.consumeOriginalResponse.
The original 23,365,490-byte job log is preserved losslessly here as gzip;
its uncompressed SHA-256 is c7e9cf131af0c7720a8db8950595509c1a3259877e4c62779c9d57c16913e652.
All earlier result/failure receipts remain unchanged.

The isolated producer successor 8b23f24f22ec27474c7acdbdc549b71e811284ec
adds exactly @MainActor to that local helper. It preserves the original
displayed task, cancellation, turn lease, guards and producer-tail behavior.
Its Swift syntax and independent source review passed; Apple compilation
has not been observed.

Original workflow run 49136308144 accepted all locked inputs and its planner
passed. The device job 151150926572 was never acquired: runner_id 0, no
steps, and cancelled after 15 minutes with the original provider annotation
'The job was not acquired by Runner of type hosted even after multiple attempts'.
This is NOT_ENTERED for Apple compile, not a compile failure or PASS.
A background observer request was independently rejected before execution
because its requested provider timeout exceeded 3600 seconds; that raw
provider receipt is retained and was not an Apple execution.

The prepared native artifact from the failed 621 run remains in original
GCP custody with its complete byte qualification. Its 291,527,464-byte ZIP
SHA-256 is f8205ef2b50bdf3f1a93ef7c5a74e328a0f40d3101a3bd4be2bf417ca28bd246.
It is not publication-qualified. No failed-run publisher was triggered.
No current full20 installation, Notebook full-app compile, native test,
final integration or TestFlight result is claimed by this package.
