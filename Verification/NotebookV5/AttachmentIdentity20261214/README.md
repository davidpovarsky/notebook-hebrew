# NotesSyncKit attachment path identity — V5

## Product change

A note could carry two attachments under the same manifest path with different bytes. The normalizer's path-to-resource map silently kept the last value, after which the snapshot could receive a durable acknowledgement. The engine now rejects this ambiguity across the complete snapshot before note, asset, checkpoint or receipt publication. It uses the same per-note String key semantics as the existing target map and compares Data exactly.

Repeated references to identical bytes remain valid, and matching filenames in different notes remain independent. The existing 128 MiB aggregate bound is checked before byte comparison. Public apply still uses the original lock helper, which can create the state directory and sync.lock; this is not a claim of zero filesystem writes.

## Actual validation

- Baseline source 7dd8eaa757df61fed6b7bfd9cbfbd56718133321: 4 new public API cases executed on the original NotesSyncKit package; 2 failed with 6 assertions and 2 passed. Both ambiguity cases reproduced data publication/acknowledgement before the fix.
- Candidate source 3ba44564c7b06fab85ced0fd6c532b41f2808e08: 8 cases passed, comprising those 4 cases plus 4 unchanged batch/ACK recovery, lost-ACK replay and attachment-budget cases.
- Candidate ran 2026-12-14 19:18:03–19:18:08 UTC on Mac1 M4, default Xcode 27.0 / 27A266a. Independent closure was captured at 19:46:23 UTC after the environment interruption. The candidate was not rerun.
- All 38 original package inputs and the clean SwiftSoup checkout 8397a860c6955924b584c50c5265c6aac0970015 stayed unchanged. Exact commands, selectors, raw logs, process identities, capacity reads, provider returns and separate physical closures are retained.
- The original finite process driver and workspace lock were used. No Simulator, Aqua session, signing or shared provider was entered.

PEER-SOURCE-REVIEW.json records Yael's independent source review and its precise filesystem caveat. ACCEPTANCE.json ties the real baseline and candidate receipts together. Post-merge validation is separate and remains NOT_RUN until the actual development merge.

## Integration

Normal development PR from feat/notebook-assets-gilad-v5-20261214 to feat/notebook-pro01-gilad-v3-20261213; preserve all V3 history and PR17's existing base feat/hebrew-localization. This component correction does not complete live Apple Notes, external provider or device acceptance.

## Actual development merge and post-merge acceptance

PR21 merged normally as 236992ba4ff0d9e9374ab678886bc00599c8d79c, preserving both development parents. All 38 package postimages matched the validated candidate. The original V3 worktree stayed clean at 063a1cff and PR17's base remained unchanged.

The same 8 cases passed on the merge at 19:53:36–19:53:38 UTC. Independent closure at 19:54:51 verified controller16629, resolve16633 and test16664 absent with their groups, all package files and dependency unchanged, and the workspace lock available. The retained raw test log SHA256 is ddfa74faf3918ac55cd99042f94ce5b80f740ec4a3c0a3012ae8e0e9bf238378.

Two dispatch errors before controller/Swift entry are preserved separately: an unnecessary setsid call in the outer SSH wrapper, then a GCP metadata serialization NameError. Neither ran a test or altered the native controller. The third dispatch directly invoked the unchanged controller and executed the cohort once. Its capacity gate was increased to 13 GiB available to preserve updated peer forecasts and the original host reserve.
