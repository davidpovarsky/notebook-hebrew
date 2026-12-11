# Original XCTest Sidebar input adapter

This adds a macOS UI-testing bundle using Apple's public UI Test Bundle target type. It has no package or application target dependency. Build only the runner; the generated test descriptor must then bind UITargetAppPath to the already signed, frozen f0b1de9 app. Do not rebuild, re-sign or edit that application.

The public macOS XCUIApplication(url:) constructor binds the exact app URL. Before each input, the driver requires one live application at that URL, exact original PID and libproc birth, exact executable path, frontmost ownership, one CG main window, and the same title/frame in the XCTest window. Two protected old Notebook instances at different paths are preserved. Same-URL ambiguity refuses without input. No launch(), activate(), openURL(), terminate(), private API or debugger scroll is used.

The root controller starts the single XCTest case, original app and observer within one measured original300s work/330s hard interval. Do not pre-start the XCTest runtime outside that interval. Its immutable CONFIG.json fixes both deadlines, app/window/controller identity and nonce. The original root must record and physically close the driver runner PID/birth/group reported in READY.json as well as the xcodebuild group. A group containing foreign processes must never be signalled as if exclusively owned.

The existing Mac1 observer08331180 remains byte-identical. xcui_observe.py inherits its original prepare, Cmd-K/focus/query/Return, full body, screenshot, geometry, movement, return and later instrumented clickrow comparison logic. Only the actual wheel input is supplied by XCTest. The original clickrow comparison is still after both genuine native scrolls, never a substitute for them. No original test or assertion is removed.

Each request is written once, bound to the configuration nonce, exact app/window and original action. Only away+8 and return-8 are accepted. Apple's coordinate API accepts pixels; the captured original row height is32 pixels, so these use±256. The original movement and return observations remain authoritative. The exact owned native outline must contain the requested point, and the resolved dynamic coordinate is rechecked before use.

Every request expires within5.5 seconds, inside the original6-second child command. Both the driver and transport check the unrenewed deadline; the original root's330-second controller includes setup, inputs, observation and cleanup. No repeated or uncertain input may be replayed. On failure, preserve the immutable dispatch intent and response, return nonzero, and stop only the owned driver through normal root cleanup. A returned XCTest API call is not proof of movement or product acceptance.

Unlike the previous PID-only CG experiment, this is a native coordinate gesture; the framework may move the pointer within the coordinated owned-window interaction. Cursor positions are recorded, not silently relabelled as unchanged. There is no cursor warp or global-post fallback.

BFT forecast: one no-package UI-testing target, jobs2,300s max,1GiB new disk/1GiB RAM, own derived-data directory, no GUI/app/simulator action. Fresh joined capacity and normal ownership gates are required before BFT. Native330 requires separate admission and exact artifact/source/descriptor hashes. This source is NOT_BUILT/NOT_RUN until actual receipts exist.

Primary contracts read from the installed Xcode:
- XCUIAutomation.framework/Headers/XCUIApplication.h, SHA ec506ad568f7ebf59992373e6d78e4cc6f03f03529ba15c519e9c7d988776b72.
- UI Test Bundle Base.xctemplate/TemplateInfo.plist, SHA59dc88a611316020520b0b5842e6a3e94b26ee47e538e3f44931faf716385856.
- xcodebuild.xctestrun(5): TestHostPath names the produced UI runner, UITargetAppPath is mandatory for the UI application.
- https://developer.apple.com/documentation/xcuiautomation/xcuicoordinate/scroll(bydeltax:deltay:)
