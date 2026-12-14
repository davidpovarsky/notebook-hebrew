# UIKit focus lifecycle candidate — original Context9

Product source: 40c0ce25db930635c318e62a57a526a9c62f516c.
Development base: 6d05996211a7482ea563e2ded96c1b6b3e05d10b, which retains the accepted PR18 merge.

## Product change and baseline

The outgoing EditorContainer now captures its ownership decision and calls the original beginMove() before native willMove(toWindow:) teardown. The superclass callback remains unconditional. The existing content-scroll-view resignation, deferred finish, explicit focus precedence, window identity and later-load/request fences remain.

The historical original Context9 run49186653773 executed nine native UIKit tests: eight passed, and testUIKitPendingFocusRestoresTitleAndTextInItsWindow failed four assertions. Its exact test fixture and both focus lifecycle files match the pre-fix development source byte for byte. The unchanged nine native fixtures are the acceptance target. Historical evidence and all1318 indexed receipt hashes are retained under ../LateV3Artifacts20261214/context9.

## Actual build, not runtime acceptance

Mac1's original UIKit app/test host compiled successfully on Xcode27.0 at17:15:08–17:16:50 UTC,101.1seconds, exit0. All456 source file hashes and modes matched before and after the build; the original four dependency pins were unchanged. Four strict/deep signatures, AppIntents, privacy manifest, original resource bundles and the generated test descriptor were verified. Independent17:19:36 readback found both owned processes absent and no source-path compiler or test processes. Source, products and caches are retained.

No Context9 native pass is claimed by this build. The new Mac1 is headless and has no gui/501 Aqua domain. The original Aqua admission is retained. The exact89,199,280-byte build/source archive SHA256 b5d993daaeb5a3142aed3f0ae582a3a0e1f3bd91dbce4a9cb164dab27322cfb2 is being staged for the verified Mac2 Aqua route, without recompiling or changing its descriptor. The first SSH metadata read timed out after all bytes had arrived; the complete archive was subsequently verified by its full hash, without downloading it again.

## Test route

The existing original driver and strict nine-test qualifier are retained. The operational binding changes only the canonical workspace path/source SHA and test subprocess working directory. The full historical fixture reconstruction assertions, nine selectors, source hashes, boot/test/shutdown timeouts, process birth/group identity checks, strict host signatures, foreground UIKit scene assertions and private-device ownership remain required. No user session is switched. A fresh resource gate and root-coordinated Mac2 window are required immediately before actual native entry.

This candidate must pass the original nine tests before merging through the existing V5-to-V3 development route. PR17's localization base and original V3 worktree remain unchanged. This evidence does not establish full-app, physical-device, release or TestFlight acceptance.
