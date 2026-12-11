# Actual UIKit rich draft acceptance — 11 December 2026

Source under test: `49242d1e686dcbbac8c66f11ff94db9f5a34ece6`, based on current product `a9123dc1e41cc1429c2976aa7429b8d75c6f5692`.

**Three original foreground UIKit cases ran once and passed: 3 PASS, 0 FAIL, 0 SKIP.** Xcode 27.0 (27A266a), iPad Pro 13-inch (M4) iOS 27.0 simulator. Native execution was 12:24:57–12:26:21 UTC (14:24:57–14:26:21 Israel). The two previously accepted UIKit cases were preserved byte for byte and not rerun.

The cases cover exact rich document serialisation and UTF-16 selection, independent native undo/redo after returning to a restored editor, publication rollback that preserves the mounted draft, and rejection of a stale export after a same-text UIKit reload. The fixture uses the original mounted UIKit editor and real text input; its in-memory serialisation boundary does not claim real shared-provider persistence.

`ACCEPTANCE.json` binds the original source, test file, four dependency pins, raw XCTest result and separate root physical closure. The root independently read the XCTest tree, summary and exact case log, verified every case started/passed once, and confirmed all eight recorded process IDs and seven owned process groups gone twice. Both original locks were free, all 431 source inputs and four clean checkouts were unchanged, all 131 signed app members and the original test descriptor matched, and the exclusively owned simulator was Shutdown.

The compressed raw archive preserves 143 original files, including the failed first resolver admission, exact mode correction, successful resolver/BFT, original native logs, xcresult and physical receipts. No failed preparation was converted to a test pass. `RESTORE-VERIFICATION.json` records every raw file hash and mode.

This is scoped editor acceptance, not physical iPad/background or combined Notebook/Hanlin/MiniApps acceptance. Product integration and TestFlight remain with PRO-02. Historical native31/native21/native7/UIKit2 and the separately recovered native11 evidence keep their original scope and overlap; they must not be counted as new runs here.
