# Notebook 1.5.2 / 2026121101 — actual publication recovery

The original validation and upload tool completed successfully once on Mac1 on 11 December 2026. The immutable release candidate is `6f7646b1b3cd7c9e177f8d32a2b36ce95f931dc9`; the exported signed IPA is 38,558,004 bytes, SHA-256 `e5bbf058427080f2a2d3dc261e082b36f22ebf879ca79169381c779c96a3d616`.

## Verified TestFlight delivery

At **09:24:10 UTC / 11:24:10 Israel on 11 December 2026**, the original ASC observer confirmed **COMPLETE / VALID / IN_BETA_TESTING**, expired=false and no upload errors or warnings. The exact build is **63252573-9a08-45a1-a06e-54a1cd8a281b**, version **1.5.2 / 2026121101**.

The existing internal group **בדיקה** (87e4847f-6797-4b45-af74-739901d9e8df) was verified in both directions: the build lists that group, and that group lists this build. Its Notebook app identity was independently read. The fresh pre-attachment read already showed membership, so the guarded operation returned **ALREADY_MEMBER_NO_POST**. No relationship POST or tester/group changes occurred.

The original final ASC receipt has SHA-256 c7d8496a98a6795e9a242ba26e3bc9c0866e4f494bf7fb890d39569fa7a7c7a6; the group readback receipt has SHA-256 780d4eecde7b15fe082a8e747fba77eda52a5dea6156431e41955bb80e4a657f. See [the final acceptance](TESTFLIGHT-ACCEPTANCE.json) and the byte-exact originals under publication-01/final-asc. The earlier PROCESSING and temporarily empty group responses remain preserved.

All recorded publication/postcheck processes and groups are physically closed; the original foreground jobs completed with exit0. The separate S11 iPhone/iPad guide now identifies the delivered build while retaining every physical scenario as NOT_RUN.

## Actual execution

The original publication controller `75974ba0`, execution plan `8692cfda`, and original-command plan `d91b428e` were unchanged. The root admission was issued under `msg-3c1add9019f34214aae007f15ad62394`. The command entered at 09:14:01 UTC, completed successfully at 09:17:45 UTC, and its controller completed at 09:17:50 UTC. It used the existing identity and authentication environment; no credentials, keychain settings, dependencies, signing or binaries were changed.

- Apple validation: succeeded, log SHA-256 `1213e55b6e1f92686f4de018139a6070a77e0bdecd3107101f6190859a1f75ef`.
- Apple upload: succeeded, log SHA-256 `62e5b34d56864731783e11c54b52f222442e83b8d5fa277c5db93da0479aa192`.
- Delivery UUID: `63252573-9a08-45a1-a06e-54a1cd8a281b`.
- Actual result: `1117c79fa7584a784e4c75df610e544e944fa11722e36ae0bf7f81ebb1e33290`.
- External physical closure: `8fda75a1cf0727e5162716424391307c3c35bb07ac307c3d293ad05f75f908a1`. All eight recorded processes and both owned process groups were absent in two observations, five seconds apart.
- The original source check passed before and after publication. The controller observed peak owned RSS of 153,518,080 bytes and 495,616 allocated bytes for its own evidence and newly written original logs. These are the recorded controller scopes, not a census of shared system services.

The first original ASC postcheck at 09:19:40 UTC reported the exact delivery, version and build as `PROCESSING`, with empty errors and warnings. This historical receipt remains preserved even after subsequent processing. It did not establish TestFlight availability or group membership.

## Qualified release provenance

The original two callback cases passed with zero failures or skips, using the unchanged test file `4f0350c9` and test-only platform compatibility source `907a4210`. Root qualified its production equivalence to the signed candidate. The actual PR4 merge is `02c3461b3d7068193e63a415f32478b2dbb31e57`; PR6/product merge is `36f7b9c78aeba6bd0b598cdb0f52c04840bb3cb8`. All 605 production inputs in the merged product match the signed candidate. Full test-source and release-source manifests are different and are not represented as identical.

## Preserved earlier Mac2 work

The same source and IPA were independently staged on Mac2 through the existing strict SSH route, with genuine clean Git HEAD, 710 exact source inputs and the existing Python environment. No credentials were transferred. Its measured transfer and physical closure are preserved under `mac2-publication-preparation-03`.

The first Mac2 publication admission entered on time but refused before any Apple invocation because the original five-second Git metadata command timed out. Its result is `f1fc6e6151752aac9f5b1aa3daa5efa8ac9d7ed1d58e82b557dcd1a7c751e587`. The controller and group were later absent twice; no new original publication logs existed. The exact unchanged read-only Git command then completed in 0.043780333 seconds. This failure remains recorded. No Mac2 upload or second publication was dispatched.

## Evidence limits

The receipt establishes the actual release-tool execution and its preserved source/artifact provenance. It does not turn the separately open Recovery200, full-application soaks, physical-device S11, rich Apple Notes import/ACK or outbox tasks into passed acceptance. The existing physical tester guide retains those distinctions.

All timestamps in this receipt are UTC. The actual machine-native logs preserve their original local timestamp formatting.
