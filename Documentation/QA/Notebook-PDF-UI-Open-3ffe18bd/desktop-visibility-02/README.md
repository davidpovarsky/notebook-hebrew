# Desktop visibility diagnostic: explicit preflight binding correction

SOURCE READY ONLY. No second Mac execution, capture, input, permission request, or app launch has occurred.

The first attempt entered at 2026-12-12T01:59:52.120865Z and stopped because the JXA bridge exposed no CGPreflightScreenCaptureAccess function. It returned no preflight result, selected-window metadata, or image. This is not an access-denied result. RESULT f1c2e9c56105006cccc1282f38c03cc996a644557c2cd27e0b38a07f370d2a36 and FULL 0831eb4e47c7bc3a6135979e48da63eb6ff6854ad897e7d851e8123a6eab677e are retained in provider custody. FULL at 02:00:18.504970Z is 26.384105 seconds after entry; 11 recorded PIDs/10 PGs were absent twice, and the external observer naturally exited0. PDF02 state/session/private97B hashes remained unchanged. Provider JSON wrappers have their own GCP hashes; embedded Mac receipt hashes are not wrapper hashes.

## Exact correction

Add `ObjC.bindFunction('CGPreflightScreenCaptureAccess',['bool',[]]);` after CoreGraphics/AppKit import and before the existing actual function call. No true substitute, alternate client, fallback preflight, or access request is used. The same /usr/bin/osascript executable runs under the same launchctl-asuser501/sudo-m1 chain. Fresh actual capability remains unknown until a separately admitted call. Namespace02 and exact failed01 RESULT/FULL gates are the only other binding changes, plus truthful authorization metadata.

Apple documents that ObjC.import exposes only C functions listed in bridge support, and that ObjC.bindFunction binds another linked C function with explicit return and argument types; `bool` is an allowed type. Apple declares CGPreflightScreenCaptureAccess as a C bool-returning, zero-argument function.

Primary references:
- https://developer.apple.com/library/archive/releasenotes/InterapplicationCommunication/RN-JavaScriptForAutomation/Articles/OSX10-10.html (Function Binding; Types)
- https://developer.apple.com/documentation/coregraphics/cgpreflightscreencaptureaccess()?language=objc

## Unchanged scope

At most30seconds/.25GiB RAM/4MiB Mac output and≤128KiB GCP metadata. Fresh normal pressure/capacity/producer and protected-state guards; no app/Notes/Shortcut/AX/input or TCC changes. Actual preflight false skips capture; an exception stops honestly. Only a true result permits one full composite of the sole observed screen and selected CG metadata for IDs51/37/2991. The PNG stays on the Mac; no GCP image copy. Original capture count, exclusive output creation, size limit, process closure and no-retry behavior remain unchanged. Current peer tuple is conservatively ordinary plus announced PACK plus private-export pending authentic closure; the runtime grant must reconcile any changed actual peer before dispatch.

The original PDF02 occlusion gate stays unchanged. This source correction proves neither visibility nor PDF opening.
