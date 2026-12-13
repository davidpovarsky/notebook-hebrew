# Outgoing Settings recovery02: blocked before input

One normal QA1001 app launch ran under the accepted original300-second envelope. The app appeared as the frontmost application and its own AX window was readable, but the unchanged global keyboard-owner guard could not obtain AXFocusedApplication. No geometry change, Settings action, recovery request, or recovery confirmation was dispatched. The outgoing operation remains claimed.

The initial input attempt was refused because its reviewed observation had aged beyond120seconds. A fresh second observation was captured and reviewed. The following resize attempt then failed at UI-INPUT.py line55 with AXError-25204, before any input intent. Both failures are retained. The first failure is an observation-freshness refusal; the second is the definitive post-launch focus-query refusal. Neither is an uncertain native UI write.

The controller launched appPID92661 at19:56:44.056UTC. Its observation deadline was20:01:13.850UTC and its whole-phase deadline20:01:43.850UTC. A normal, exact-path NSRunningApplication.terminate request succeeded, and the controller ended at20:00:55.036UTC with OWN_APP_EXITED. Provider exit0 means this bounded controller closed; it does not mean recovery succeeded.

The original independent physical receipt proves19recordedPIDs/18groups absent twice. The external supplement includes the original admission helpers, Aqua transport launchers, and normal-close/physical observers:35PIDs/25groups absent twice. The later evidence-only copy also has a separate full return. There was no foreign input or process signal.

Two locked reads show state1e092fe3 and incoming session2f26bb91 unchanged. The sole outgoing operationDC2C004F-400B-4F56-B00C-E2EE4DB4FCD5 retains claim generation268CA23D-A931-48DB-A74F-E21109D13706. The97-byte original note, eight managed files, prior receipts and configurationBOTH are unchanged. unclaimedOutboxIDs stays empty. No recovery or consumer replay is authorized by these receipts.

## Source diagnosis

The exact published input calls AXUIElementCreateSystemWide, with an empty argument list and pointer return type; it does not use CreateApplication(0). The existing NativeAX helper declares the attribute-copy output as a pointer to a pointer, creates the UTF-8 CFString correctly, and retains created/copied references until context exit. Its SetMessagingTimeout float argument and system-wide-object use agree with Apple's API documentation. The actual error was returned by CopyAttributeValue after trust, AXFrontmost and timeout setup had succeeded. No concrete ABI, pointer-lifetime or wrong-constructor defect was found.

This is an observed environment/API focus blocker with unresolved cause. Presence of a foreign authentication overlay does not prove it caused this failure. No focus, secure-field, direct-hit or all-layer guard was removed, and there was no new native diagnostic run after closure. See NATIVEAX-SOURCE-DIAGNOSIS.json for exact source hashes, line references and primary Apple documentation.

## Evidence

ACTUAL-GEOMETRY02-NATIVE.json distinguishes launch, observation, refused input, closure and locked preservation. mac-files contains40byte-exact Mac files (506,896bytes), including both raw AX observations and81,366-byte screenshots, the actual original sources and full closure/readback. The provider records retain both exception traces. entry-restoration preserves the exact root-authorized wrapper correction and byte inverse; it does not alter the staged original UI sources.
