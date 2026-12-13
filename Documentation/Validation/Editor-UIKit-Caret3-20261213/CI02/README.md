# UIKit table caret — CI02 build acceptance and native startup timeout

## Observed result

Source eb9fd00f35a96b4775d5d25721c4a1aad9cee102 compiled successfully with the
original SDK27 build-for-testing command. BFT exited0 after459.738500833 seconds.
The original four signatures, framework resources and unmodified xctestrun
descriptor passed. The explicit XCTUnwrap of UIKeyCommand.action fixed the
actual optional-Selector compiler diagnostic retained in CI01.

The three exact original new caret/arrow methods were selected, but no case
started. xcodebuild test-without-building produced a0-byte test.log and no
Tests.xcresult before the original360-second deadline. Its original bounded
wait records362.336119791 seconds including cleanup, exit-15, SIGTERM to its
owned PID/PG17795 lifetime only, child reaped and group closed. This is
NATIVE NOT_RUN, not an assertion failure and not native acceptance. No
supplementary startup diagnostic was added to the frozen692 controller.
The internal reason for the stall remains UNPROVEN.

Shutdown exited0. The independent physical-close step completed at
2026-12-13T16:42:57.641054Z, with both GUI labels absent, two process-absence
observations before and after native state return, source448 and pins
unchanged, the owned existing iPad Shutdown, the original local lock free
and next allocation0. PHYSICAL-CLOSURE does not erase the failed native
attempt or its original deadline signal.

## Exact execution and custody

Control6924125af348e151a8cc7a419f30c691feb06f7f ran as
49132463867 / job151138520410 on GitHub Actions1000033691.
The source remains separate from the new selection-handle candidate.

Provider artifact16685396988 is retained on GCP:

/mnt/development/projects/evidence/notebook-uikit-caret3-ci-ilan-3ebed39c/artifact-16685396988.zip
/mnt/development/projects/evidence/notebook-uikit-caret3-ci-ilan-3ebed39c/artifact-16685396988/Products.zip

The provider ZIP is84296934 bytes, SHA256
9d9cff8a119c1a968e4357737333c14a47b714eb353792600255ae8dac1819e6.
All89 indexed raw receipts were verified by exact size and SHA256.
EVIDENCE-INDEX paths are relative to native/ here and evidence/ in the
provider artifact; indexSHA256 is
2aae47b97b17f3bca1543719b5984aa4ae2143030f2153fde03bad15125e5a64.

The successful BFT's Products.zip is81230222 bytes, SHA256
c37f5af4e20f9b65cdf7960845653e9e1143ee47b9b83e44c058c6b418fecfc8.
All319 files (253149698 logical bytes) were verified by mode, size, hash
and ZIP CRC. ManifestSHA256:
ef7c48c1005d7585d61a92654f72fc8ae0daaf8555cc8e54309adfe312f7d636.
These are qualified current BFT products, unlike CI01's preserved partial244.
A separately reviewed test-only continuation can reuse them without rebuilding
the same code, after all original admission checks.

The complete build xcresult, original raw receipts, failed RESULT, native
process exit, full provider log, trigger and GCP custody report are retained.
No accepted reload3, serialized3, unit5, direction3 or Kit141 was repeated.
Physical-device, release and historically missing301 gates remain separate.
