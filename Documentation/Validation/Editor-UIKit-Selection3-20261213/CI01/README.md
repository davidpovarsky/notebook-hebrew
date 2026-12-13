# Selection3 CI01 — hosted runner not acquired

Run49137364185 failed before execution. Its sole job151154147046 was cancelled
after fifteen minutes without acquiring a hosted runner. The original check
annotation states: “The job was not acquired by Runner of type hosted even after
multiple attempts”. The provider reports runner_id0, no steps and no artifacts.

Checkout, resolve, build-for-testing, all three original selection oracle cases,
and cleanup did not enter. Native is NOT_RUN; there is no assertion failure or
Apple physical-closure PASS. Source20df503b and control708885bd remain frozen.
All15 host methods and the three new selected assertions are unchanged.

provider/ preserves the complete provider responses and the HTTP404 job-log
retrieval. Its .log file is the API error response, not XCTest output. The
single-trigger receipt and an independent byte index are retained.

The separate GCP metadata watcher completed naturally without dispatching native
actions; its exact Linux process lifetime was independently absent twice.
WATCHER-RETURN applies only to that small observer, not an Apple test process.
A future Apple run requires actual runner capability and its own receipts.
