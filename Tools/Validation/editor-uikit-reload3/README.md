# Original reload UIKit acceptance using retained Products

This candidate reuses the exact original BFT from Actions run 49120504674,
commit 223829917ee884c8b4b639a18d20d2bd7aee477c, source
e19baef5cab62543cbc3f85a2faaaa0172adbcf4 (446 exact inputs).
That run passed resolve, compilation, six signatures and framework-resource
validation; zero tests executed because supplemental CI process identification
timed out while enumerating all simulator processes. Its native result remains
NOT_RUN. Its independent process, GUI and selected-simulator closure passed.

CI02 (run 49122707726, commit ac4dbcf6) requalified the retained build
successfully. Its supplemental coordinator polled launchctl every 0.5 seconds;
one eight-second timeout during simulator startup caused premature cleanup.
The original test process was interrupted after 159.348 seconds of its
unchanged 360-second budget. No test-case start or pass appears in its raw log.
Its independent closure remains CLOSURE_NOT_PROVEN: GUI labels were removed,
but a repeated SDK metadata query prevented simulator and final-state proof.
All 73 evidence files and the full provider log remain retained separately.

This repair waits for the exact original Darwin worker lifetime to disappear,
then reads the terminal GUI state once. The same label must be absent before
submission and again after bootout. A result receipt alone never proves exit.
The original native runner now runs without the supplemental ps callback:
its existing PROCESS and OWNED-PHASE-EXIT records provide the birth, reap and
group-closure evidence. Cleanup only signals a live group whose original
birth or previously recorded full-inventory witness still matches, with UID
checks and two final absence samples. Full inventory is used for physical
closure, not as an extra gate inside each original native phase.

The independent closer binds the immutable source, paths and owned UDID
without repeating Xcode SDK admission. Build/test admission still verifies
the exact Xcode and SDK. Native timeouts, source446, four pins, original
assertions and original runner bytes are unchanged. No failure is relabelled.

## Single new test-only admission

The pinned official download-artifact action retrieves artifact 16679172573
from the closed original run using read-only Actions permission. No credential
is passed to native workers. The wrapper rechecks all 85 original evidence
files, source446, original BFT/zero-test/physical-closure receipts, every
member and mode of Products.zip (250 files, 237,928,841 logical bytes), and the
unchanged generated descriptor. It resolves and verifies the same four-pin
graph, extracts the retained archive into this run's own paths, then reruns
the original six strict/deep signature and framework resource checks.

Xcode 27.0 build27A266a, SDK27.0, and original iOS27 runtime build24A434/arm64
must match before admission. It never invokes build-for-testing. The
admission result is RETAINED_BUILD_QUALIFIED_TESTS_NOT_RUN, distinct from a
new compilation. Only the three original EditorSDKUIKitReloadUITests run,
once, through original test-without-building and unchanged xcresult/raw-log
qualification. The original runner file remains byte-identical52fb264b.

The existing standard public-repository xcode-27 runner, one serial phase,
2GiB work +512MiB RAM reserve, conservative3GiB preparation/2GiB test NEW
disk plus4GiB OS and512MiB margin, and all original bounded lifecycle steps
remain. Old managed Mac caches and historical missing301 custody are not
used. Mac1/Mac2 allocations are zero.

## Evidence retention

The original failed run, its 85 receipts, Products.zip and full raw log are
already verified in durable GCP custody under
/mnt/development/projects/evidence/notebook-reload-xcui3-ci-ilan-3ebed39c.
The full Actions artifact SHA256 is
995b133fa1fb6f2ba03fee6411ce2413b931f278d8b7bc1ffe63b58cced95dcc.
Products.zip SHA256 is
79baf980cb3c81d81235f46711db15dee76ebaa45c9a1f5a743e114b1c6693af.
All failed observations remain separate; no previous Native PASS is claimed.
This candidate is not triggered by its prepare branch. Its sole trigger is
test/notebook-reload-xcui3-ci-observer-20261213-ilan, after review and absence checks.
The new full output artifact must also be transferred to GCP before its
one-day provider retention expires.
