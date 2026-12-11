# Mounted14 original build qualification — 2026-12-11

The original build-for-testing passed in 199.303 seconds on Mac2 with Xcode 27.2 and the exact c2236bc6 Notebook / 4391d7f2 Hanlin source. All 2,144 inputs and 24 dependency pins were unchanged. The three original binaries were arm64; strict signatures, resources and the generated test descriptor passed.

The first build-settings phase failed before compilation because its generic iOS Simulator destination was incorrectly expected to report ONLY_ACTIVE_ARCH=YES. The reviewed correction requires ARCHS=arm64, ONLY_ACTIVE_ARCH=NO, CURRENT_ARCH=undefined_arch and iphonesimulator. It preserves the original commands, post-build architecture/signature/resource checks, test source, pins, timeouts and all 14 declared methods. Original failed evidence remains in the raw archive.

This packet contains the exact executed recovery runner and evidence. Paths and ownership are bound to that actual run; future executions require their own truthful owner/path binding and fresh admission. Independent physical closure verified eight known PIDs and five process groups absent twice, both owned locks available and the GUI job without a PID, exit 0. The 6 GiB disk / 3 GiB RAM forecast was returned.

Native14 remains NOT_RUN. This build does not satisfy the existing original59 prerequisite and does not permit a bypass of the original test-without-building admission. No product merge or TestFlight release was performed.

The complete 71-file raw packet, including the first failure and original xcresult, is preserved at the path and digest in INDEX.json. It was freshly restored and hash-verified on GCP. No remote encrypted-archive success is claimed.
