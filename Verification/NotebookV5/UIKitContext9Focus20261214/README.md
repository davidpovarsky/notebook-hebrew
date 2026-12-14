# UIKit focus lifecycle — original Context9 and two departure controls

Accepted candidate source: 194684aacd40538412e10e118a90884fffa2eb5b.
Development base: 6d05996211a7482ea563e2ded96c1b6b3e05d10b, retaining PR18.

## Product behavior

UIKit can resign an editor field before EditorContainer receives its outgoing window callback. Moving the container callback earlier alone was insufficient: the original direct-first-responder fallback still lost focus.

The final change retains a successful native title/text resignation for one main-queue turn. It records the original window weakly, the document load generation and the current focus-request identity. It is published only after the superclass successfully resigns; a changed window, load or focus request rejects it. Explicit focus requests and document loads clear it. The original beginMove consumes it once only when the original window is still key and no other native view owns first responder. Identity-specific cleanup prevents an older callback from clearing a newer hint.

EditorContainer still captures its outgoing ownership decision before the unconditional superclass callback. The existing actual-responder and recent explicit-focus precedence, scroll-view teardown, move completion, window/load/request fences and original text handling remain.

## Native failure and correction

The late V3 run49186653773 executed the original nine cases: eight passed and testUIKitPendingFocusRestoresTitleAndTextInItsWindow failed four assertions, twice each for title/text fallback and restoration. Its fixture and two focus lifecycle source files match the pre-fix development base. All1318 historical receipt hashes are preserved separately under ../LateV3Artifacts20261214/context9.

Candidate40c0ce25 built successfully but reproduced the same four assertions in the same original case on Mac2. test01/evidence retains the raw failure, full xcresult readback, phase identities and independent closure. No acceptance or merge was granted to that candidate.

Source194684aa built successfully on Mac1 at17:50:37–17:51:26 UTC, exit0/48.385 seconds. Four strict/deep signatures, original framework resources, four dependency pins and the generated descriptor were verified. Its 89,212,359-byte archive, SHA25612538c49265361500326f958bdefe27d4141ebf2cff9b614e36ede2b4aac16c2, was transferred byte-exactly to Mac2.

Actual native execution entered Mac2's existing gui/501 Aqua domain at17:58:55 UTC. The test process79087 ran at17:59:06–18:01:05 UTC, exit0. All eleven cases started and passed exactly once; xcresult and raw test lines agree, with zero failures, skips or unexpected cases. The original nine-test file is byte-identical (SHA2566863282b8d3c324f58a3d52bda83abd1800eb17e97cbc0142a13603eff57a165).

The separate new two-case fixture exercises both title and text: deliberate resignation followed by a later move does not reclaim focus, and a different native field retains focus during a same-turn container move. It is compiled into the original native host target. No original test body, target settings or assertion was weakened.

## Ownership, source and closure

The private simulator C07AD7ED-27BA-4AB6-B6E3-D27D227215CB was reused only after the prior run's independent closure. No user session was switched. Original host signatures, foreground-scene checks, test timeouts, process birth/group identities and private-device gates remained enforced.

The controller completed at18:01:11 UTC. Independent closure at18:06:17 verified all seven owned PIDs and process groups absent, the simulator Shutdown, no owned native process references, all457 source hashes unchanged and the app bundle unchanged. The exited private LaunchAgent was unloaded. Future RAM and NEW reservations returned to zero; source, products and caches remain retained. A failed Sentinel transport yielded no closure artifact and was resolved by a fresh read followed by the successful independent closure; it was never counted as execution evidence.

ACCEPTANCE.json joins the immutable raw build/test/closure receipts. test02/FULL-ARCHIVE.json identifies the retained full evidence archive including the original xcresult. The controller RESULT remains unchanged and still says that independent closure was awaited at the time of its own return.

This is focused UIKit acceptance for development PR19 into the existing V3 development branch. PR17's localization base and original V3 checkout are preserved. A merge receipt and focused postmerge validation follow separately. This evidence does not establish full-app, physical-device, release or TestFlight acceptance.

Raw Apple build, simulator and dispatch logs are retained byte for byte, including emitted trailing whitespace; source, controls and documentation pass the normal whitespace check.

## Development merge and fresh postmerge acceptance

PR19 was normally merged into the existing V3 development branch at 61d5195c32f5d96e9c5cb0efda9cffefd5b52531, preserving both parents and the unchanged PR17 release intake base. The merged tree equals the validated PR19 head and all 457 native source postimages match the accepted candidate.

A fresh original build-for-testing ran on Mac1 at 18:16:24–18:16:28 UTC. Its own build/controller PIDs were independently absent before the exact Products archive was transported by byte count and SHA256 to Mac2. The original nine UIKit cases and two departure controls then ran once on Mac2 at 18:30:21–18:32:15 UTC: **11 passed, zero failed or skipped**. Independent closure at 18:39:13 UTC confirms all seven known process identities and groups absent, the private simulator shut down, the exited test03 launch label unloaded, and all source and app bundle hashes unchanged. Future owned RAM/NEW is zero.

POSTMERGE-ACCEPTANCE.json joins the unmodified raw result, exact-case qualification and independent closure. POSTMERGE-RAW-ARCHIVE.json locates the retained full xcresult archive; all UTF-8 receipts and logs are committed. The failed first candidate remains preserved. This is focused native component acceptance, not broader Notes, full application or release acceptance.
