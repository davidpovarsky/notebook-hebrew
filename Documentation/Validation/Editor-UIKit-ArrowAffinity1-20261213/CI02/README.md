# UIKit arrow affinity diagnostic — CI02 build passed, Native not started

Frozen source 14050a391cea4867a7d4b98644ee671a7238fdb7; corrected control b048276d5139c55c25d377d537e0b43c4a4a16be. GitHub run 49153652899, attempt 1, job 151206054068, runner 1000033775. The original arrow method, its assertions and 0.5 tolerance remain unchanged.

## Actual result

The original four-pin resolve passed in 27.259782 seconds. Build-for-testing passed in 462.249863 seconds, with four signature verifications, original resources and the unmodified generated xctestrun. This establishes BFT acceptance for the exact source 14050.

The original test process PID 18183, birth [1797190863, 635702], produced a zero-byte test.log and no XCTest starts before the original 360-second timeout. It received SIGTERM only in its own recorded process group, was reaped, and its group closed. Actual elapsed time including termination/reap was 414.324270417 seconds; this overrun is recorded, not represented as a 360-second actual duration. No diagnostic records were emitted, no assertion failure was observed, and Native remains NOT_RUN.

The separate sampler PID 18599, birth [1797191051, 2076], timed out and was terminated/reaped within its own group. Its actual duration was 18.501629834 seconds against a 15-second declared limit. It sent no signal to the native target and did not change the native timeout argument. The receipts do not establish the cause of the zero-output native timeout.

## Exact source, Products and closure

All 94 producer-index files, 13 frozen control hashes and 449 source inputs (9,039,445 bytes) were independently checked against exact Git blobs, modes, bytes and SHA256. All 319 Products, containing 253,721,781 logical bytes, were verified by size, mode and SHA256, including ZIP CRC and two separately identified original AppleDouble entries.

Products.zip is 81,365,199 bytes, SHA256 0867db07bd66b33c648d720e7547888d44236a6436248a3fa6cd3bf0c61e8698. Its manifest SHA256 is 0a2980bc222f519e75d4af9353020d610198505f034b9bf5d0dfc1322ea66b84. The four original dependency pins, descriptor 511d9646 and all signatures/resources were retained exactly.

QUALIFICATION-01.json SHA256 0ddd4fe037c0c3cb77a44db09bf1e24f18935a0ddfa224ccc9bf51068198c0fe joins all seven original phase children to their PID/birth, exit/reap and closed groups. Both actual GUI plist labels and their program paths match the corrected arrow namespace and the labels checked by the coordinator and independent closer. Two absence samples before and after owned-simulator return, simulator Shutdown, available original lock and unchanged source are preserved. Physical receipt 831cd60ac5fb1b2e843f7be05179e251bd4438c16631744b366367c0d68be7a1 is independently qualified. Next owned allocation is zero.

This result does not retrospectively repair the earlier control 980 CI01 GUI_UNLOAD_NOT_PROVEN limitation. Those original receipts and the source-review gap remain unchanged.

## Durable custody and continuation

Artifact 16693836945 is 84,466,340 bytes, SHA256 a01ba7a5d52f3e9a22f1bc810feab7b3348de4a4b1a4ab8a7f8bd42cdcfdddfe. Full job raw is 4,202,168 bytes, SHA256 995a0a8b8ab00dd82d6b0a3de79f1fab7e510acdfef68e53b12e14ca4e172101. The archive and Products remain protected under /mnt/development/projects/evidence/notebook-uikit-arrow-affinity1-ci-ilan-3ebed39c/label02/. This Git proof includes every original producer receipt, full job log, trigger/provider/custody records and the independent qualification.

The GCP custody worker PID 1242230 and its five command groups were independently absent twice; return receipt 813d7c7f records allocation zero without deleting retained data. The finite watcher PID 1222030 also completed and was independently absent twice, receipt 38412be2. Shared Mac allocations remained zero.

A reviewed continuation can requalify these exact Products and run the same one original method on a separate hosted VM. No repeated BFT, weakened assertions, expanded timeout, accepted-cohort rerun, old 301 custody restoration, whole-app acceptance or release result follows from this proof.
