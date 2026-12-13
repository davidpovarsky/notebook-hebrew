# SwiftBuild regression attempt 02: explicit retained toolchain

This is a source-only successor to the preserved failed first attempt. It sets the documented `SWIFT_EXEC` variable to the existing retained `usr/bin/swiftc`, authenticates that symlink and its already-pinned `swift-driver` target, and records the configured path and qualified identity in the worker result. The old worker neither changed nor recorded PATH or inherited SWIFT_EXEC, so this packet does not claim a historical PATH cause.

The new evidence directory ends in `tests43-3ffe18bd-02`; its unique transient unit ends in `-02.service`. The runtime admission remains false and all fresh clocks and the Root broadcast receipt remain null.

All six original tests, their exact selectors, the existing SwiftPM per-product invocation, product source 43, dependency 8397, administrative limits, whole 600 / active 540 / closure 60 clocks, hard service 2 GiB plus outside 0.25 GiB, and combined 1 GiB NEW are unchanged. The existing cgroup containment, two independent complete 5-second-separated return samples, zombie/known-birth checks and identity-qualified own-unit stop remain unchanged. There is no backend fallback, new dependency acquisition, source or manifest edit, runtime write, PATH or HOME change.

The original PREFLIGHT.json is historical provenance, not a fresh capacity or peer receipt. The PLAN/example retains its historical proposed values only; actual02 requires a fresh peer/capacity join and Root broadcast. Root accepted only the original attempt's prospective return. Its failed metadata and 18,063,360 retained bytes remain; the six regression assertions are still NOT_RUN.

The only new runtime-layout read was childless and read-only: swiftc inode 4493771 points to swift-driver inode 4477567, whose 36,934,880 bytes hash to the existing 4cf63a7c pin. Its exact source and provider bytes are retained here. No Swift binary or backend was invoked for this read.

Primary configuration provenance is the exact official swift-build swift-6.3.3-RELEASE Plugin.swift blob 971b24d1 supplied by Root, with supporting merged PR 589. SOURCE-PROOF.json distinguishes this code evidence from the actual first failure. This packet does not establish that a second test attempt succeeds.

The four full forward/inverse pairs and literal/JSON leaf records make every source/binding change reviewable. No original result is overwritten or relabeled.
