# Phase04: explicit app-owned AXPress recovery candidate

**Source prepared only. No Mac call, stage, app launch, UI action or recovery has run.** This separately versioned method preserves phase03's actual global-focused-element error and zero-input result. It does not relabel that result or claim equivalence to global keyboard focus.

## Actual target and limits

The only functional target is the existing Settings recovery for outgoing operation DC2C004F-400B-4F56-B00C-E2EE4DB4FCD5 and captured generation268CA23D-A931-48DB-A74F-E21109D13706. The normal QA1001 app, original300-second phase (270 active/30 normal closure),1GiB RAM/128MiB NEW and16inputs/24observations/48calls remain. State predicate8a0 is byte-identical: session2f26, state1e092, BOTH/batch1 config, eight managed files and the sole97-byte3aad private note must remain exact before confirmation. Success removes only both outgoing lease/generation keys, keeps unclaimedIDs empty and retains the original queue/body/marker. No Notes write, Shortcut, new claim or ACK is permitted.

## Explicit app-owned action sequence

1. Observe the current signed QA application's AXMenuBar. Require exact QA PID and CFEqual parent hierarchy, current own-app/NSWorkspace frontmost identity, nonsecure own-app focused element, visible geometry and live AXPress support. Press its application-menu item once.
2. Observe the opened same-app menu. The actual Settings… item must have command character comma, enabled state, exact owner/parents and AXPress support. After the original two stable saved-file reads at least0.6seconds apart, press Settings once.
3. If needed, press the uniquely observed Apple Notes Sync tab. Require the actual visible recovery control under notesSync.settings and press it once. Observe the full original confirmation message and exact supported own control, then confirm once.
4. Require actual Settings refresh, exact two-key release and independent physical/locked closure. No successor is automatic.

No SystemWide query, global keyboard/mouse/scroll event, TipAppIcon or secure/foreign action is used. This method requests actions on supplied app-owned accessibility objects; it makes no global keyboard-focus acceptance claim. The unchanged NativeAX reference still contains legacy keyboard definitions, but this new observer/input never invokes them.

## Occlusion and optional own-window placement

Every higher on-screen window remains a blocker across layers. The observer now records public kCGWindowAlpha; only documented exact numeric0 is non-occluding. Missing/unknown/positive alpha is blocking; there is no owner-name, fullscreen, same-PID or authentication-window exemption.

The app's AXMenuBar must match a unique actual display-top CG surface owned by QA or Window Server. Window Server is a geometric compositor witness only and never an input target; the acted-on AX item and parents must all be QA. The opened menu additionally requires a unique same-QA-PID CG window equal to its actual AXMenu bounds. Missing or ambiguous live geometry blocks this candidate. This concrete geometry binding is new source under review, not an observed runtime result.

If Settings itself is obstructed, a separate optional AXPosition operation may move only that exact focused QA Settings window. It requires live settable support, an actually clear rectangle inside the observed display, preserved size, one request, exact AX and CG readback and then the unchanged complete-frame occlusion test. No clear rectangle, unsupported attribute, clamping, nonzero result or unexpected geometry stops input. It never changes or targets a foreign window.

## Unknown outcome rule

Every action is journaled before dispatch. Live owner/ancestor/label/geometry/action support and protected state are rechecked immediately before the single request. A nonzero or missing result, or unsuccessful position readback, writes ACTION-SEQUENCE-FROZEN and permits only bounded read-only reconciliation and original normal closure. No action is retried; a missing earlier result also freezes future input. Completion requires every prior result qualified and the exact original release, not merely AXError0.

## Review and remaining runtime gates

SOURCE.diff and EXACT-BYTE-INVERSE.json preserve full before/after source verification. RUNNER changes only namespace; UI-CALL changes only namespace and exact child hashes; S07-STATE-FENCES is unchanged. Completion adds the app-menu prerequisite and qualified/no-frozen checks. Physical custody adds the error-reconciliation helper. The existing file stage has only namespace/dependent hashes plus four actual phase03 closure/state proofs. Stage and runtime still require separate fresh root allocations; neither is authorized by this packet.

Syntax was parsed without executing candidate code. No new helper test or native probe was performed. Live AXPress support, actual menu exposure/title, actual menu-bar/open-menu CG correspondence, current clear-window placement, Settings confirmation and actual release remain unobserved. Unsupported or ambiguous native representations stop rather than introducing an alternative input.

## Primary Apple contracts

- [AXUIElementPerformAction](https://developer.apple.com/documentation/applicationservices/1462091-axuielementperformaction?language=objc): Action is requested on the supplied AX object. A nonzero result can be uncertain; this candidate freezes and never retries.
- [AXUIElementGetPid](https://developer.apple.com/documentation/applicationservices/1460337-axuielementgetpid): The supplied target and each current parent must identify the actual QA process.
- [AXUIElementCopyActionNames](https://developer.apple.com/documentation/applicationservices/1462053-axuielementcopyactionnames?language=objc): Live supported-action enumeration must contain AXPress before one request.
- [SwiftUI Settings](https://developer.apple.com/documentation/swiftui/settings): The normal macOS Settings scene is reached through the application menu. No TipAppIcon or synthetic keyboard route.
- [kAXMenuBarAttribute](https://developer.apple.com/documentation/applicationservices/kaxmenubarattribute): Application-level menu-bar object is obtained from the exact QA application.
- [AXUIElementIsAttributeSettable](https://developer.apple.com/documentation/applicationservices/1459972-axuielementisattributesettable): Optional AXPosition is not assumed supported; live success and true are required.
- [AXUIElementSetAttributeValue](https://developer.apple.com/documentation/applicationservices/1460434-axuielementsetattributevalue?changes=__9&language=objc): One optional position request targets only the proven own Settings window, then exact readback is required.
- [kCGWindowAlpha](https://developer.apple.com/documentation/coregraphics/kcgwindowalpha): Only exact numeric0 is fully transparent; every other higher window remains an obstruction.
