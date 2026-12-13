# Caret3 CI03 — hosted runner not acquired

This is a provider allocation failure, not a Native assertion failure.
Run49136887074 ended failure; job151152593234 ended cancelled after fifteen
minutes without acquiring a hosted runner. The original check annotation states:
“The job was not acquired by Runner of type hosted even after multiple attempts”.

The provider reports runner_id0, no steps and no artifacts. Checkout, retained
Products admission, test-without-building, and cleanup never entered. No physical
closure PASS is asserted for a host that was never assigned. Native remains
NOT_RUN. The successful CI02 build and its319 retained Products are unchanged.

All provider response bytes, the failed HTTP404 job-log retrieval, and the
original single-trigger receipt are preserved here. The .log file inside
provider/ contains the HTTP error response, not XCTest output. PROVIDER-INDEX.json
indexes these bytes independently; the index is not an Apple build/test receipt.

The frozen source eb9fd00f, control a2ced725, original three test assertions and
360-second deadline are unchanged. A future continuation must be recorded as a
new attempt after actual runner capacity is available. CI01/CI02 remain intact.
