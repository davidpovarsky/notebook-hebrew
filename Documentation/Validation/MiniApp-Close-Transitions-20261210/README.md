# MiniApp Close, Expand and Return — native component acceptance

**11 PASS, 0 FAIL, 0 skipped**, each expected case executed exactly once on immutable source `b032809446cb046d011f75062256b1eb9068168a`. This receipt qualifies the original NotebookKit/AppKit editor and coordinated writer using controlled renderer callbacks. Actual Hanlin runtime, mounted14, shared-host composition and combined-product acceptance remain separate gates.

## Source and original execution

The source adds an original localized Close control and preserves the instance UUID, saved payload and original capacity limits. Close, Expand and Return capture the real editor/binding/presentation generation at command time, use the original throwing pending-input flush and native storage path, and fence stale completion/error publication. Closing failures retain the active content for retry; reentrant cleanup cannot retire a replacement.

The final source commit changes only fixture actor isolation: MainActor is explicit on the nested UI fixture, and the optional session is evaluated before the XCTest autoclosure. All eleven scenario bodies and the production controller are unchanged from `b5d41fe60839714dd082d965fac645dd0d970f07`.

| Gate | Actual result |
| --- | --- |
| Original SwiftPM build | Exit 0; 21.6093 seconds; `swift build --jobs 2 ... --build-tests` |
| Original test discovery | Exit 0; exact eleven selected identities |
| Original native run | Exit 0; 11 passed, 0 failed; 2.537 seconds of case time; 9.9991 seconds command time |
| Source custody | All 433 input hashes/modes unchanged; exact manifest pinned |
| Dependencies | Four original pinned checkouts clean; no resolution/update |
| Compiled artifact | Test-only run reused the exact verified build receipt, log and executable |
| Execution owner | Root under original Aqua 501 helper; Xcode 27.0/27A266a, Swift 6.4 |
| Physical closure | Two samples without owned PID/PG matches; both GUI jobs without PID; lock free; source unchanged |

Full original commands, phase bounds, outputs and inputs are retained in `raw/`. The build used the existing compatible managed cache and unchanged jobs 2/build900s/discovery60s/native300s limits. The test run did not rebuild or substitute a test harness.

## Tested behavior

The cases cover saved instance identity and reopening after capacity is released; genuine input rejection and native write retry; replacement while an original flush is suspended; replacement before a queued Close/Expand/Return command starts; current error retention; and synchronous cleanup reopening without stale dismissal or status publication.

- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testCloseCommandCannotAdmitAReplacementInstalledBeforeItsTaskStarts`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testClosePreservesSavedInstanceAndReleasesCapacityForReopen`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testExpandCommandCannotAdmitAReplacementInstalledBeforeItsTaskStarts`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testHeldNativeWriteKeepsTheStagedRendererUntilDurableRetry`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testRejectedExpandKeepsTheCurrentRendererAndCanRetryItsOriginalInput`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testRejectedInputKeepsTheSameActiveRendererUntilSuccessfulRetry`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testReturnCleanupCannotOverwriteASynchronouslyReopenedPresentationOrItsStatus`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testReturnCommandCannotAdmitAReplacementInstalledBeforeItsTaskStarts`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testSuspendedCloseCannotRevokeAnAuthoritativeReplacementRenderer`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testSuspendedCloseCannotRevokeSameIdentityInANewBinding`
- `NotebookKitTests.NotebookEmbeddedContentCloseTests/testSynchronousReopenDuringCleanupIsNotOverwrittenByRetiredClose`

## Exact evidence

- [Component result](RESULT.json), [original native result](raw/RESULT.json), [selected cases](raw/SELECTED-TESTS.json).
- [Build log](raw/build.log), [native log](raw/native.log), [discovery log](raw/test-list.log).
- [Source manifest](raw/inputs/SOURCE-b032809.json), [custody](raw/inputs/SOURCE-b032809-CUSTODY.json), [four original dependencies](raw/BUILD-DEPENDENCIES.json).
- [Physical closure](raw/NATIVE-PHYSICAL-CLOSURE.json), [raw hash index](RAW-INDEX.json), [bounded raw archive](native11-b032809-raw.tar.gz).

The native log SHA256 is `02c1d9475ebf76dc8f12db7ea5ba30d75e54f4b069759927bc655c1c0ece7d57`; original result SHA256 is `246a9eca7717bb06bc758dcd512b2c0c60c91e2e85c4cd55221878a26e4149ab`; closure SHA256 is `9f95662b7aa74e38f3ac79479790abfdd52cc47e9384f9f62b32a1beacd63b6c`.

Both earlier compiler failures remain retained: the 18ab original raw archive and the actual b5 build log/receipt/closure under `previous-b5-build/`. Each failed before test execution. No failure was relabeled, no compiler/commit guard was bypassed, and no test assertion was removed. Mac2's separate b5 preparation remains unexecuted; it is not additional test credit.

This component result does not mark its broader Asana feature complete. It is a source-bound handoff for PRO02 and later coordinated product integration.
