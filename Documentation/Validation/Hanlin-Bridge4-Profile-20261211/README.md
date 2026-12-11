# Original Hanlin bridge profile — 11 December 2026

Status: **original SDK installation and original read-only check passed; native bridge4 has not run.**

This is a reproducible dependency profile for the four original Notebook bridge root replacement tests. It is not runtime acceptance. Notebook source remains `0e9d25695cf784a193430e249d9b6714ce7d616c`, Hanlin remains the user-authorized isolated compatibility candidate `26c0541c1504760f64ffed58d8a1dbc3bff033ef`, and no product graph has been repinned.

## Actual result

The original installer completed at 02:58:09 UTC, exit 0 in 7.078 seconds. Its receipt contains exactly HanlinExternalBridge, HanlinExternalBridgeUI, HanlinAgentCore, HanlinHostContracts, and HanlinPlatformContracts. Binary and managed native target lists are empty. The generated manifest hashes were checked against the original receipt. Git HEAD is still 26c; the two expected generated manifest files are the only tracked changes.

The original read-only `--check` completed at 03:03:22 UTC, exit 0 in 1.163 seconds. Both phases have two-sample owned process/group absence and normal operation-lock closure. No native library build or test ran.

Notebook's 473 original package files were verified by SHA256 after reusing 463 unchanged files through APFS cloning and transferring a 92,160-byte original Git delta. The original Session15 and Workspace11 source, dependency checkouts, accepted products, and evidence remain intact.

## Exact producer tooling used

The historical 26c installer omitted the canonical NativeScript support manifest from its sparse bootstrap. Its original generator correctly refused that incomplete source graph. The existing producer commit `6315f47e8c49c544e35c591d1b8a98a9257cd377` adds that one bootstrap path and its regression test. The complete original tooling directory from that commit was used, with the target SDK lock still at 26c and the generator from the target SDK. No manual manifest, fake target, binary bypass, or test weakening was introduced. The producer's existing sparse-bootstrap regression passed once on GCP; it does not count as native bridge acceptance.

The earlier guard, entry-point, interpreter, and missing-manifest failures are preserved in the private raw packet. Existing Python 3.12 was used; no interpreter installation or host toolchain switch was needed.

## Remaining gate

Run the unchanged `NotebookBridgeRootReplacementTests` suite against this original selected-product profile through the native SwiftPM build, discovery, and test route in a separately admitted finite Apple window. Preserve the seven accepted Notebook/Torah dependency pins while resolving the additional original Hanlin dependencies. The four exact cases must each execute once without failure or skipping, followed by source/pin checks and physical process/lock closure.

This profile does not supply the producer's authenticated executable shared-conversation factory, session/host contract, live gateway credentials, or entitled local corpus. These gates remain open.

## Evidence custody

The private 40,605-byte archive contains 41 original proof files; its SHA256 is `83873f45d0a9b789e567a18ef3da29d5b061af15dcd72ac36c3f9bd6d1fb3fef`. It was copied to canonical GCP storage and all 41 hashes were restored and verified. The public proof contains only this lane's minimal installation, source, and closure receipts. The raw packet remains at `/mnt/development/projects/evidence/notebook-bridge4-profile-5d1c1ec6`.
