# Callback package compilation and artifact qualification — 11 December 2026

## Actual outcome

The existing package build-for-testing completed successfully on Mac1 at 07:51:05 UTC. Its first artifact verifier then failed because the generated non-UI XCTest descriptor listed a bare `NotebookKit` product path which does not exist. That failed result remains unchanged. A separately reviewed, receipt-bound continuation qualified the existing products at 08:05:30 UTC without recompiling, copying dependency caches, editing the descriptor, booting a simulator, or executing a test.

The continuation's external closure finished at 08:06:44.909616 UTC: all four recorded PIDs and 17 command process groups were absent in two observations more than five seconds apart; both operation and workspace locks were free. Its future 1 GiB disk / .5 GiB RAM allocation was returned. Original and preserved products remain retained.

The two focused iOS callback cases have **not run at this checkpoint**. A subsequent fresh pre-entry census refused admission before creating the native evidence namespace: a new Otzaria Xcode producer had entered the host. No simulator was created, no test was dispatched, and no foreign process was signalled.

## Source and production equivalence

The test candidate is `907a4210b528395c3333ba3d0189d045d87182a0`, with 710 inputs and manifest SHA-256 `59ab99425454f8a4f730d02f5f52f0f56b895a3a265e29d967325daf8b558393`. All 605 inputs outside NotebookKit Tests remain byte/mode identical to frozen product source `f0b1de974750e5430bdfc747a3568e60aaba4f57`. The 53 changed test files preserve the original 1,181 method names and their original assertions on applicable platforms. This is an explicit test-platform adaptation, not a claim that the complete source manifest is unchanged.

The exact two callback method bodies remain unchanged; their source file SHA-256 is `4f0350c9e15055f92d35a1c5ff5b8902af7e3fd6dc01eecc87dc2c195a3a3c13`. The shipping NotebookKit library declaration remains `.dynamic`.

## Why the initial product-path check was incorrect

The original generated descriptor is unchanged:

- Path: `/Users/m1/caches/managed/derived/ef97e46173f1b841d8f5e040/Build/Products/NotebookKit-Package_NotebookKit-Package_iphonesimulator27.0-undefined_arch.xctestrun`.
- SHA-256: `600606ef689fae60fad7efa877b66b7b2c34c45c432f4ab7ee3b52987e899ffe`.
- It names one non-UI `NotebookKitTests` bundle with the Xcode `xctest` host. Its dependent product bookkeeping lists bare `NotebookKit` and the existing test bundle.

The actual generated test target links the module object directly. Both architecture link file lists contain the exact existing `NotebookKit.o`; that object is MH_OBJECT for arm64 and x86_64. The actual signed test executable defines 15,741 NotebookKit production symbols plus the callback test class, and its dynamic-load list contains no NotebookKit dependency. This describes the generated test target; it does not change or reinterpret the shipping package's dynamic product declaration.

The installed Xcode xctestrun manual identifies dependent product paths as bundle-ID lookup inputs for UI tests. Its exact hash is recorded in the linkage evidence. The narrow continuation accepts only this receipt-bound non-UI bookkeeping entry. It continues to require the actual test host, bundle, executable, object, architecture link lists, current descriptor, and complete product custody.

The real `PackageFrameworks/NotebookKit.framework` also exists. Both this framework and `NotebookKitTests.xctest` passed strict signature verification. No absent dynamic framework was accepted.

## Preserved actual receipts

| Receipt | SHA-256 |
| --- | --- |
| Original BFT07 BUILD-RESULT, actual exit 0 | `072766ab577bd17fc647600b969e9e16b4ed3fd49b457278cfeaf282127be296` |
| Original BFT07 BUILD.log | `54335e4a6c7c93c388d0e5783aba32bec5e83dbec3dd2299cc90f674ef888107` |
| Original BFT07 failed artifact RESULT | `3cb15df5a245e503660224925c8dc42996032c19bfc77b01582f6c5002950e55` |
| Original BFT07 physical closure | `819e4a8b69986ec66a59b8d5d781c3427f01e4f22f2fa406e669c7d07e096aae` |
| Descriptor/product readback | `166ad8ffb8b06f997d96f2ae69b8903152ff8d1191f899eda5101383f87fee52` |
| Static-object linkage readback | `2f90ddcd754e407ce5673a41986e74beaef97431c513333dcd805c276deab851` |
| Qualification RESULT, PASS | `fa5a74a60f824ec7936861a6ca679a69a8faedb58741a1bd54774fc54d0c5ff9` |
| Qualification external physical closure | `e5ad4faee82db582e7fd7f534c852cef570942cb1dd84210f35dc12a72677ec6` |
| Qualification ARTIFACT-CHECKS | `303800dbd4928218b11866fb6dff2112f6aac2ef4b8404c767e10ef486d79404` |
| Qualification PRODUCT-FILES | `81907ef7a4880e934d04c041c5849e27190ef09bdfd4cc93c4783caea71915bf` |
| Qualification mirror manifest | `bb9500abed57bcdefd62cb15b4a4da16b3029e08fdb0f5c561d1652f5ddc03c1` |
| Native pre-entry foreign producer refusal | `fbf419f94c282116c421b5441bc03507fd339e13f330dec7df0cdd453ed624d2` |

Original BFT07 entry evidence remains in `Evidence/Callback-BFT-07-Entry`. Additional terminal files are in `Evidence/Callback-BFT-07-Terminal`. The qualification mirror is `Evidence/Callback-BFT-07-Qualification-01`; it contains 82 exact original receipt/source/log files, 144,338 bytes, plus its mirror manifest. Actual product binaries are retained on Mac1 and are not claimed to be archived by this receipt mirror.

Original products contain 206 regular files, 582,578,443 logical bytes. The separately preserved product tree matches all 260 entries by bytes, modes and symlink targets. No original products, source caches, test logs or failure receipts were deleted.

## Executable continuation and next required acceptance

Reviewed v9 controller SHA-256: `c4d47a358768419d72f711a68fbdf2a2be8c9d92af340b90919a084d5f6c8bee`.

Prepared plan: `9e0fd5bcaccbf1ec42eddd65344d845f47f42ae4072d84dbe5f146aee7c2364a`; native plan: `f3af7823ee28ce76a6ce0004b6d9fb144f2dd4a4b49a34321ce81bdcb9696afc`; observer: `2ac271acac480dcf3c56f01d3eb4a0c06ebfc0326977920cb602aa26822dafea`. Root and the independent native reviewer approved the exact bounded continuation diff `6f374938000c09b1348f606d9b6cdf9588d2d62e051fa5ad61fc162b18b50526`.

Native mode verifies the original ef97 product tree and original descriptor hash; it does not re-resolve the static linkage proof against the preserved-copy path. It requires the four actual qualification/closure hashes above and separate fresh resource admission before creating one owned iPhone 18 Pro / iOS 27.0 device.

Only these existing serial cases are selected:

1. `NotebookKitTests/NotesSyncLiveControlTests/testLivePauseIntentForwardsExactFenceAndPropagatesFailure`.
2. `NotebookKitTests/NotesSyncLiveControlTests/testLiveCancelIntentOnlyForwardsRequestWithExactFence`.

Acceptance still requires exactly two actual passes, zero failures/skips/expected failures, actual descriptor/device/runtime binding, retained xcresult/log, source/product integrity, and external physical closure. Native bounds remain 1080 seconds for the test command, 1500 seconds for the whole operation, 60 seconds closure reserve; forecast 2 GiB new disk / 3 GiB client RAM plus operating and current peer margins. The RAM forecast is not a measured whole-simulator hard cap.

No repeat, retry or `-test-iterations 1` flag is present. These cases do not establish physical Live Activity controls or end-to-end Apple Notes ACK acceptance. The already accepted four original app UI cases remain accepted and were not rerun.
