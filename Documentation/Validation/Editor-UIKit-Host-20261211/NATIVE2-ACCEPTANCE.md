# Original UIKit editor host acceptance

## Outcome

Two original app-hosted UIKit tests passed once each on iOS 27 Simulator, with zero failures, skips or unexpected cases. The frozen source is `154bdf102ab878ee8d76ac4b405a958143fb06df`; product implementation remains `e268a938424ad64960ef159407f1ddba854a2a58`, containing production fix `264f2d429624e26fd0cdce8a4e4c3cdc696bdb76`.

The real Aqua GUI run began at 05:49:57 UTC on 2026-12-11 and finished at 05:53:10 UTC. The original test command took 95.026 seconds. Its two case bodies took 3.752 and 0.475 seconds. BFT was already accepted and was not repeated.

| Exact original case | Observed behavior | Result |
| --- | --- | --- |
| `testSamePositionReplacementMountsNewOriginalUIKitEditor` | Replacing the session in the existing SwiftUI position retires the former original controller and mounts the new session's original controller. | PASS, once |
| `testRetainedUIKitSessionReturnsWithOwnDraftSelectionAndUndoRedo` | The retained UIKit editor returns with its own original view, draft, UTF16 selection and load count. Native typing and Undo/Redo preserve independent peer history. | PASS, once |

## Evidence and physical closure

`NATIVE2-ACCEPTANCE.json` binds the original runner, raw result, exact xcresult summary/tree/log, previous BFT, source and dependency pins. The original raw result remains unchanged. The independent physical closure was completed at 05:55:04 UTC: all eight known PIDs and all seven recorded owned groups were absent in two samples, the exact owned simulator was Shutdown, the original two locks were free and the Aqua service exited zero.

All 445 source inputs, four original dependency pins and clean checkouts, 131 signed app members and the generated xctestrun descriptor remained unchanged. No source, tests, descriptor or signed product was changed to obtain this result.

All 82 raw files (892,744 bytes), including the complete original Tests.xcresult, are preserved on Mac and GCP. `NATIVE2-TEST01-GCP-READBACK.json` records exact file bytes, hashes and modes. The `native2-test01` directory publishes all top-level raw receipts and logs; binary xcresult members remain in the complete raw evidence.

## Acceptance boundary

This accepts the two mounted UIKit session identity and retained-return behaviors. Existing macOS native10 and native24 acceptance remains separate, with its original overlap and provenance qualifications; none of those tests was repeated or counted again. This is not shared producer, multi-application CAS, external provider lifetime or physical-device acceptance. Shared Unified Documents writes remain disabled pending the original entitled producer/session contract.

The complete native log is retained, including simulator haptic-library messages and an appearance-transition message after the test suite had reported PASS. No claim is made that all OS diagnostics were absent.

Own 3 GiB disk forecast and 3 GiB RAM allocation, plus foreground use, were returned at physical closure. No following editor build or native phase was reserved. Release integration belongs to PRO-02; no final merge or distribution was performed here.
