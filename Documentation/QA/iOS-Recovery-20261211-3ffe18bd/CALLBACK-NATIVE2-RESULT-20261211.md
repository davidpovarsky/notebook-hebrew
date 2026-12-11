# Actual iOS Pause/Cancel callback acceptance — 11 December 2026

## Accepted result

One original focused native run passed on Mac1. Both existing iOS-only callbacks actually executed on a fresh owned iPhone 18 Pro simulator, iOS 27.0 / 24A434 / arm64. The xcresult reports exactly two tests passed, zero failures, zero skipped tests and zero expected failures.

| Original test | Actual outcome |
| --- | --- |
| `testLiveCancelIntentOnlyForwardsRequestWithExactFence` | PASS, 0.053 seconds |
| `testLivePauseIntentForwardsExactFenceAndPropagatesFailure` | PASS, 0.005 seconds |

The method bodies, selectors and assertions were not modified. The test source file remains SHA-256 `4f0350c9e15055f92d35a1c5ff5b8902af7e3fd6dc01eecc87dc2c195a3a3c13`. These are actual iOS executions, not the earlier macOS build which compiled out the iOS-only bodies.

The controller accepted the strict summary, exact device/runtime, source and product integrity, then shut down the owned simulator. Overall RESULT is PASS. External physical closure subsequently verified every recorded process/process group absent twice, both locks free and the exact device Shutdown.

## Exact source and product binding

The executed test-platform source is `907a4210b528395c3333ba3d0189d045d87182a0`, manifest `59ab99425454f8a4f730d02f5f52f0f56b895a3a265e29d967325daf8b558393`, 710 inputs. The explicit platform adaptations retain all 605 inputs outside NotebookKit Tests byte/mode identical to frozen f0 production source. Production equivalence receipt: `f1786f47d23f0c6cf5cfd3b12097dfe533b8e8131b7450637b3831f8b43441a6`. The complete test-source manifest is intentionally distinct from f0.

The native phase used the original qualified ef97 products with `test-without-building`. No compilation, descriptor edit, assertion change, test retry, automatic successor or simulator erase was performed. Existing source/package pins, the prior accepted app products, and the actual callback product tree all remained unchanged.

The original generated descriptor SHA-256 is `600606ef689fae60fad7efa877b66b7b2c34c45c432f4ab7ee3b52987e899ffe`. Qualification prerequisites were bound exactly:

- RESULT: `fa5a74a60f824ec7936861a6ca679a69a8faedb58741a1bd54774fc54d0c5ff9`.
- External closure: `e5ad4faee82db582e7fd7f534c852cef570942cb1dd84210f35dc12a72677ec6`.
- ARTIFACT-CHECKS: `303800dbd4928218b11866fb6dff2112f6aac2ef4b8404c767e10ef486d79404`.
- PRODUCT-FILES: `81907ef7a4880e934d04c041c5849e27190ef09bdfd4cc93c4783caea71915bf`.

The generated non-UI test target's direct object linkage is documented separately in `CALLBACK-BFT-07-QUALIFICATION-20261211.md`. The shipping NotebookKit package declaration remains dynamic, and the actual framework and test bundle signature checks remain accepted.

## Actual execution and closure

Root's renewed finite coordination was `msg-f9efdb5d5caf4b34a014b1b9b34c507e`. Fresh admission SHA-256: `c2f9fb429da9aa548ddbe78b7b8fbd5fd208fa79e815251b58be85732c9150a9`. It accounted for the declared ordinary/Inspector metadata allocations and actual host headroom.

The prior unentered attempt was preserved as a read-only refusal when a new Otzaria compiler appeared. Its known eight PIDs/five PGs were later naturally absent in two observations 49.879 seconds apart. That observation did not claim ownership, source/lease handback, lock release, or permission to touch Otzaria. Watch summary SHA-256: `5d0a4c82c451606c9ab61c395cf4de9b9bae153d8e5250df7ac93efdfb1f8b63`.

The actual native run entered once at 08:32:49.952516 UTC through the established strict SSH route and normal m1 Aqua launcher. This route has no provider background-job ID. Recorded identities: transport 67614, launcher 67615, wrapper 67616, controller 67617; managed test 68103, Xcode 68112.

The owned device is `DE7F2C71-770B-4613-AA0F-FE0D7F49B190`, named `Notebook-PRO02-Callbacks-iPhone-3ffe18bd-01`. Its first boot completed in approximately 45 seconds. The original test command ran from 08:33:38.681631 to 08:35:19.385138 UTC; original assertions passed at approximately 08:34:24 UTC. The controller finished PASS at 08:35:29.313983 UTC, and the wrapper exited 0 at 08:35:29.345763 UTC.

All original limits remain: 1080-second test command, 1500-second whole phase, 60-second closure reserve, original 240/300-second test allowances, serial testing and one simulator destination. No invalid repetition flag was introduced. The 3 GiB RAM value remains a client-phase forecast, not a claimed measurement or hard cap for every simulator service.

External closure completed at 08:37:10.928906 UTC. All **32 recorded PIDs and 28 PGs** were absent in two observations 5.00434425 seconds apart. Both operation/workspace locks were free. Managed ef97 lease was finished with exit 0 and remained stable during closure. The exact device was Shutdown. Source and accepted app product mismatch arrays were empty.

The future 2 GiB new-disk / 3 GiB RAM allocation was handed back. The owned device's 1,461,993,472-byte data directory and all evidence/products remain retained. At closure the actual Data volume had 7,424,962,560 bytes available; memory free estimate was 48% of 16 GiB and pressure was 1. No cleanup or foreign process action was used to obtain this result.

## Primary evidence

Mac evidence root:

`/Users/m1/builds/notebook-sync-quality-d2f85ca0/recovery-3ffe18bd/ios-callback-native-01`

Exact GCP receipt and complete xcresult mirror:

`/mnt/development/projects/evidence/notebook-pro02-recovery-3ffe18bd/ios-callback-native-01`

| File | SHA-256 |
| --- | --- |
| RESULT.json | `d479b08e965bb08f0b31085e7f8cd30b3af2a90470bfe4ba1bbd2fdd54e4423d` |
| TEST-SUMMARY.json | `234d93d285de657b604bcc3f877387d27f4030b8f0d78a473fe7bfb6bf78135b` |
| TEST-RESULT.json | `df82ef1b5286de2046aab5233587f1edf5e7dd4af0405c85ae412e883e8878a9` |
| test.log | `5b2a46e8c81827543e6839deee5211bfa6db0b38b336ea62de9a8e2eef1bf5f6` |
| PHYSICAL-CLOSURE.json | `a3ac1e2c0069c650fa6ebb4b55c094c30197f36ffb3407c033784e3bc0254dcc` |
| DEVICE-SHUTDOWN.json | `37b69529b0e338ac64a56b231c0aefd3fbe9bad4f2b92d1e268e28b46a748b60` |
| LAUNCH-RESULT.json | `af5ea1110c1c59deebc817c5ef368753eab799b12b30795788a03c25ffd2ed01` |
| Managed lease snapshot in closure | `b6ba4d754f9f532cfd00d9f4d2faa3f4ba014b1ace29f18e0c97cfcc730938bf` |
| XCRESULT-FILES.json | `9d9523a95b5a49d9f07181b2153b6c076eace80d60ba41a03063c3320ef0b20b` |
| MIRROR-TERMINAL.json | `9f2dd8d759efebe555ec69e0a282d4b7d4e375206ba77235fa750d12ce40d9ab` |

The mirror preserves 167 regular receipt/xcresult files, 817,688 bytes, with exact hashes/modes. The complete xcresult is 525,889 bytes across 44 entries and remains on both Mac1 and GCP. This is an exact file mirror, not an archive/restore claim. Git retains the text receipts and the complete xcresult file manifest under `Evidence/Callback-Native-01`; the raw xcresult is retained at the paths above.

## Scope that remains open

This closes the previously identified iOS-only Pause/Cancel exact-fence and error-propagation boundary gap. The prior four original app UI cases remain accepted and were not repeated.

This result does not establish actual physical Live Activity taps, full Apple Notes import/ACK/outbox acceptance, S11 device acceptance, the whole 54-scenario matrix, long-duration soaks, or a new TestFlight upload. Those scopes retain their existing independent evidence and open gates. No historical compiler, setup or artifact-verifier failure was rewritten as a pass.
