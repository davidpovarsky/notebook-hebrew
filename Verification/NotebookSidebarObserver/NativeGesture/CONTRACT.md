# Original XCTest Sidebar input adapter

The frozen Swift/PBX source is dd60e0303b6a2e548052d66e2367e2e33c761c72. Its one actual Mac1 build-for-testing passed in 21.595 seconds. Both the generated runner and test bundle passed strict deep signature verification; the complete 24-member Products manifest is frozen. No app, simulator or UI input ran in BFT. Reuse these products directly.

## Exact application binding

The original generated descriptor uses UseUITargetAppProvidedByTests=true and has no UITargetAppPath. Preserve that supported mode. The executing descriptor only resolves __TESTROOT__ to the existing Products directory and supplies NOTEBOOK_SIDEBAR_XCTEST_CONFIG to the test process. No auto-launched AUT path is introduced.

The public macOS XCUIApplication(url:) constructor selects the exact frozen app URL. Before each gesture, the unchanged Swift driver requires one live application at that URL, exact original PID and public libproc birth, exact executable path, foreground ownership, one CG main window, and the same title/frame in XCTest. Same-URL ambiguity refuses input. Protected old Notebook instances at different paths remain untouched. The driver never calls launch(), activate(), openURL(), terminate(), private APIs, or debugger scrolling.

## Original observer remains authoritative

The Mac1 observer08331180 remains byte-identical. xcui_observe.py inherits its original prepare, Cmd-K/focus/query/Return, full body, screenshot, geometry, movement, return and later instrumented clickrow comparison. Only the wheel input is supplied by XCTest. The instrumented comparison stays after both genuine native scrolls. No test or movement/body assertion is weakened.

Only the two fixed original requests are accepted: away+8 and return-8. The public coordinate API uses pixels; the observed original row height is32, so the request is±256 pixels. The exact owned native outline must contain the point, and the resolved dynamic coordinate is checked before use. A returned API call alone is not movement or product acceptance.

## Six-second custody and the original whole-run deadline

root_dispatch.py is an adaptation of the actual original Mac1 observation06 controller941e1b0a. It starts one original300-second work/330-second hard clock before app or XCTest setup. It carries the original app/library/source/focus/trust/foreign-UI-test/resource checks and uses the normal original mac-storage workspace lock for the one test-without-building invocation. It creates no parallel runtime or new app storage.

Every request is armed once before transport publication. A stricter4.5-second input cutoff reserves1.5 seconds for physical cancellation inside the unchanged6-second request. The independent root watchdog checks the exact READY driver PID, birth, process group and signed executable path before signalling only that PID. It never signals a shared test daemon or driver group. After that single authorized signal, two actual public-identity absence checks must complete before the original6-second deadline.

Intent/path/receipt I/O is outside the watchdog lock. Arm checks its original cutoff again after persistence and cannot dispatch late. Return persistence writes an explicitly unaccepted candidate; completion checks the same cutoff again after validation and persistence before committing success in the root closure history. A blocking receipt cannot suppress cancellation or promote a late response.

The driver writes immutable READY before entering its request loop. A replacement runner cannot overwrite READY and therefore cannot re-enter input. The command has one test iteration, no retry flag, and no automatic native successor. The parent owns the private xcodebuild launch group separately, verifies its current members by ancestry/remembered birth before signalling it, and verifies closure before handback.

Timeout, partial input or unproved physical closure remains FAILED. No subsequent original navigation or diagnostic capture may run while exact driver closure is unproved. A later visible movement cannot recover a timed-out request. On failure the original controller also closes its own app and runtime before returning foreground custody. This does not claim control over shared operating-system event services.

## Qualification and remaining acceptance

Two distinct focused Linux process-control methods ran in three invocations: one initial failure found a post-signal executable-path disappearance race; the corrected cancellation case passed in4.558 seconds, and one blocked-return-persistence regression passed with physical closure in4.556 seconds while the caller remained blocked for5 seconds. Changed birth was refused; a separate same-executable child survived. These are process custody checks, not Darwin or native UI acceptance.

Actual Sidebar06 remains FAILED at the original movement assertion. The new native gesture sequence is NOT_RUN until a fresh current GUI/resource join admits this exact controller. Its original own .25GiB new disk/.5GiB RAM cap, current foreign/OS forecasts,330-second whole interval, frozen app and fixture, complete body and movement/return comparisons remain mandatory. Root must inspect actual captured images and physical closure before any Sidebar acceptance.

Primary installed contracts already read:
- XCUIAutomation.framework/Headers/XCUIApplication.h, SHA ec506ad568f7ebf59992373e6d78e4cc6f03f03529ba15c519e9c7d988776b72.
- Original UI Test Bundle template, SHA59dc88a611316020520b0b5842e6a3e94b26ee47e538e3f44931faf716385856.
- Actual generated descriptor172f88798b323eef0422374ebfddceb84b6175d12f953bd5e33231b05e13561b is authoritative for tests-provided app selection.
- https://developer.apple.com/documentation/xcuiautomation/xcuicoordinate/scroll(bydeltax:deltay:)
