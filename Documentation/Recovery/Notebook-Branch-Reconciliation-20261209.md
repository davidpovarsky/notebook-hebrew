# Notebook branch reconciliation — 9 December 2026

This is the opening source-recovery audit for `NOTEBOOK-FINAL-RECOVERY-MINIAPPS-RELEASE-CONTINUOUS-PRO`. It records decisions and reproducible identities; it is not a claim of completed integration or a new release. The companion JSON contains all 60 remote heads, content dispositions, local observations and hashes.

## Verified product and upstream

- Product: `feat/hebrew-localization` and `fix/notebook-stale-trigger-20261207` both point to `8cd13b0615b518b6c94afe83f7ff478a07c76187`.
- Recorded delivered source: `40dd34903ed4021a661a54eb41ef8564e96d286d`, Notebook 1.5.2 build 2026120702. Physical and complete multi-batch acceptance remains separately open.
- Upstream `lukaskaibel/notebook:main` and `upstream-mirror`: `705a1d3e8ebe10676b71d6c1a0a3528ed53cfa81`; already contained in product.
- Fork `main`: `2d183931dbb792d59f835e853c8564201e5d5b81`, an ancestor 233 commits behind product.
- Opening remote inventory: **60 branches: 30 divergent, 28 older ancestors, 2 identical product heads**. Recursive trees were fetched for all 60 with no truncation. The final branch-pagination page was empty.

## Branch and publication policy

Keep `feat/hebrew-localization` as the verified product lineage. Stage coordinated recovery on `integration/notebook-final-recovery-20261209-f19b6fc7`; update product only after its current owners and acceptance gates permit. No force push, reset, branch deletion or product/main write was performed by this audit.

`main` can eventually advance by a normal fast-forward, but its publication side effects must be resolved first. Live GitHub workflow reads found TestFlight workflow `432257083` **disabled_manually**, while Website workflow `432257084` is **active**. Website pushes to `main` matching Website/ or selected Design screenshots can deploy GitHub Pages. The source delta includes matching Design assets. Preserve main until the coordinator makes a controlled branch/publication decision. Do not silently change CI permissions or workflows.

## Decisions for every divergent branch

A decision to recover a component is not acceptance of its current provider pin, runtime mounting or release. The original P2 lineage is a donor, not a safe replacement for the latest product. Current Apple Notes fixes, WebArchive-first conversion, ledger/checkpoint state, upstream reviewed changes and native rendering stay authoritative.

| Branch | Classification | Required action |
| --- | --- | --- |
| `agent/pro-01-notebook-integration-20261201` | INTEGRATE_SCOPED | Recover original EditorSDK, MiniApps consumer, UnifiedDocuments adapter and Nextcloud lifecycle through current product seams. Do not replace current app or Notes core wholesale. |
| `backup/bug-fixes-with-78` | RETAIN_HISTORICAL | Retain inherited upstream backup; no direct product merge. |
| `claude/app-store-1-0-blockers-524680` | RETAIN_HISTORICAL | Retain upstream store preparation history. Do not import upstream release identities/metadata into the fork. |
| `claude/quick-look-bookmarks-prototype` | EXCLUDE_PROTOTYPE | Keep isolated, do not merge prototype bookmarks/entitlements/type registration. |
| `claude/widget-and-controls` | REUSE_SUPERSEDED | Preserve current widgets and NotebookCapture intent architecture; no whole branch merge. |
| `codex/notebook-152-acceptance-guide-20261201` | RETAIN_EVIDENCE | Retain historical 1.5.2 acceptance guides; port only still-current checklist requirements with original source attribution. |
| `codex/notebook-p2-kit-fc4-20261203` | INTEGRATE_SCOPED | Use as consolidated original consumer donor with current provider pins, owner ACK and native checks. Preserve latest product Notes, upstream/editor/rendering changes. |
| `codex/notebook-store-perf-20261201` | REUSE_ACCEPTED | Do not reapply storage engine change or rerun 10k writer solely for branch divergence. Recover missing diagnostic tools/evidence if needed. |
| `contrib/outline-direction-20261202` | REUSE_UPSTREAM | Keep upstream #422 implementation and fork accessibility IDs; no duplicate cherry-pick. |
| `contrib/reminder-cleanup-414-20261203` | REUSE_PRODUCT_RETAIN_PR | Keep upstream PR425 pending maintainer review; do not duplicate its already-present product behavior. |
| `contrib/reminder-tests-20261202` | SUPERSEDED | Preserve original closed PR414 history; use current product cleanup and diagnostics. |
| `contrib/rtl-glyphs-tables-20261202` | REUSE_REVIEWED_SPLIT | Retain reviewed upstream table/caret behavior and fork-specific RTL work. Do not replace current tables with earlier combined patch. |
| `docs/pro03-unified-documents-20261201` | PRESERVE_EXPERIMENT_AND_CONTRACT | Retain original shared-authority/editor ownership instructions and evidence as contract input. Do not merge its experimental managed storage route into production. |
| `docs/unified-ai-torah-20261201` | RESTORE_APPROVED_PLAN | Carry approved consumer plan as documentation, reconcile against latest parent tasks and provider owners. |
| `experiment/managed-documents-20261130` | EXCLUDE_EXPERIMENT | Keep isolated; consume approved original SDK only after shared acceptance, no automatic migration. |
| `experiment/managed-documents-ui-20261201` | EXCLUDE_EXPERIMENT | Preserve experiment and native evidence, do not enable its route in current product. |
| `experiment/managed-draft-recovery-20261201` | PRESERVE_EXPERIMENT_EVIDENCE | Reuse accepted recovery findings where exact contract applies; keep experiment route isolated. |
| `experiment/managed-rich-markdown-20261201` | PRESERVE_EXPERIMENT_EVIDENCE | Keep managed rich/source/assets experiment isolated. Port only through current original editor and shared SDK contracts. |
| `experiment/managed-workspace-product-20261201` | EXCLUDE_EXPERIMENT | Do not mount historical guarded workspace as new default product storage. |
| `fix/creation-reminder-upstream-20261129` | REUSE_UPSTREAM | Retain Lukas-reviewed #399 result already in current upstream ancestry; no original pre-review rollback. |
| `fix/storage-reminder-20261129` | SUPERSEDED | Retain historical fork fixes; current coordinated creation/reminder integration wins. |
| `fix/ud-final-notes-original-source-id-20261203` | INTEGRATE_SCOPED_GATED | Recover exact originalSourceID three-file delta after current external-destination seam is reconciled; coordinate draft PR1 owner. Keep v1 pending identity/ledger bytes intact. |
| `otz/final04-notebook-sharedtorah-20261203` | CONTENT_EQUIVALENT_COMBINED_DONOR | Treat as combined P2 SharedTorah manifest plus originalSourceID checkpoint. Avoid double intake. |
| `otz/final04-notebook-sharedtorah-intake-20261203` | ALREADY_IN_P2 | No separate intake; merged PR2 already incorporated into02227624. |
| `pro02/notebook-torah-20261202` | CONTAINED_IN_DONOR | Use later02227624 donor for original Torah/bridge-lifetime hooks; do not reapply its four commits separately. |
| `pro02/notebook-unified-search-20261202` | CONTAINED_IN_DONOR | Use later02227624 donor and verified current registry/provider contract. |
| `upstream/bidi-table-caret-20261202` | SUPERSEDED_BY_REVIEW | Keep current reviewed TextKit insertion-point behavior, not earlier glyph-box algorithm. |
| `upstream/control-glyph-flags-20261202` | RETAIN_FORK_REVIEW | No blind merge; compare any future focused RTL contribution against current fork/source and upstream #417-420 scope. |
| `upstream/notes-list-reminder-regression-20261202` | SUPERSEDED | Use current cleanup-safe product test and pending PR425; retain historical branch. |
| `upstream/outline-content-direction-20261202` | SUPERSEDED_BY_REVIEW | Use current upstream #422 helper and fork identifiers; retain history. |

## Content findings that prevent duplicate work

1. **Original SDK consumer lineage.** `308c9a11` → `d05a7099` (+4) → `4345785d` (+1) → `02227624` (+3). The later P2 head contains the original EditorSDK, optional MiniApps bridge/picker, original Hanlin integration, Torah source registry and optional UnifiedDocuments adapter. These packages/directories are actually absent in product; they were not merely cherry-picked under different hashes.
2. **Original source identifiers.** Combined donor `7f6ccbf4` and P2 `02227624` have byte-identical `NotebookTorahIntegration/Package.swift`. Their distinct endpoint changes are the three Notes external-destination/source-ID files. Recover the focused `7162a75e` delta only after the external-destination seam is reconciled. Preserve version-1 pending operation identity and current ledger bytes. Draft fork PR1 remains owned by its original integration lane.
3. **Storage performance already present.** All 76 nonblank production lines introduced by `ba65eb1d` occur exactly in product. `NotesSyncEntryWindowTests.swift` and `NotesSyncLargeInventoryTests.swift` are blob-identical. The earlier accepted 10,000-write/100-batch evidence remains source-attributed; do not repeat it solely because its branch is divergent. Only two diagnostic tools are absent, and both are already available in PRO01/P2. Any changed current storage interaction still needs its own focused regression gate.
4. **Reminder cleanup already present.** Product `ReminderPresentationUITests.swift` (blob `596bb4c8d9e944bfd2e3280cf306970ddf3fc89b`) contains unique library identity, per-library reminder lookup, explicit cleanup in both scenarios and teardown fallback, preserving fork English/Hebrew scenarios. Upstream PR425 remains open; no duplicate product cherry-pick is needed.
5. **Nextcloud pause is genuinely missing.** Product manager blob `085da971d8f37dd6cbe766ad51eb8ea6a24dbd39` lacks the owned task, cooperative pause, persisted paused state and parent-cancellation handling present in donor blob `dac5f0dabe3b4d4e997eded918acae779edb4705`. Lane C/E owns the narrow intake; original 2-case lifecycle and unchanged 19-case engine/WebDAV receipts must retain their actual sources.
6. **Experimental storage remains isolated.** `docs/pro03-unified-documents-20261201` contains the managed-rich experiment plus contract instructions, not merely documentation. Its AGENTS explicitly requires one original authority and keeps non-E2EE experimental routes isolated. Do not merge the entire branch into the production route.

## Upstream agreement

Lukas' current main has no newer change beyond `705a1d3e`. PR399 merged with maintainer changes to coordination, Inbox fallback and macOS presentation. Contributions 412–414 were closed after selected changes landed through 422–424. PR425 is still open and unchanged. Issue417 contains our ownership request only; no maintainer response was observed.

Keep full localization, Hebrew reminders, two-way Apple Notes, ledger/Live Activity/Shortcuts, Nextcloud and private integrations in the fork. Follow the agreed single-change RTL sequence and wait for maintainer response before a new upstream PR. Preserve current reviewed TextKit insertion-point behavior rather than restoring the earlier glyph-box strategy.

Sources: [#409](https://github.com/lukaskaibel/notebook/issues/409#issuecomment-7377287483), [#410](https://github.com/lukaskaibel/notebook/issues/410#issuecomment-7377287025), [#417 request](https://github.com/lukaskaibel/notebook/issues/417#issuecomment-7377478426), [#425](https://github.com/lukaskaibel/notebook/pull/425).

## Local and unpushed-source recovery

The GCP audit is read-only outside these two report files. It examined immediate Notebook-named candidates under `/mnt/development/projects`, canonical worktrees and 26 saved Git bundles. At observation, the canonical repo plus four newly assigned recovery worktrees were clean at product `8cd13b0`; the older local `feat/hebrew-localization` ref still pointed to `bd8fdad`, while `origin/feat/hebrew-localization` pointed to `8cd13b0`. There were no local-branch-only commits against that known remote in the current canonical repository before the recovery workers wrote changes.

Fifteen historical worktrees retain `.git` pointers into common directories that no longer exist. They were not repaired, reset, pruned or deleted. A bounded source/text scan checked **6,437 files**: **6,401** match exact blobs in one of the 60 published branch heads; **36 occurrences (27 distinct blobs)** did not match those HEAD snapshots. The companion JSON retains every unresolved path, Git blob and SHA-256. This is not a claim that 27 unpublished changes exist: older committed versions can be absent from current branch heads. A later bounded remote-object follow-up is recorded below; the opening HEAD-only counts and all original paths/hashes remain intact.

Twenty-one of 26 bundle heads are verified ancestors of product. The remaining 5 are four acceptance-guide stages plus the separate upstream reminder PR425 source. Preserve these bundles and their original evidence. Do not relabel old physical acceptance as current. The full historical reachable-object walk timed out at 40 seconds; a later bounded object-type probe timed out at 30 seconds. Neither supplies a passing provenance result. The successful bounded snapshot comparison remains separate from those failed probes.

A matching directory, `managed-native-notebook-network-20261201`, belongs to the original native-store owner and has 9 dirty paths. It was only observed; none were changed or taken over. Mac/Windows worktrees and any nested repositories outside this stated scope remain the coordinator/native owners' inventory responsibility.

### Orphan source snapshot summary

| Worktree | Checked files | Exact published-head blobs | Unmatched occurrences |
| --- | ---: | ---: | ---: |
| `notebook-apple-sync-20261129` | 391 | 390 | 1 |
| `notebook-integration-20261129` | 413 | 413 | 0 |
| `notebook-mac-sync-qa-20261130` | 461 | 461 | 0 |
| `notebook-managed-recovery-20261201` | 518 | 518 | 0 |
| `notebook-native-export-20261206` | 619 | 619 | 0 |
| `notebook-nextcloud-20261129` | 389 | 389 | 0 |
| `notebook-shortcuts-final-20261203` | 552 | 551 | 1 |
| `notebook-upstream-storage-20261129` | 372 | 357 | 15 |
| `notebook-wave3-core-20261129` | 445 | 442 | 3 |
| `notebook-wave3-integration-20261129` | 450 | 450 | 0 |
| `notebook-wave3-live-20261129` | 416 | 410 | 6 |
| `notebook-wave3-shortcuts-20261129` | 422 | 416 | 6 |
| `notebook-wave3-uiqa-20261129` | 425 | 421 | 4 |
| `notebook-webarchive-fidelity-20261204` | 561 | 561 | 0 |
| `p1-managed-assets-notebook-20261201` | 3 | 3 | 0 |

## Historical blob follow-up and source handoff

A bounded GitHub object lookup resolved **25 of the 27** distinct historical blobs: the returned UTF-8 content recomputes to the exact Git blob hash of the retained local file. This accounts for **34 of the 36** unmatched file occurrences. There were no content-hash mismatches. The companion JSON records each object URL and result. This is evidence of remotely available historical content; it does not recreate missing Git indexes or prove a particular branch's former dirty state.

Two exact objects returned `NOT_FOUND`. Neither 404 is treated as proof of unpublished development:

| Retained residual | Git blob | Decision |
| --- | --- | --- |
| `notebook-apple-sync-20261129/.../UI/AppleNotesSyncSettings.swift` | `f2c318f727711b6dfe12b0b53c3d2885d5194049` | Preserve 10,052 bytes, SHA-256 `1241508979f30c394f6663b2406e0dcc4e70db3b5a8cb386d1a594a1809a18df`. Its historical 169-line destination/export-folder UI is superseded by the current 657-line guarded sync/catalog/recovery surface. Do not graft it over current Apple Notes. |
| `notebook-wave3-shortcuts-20261129/.../native-qa-status/Notebook-QA-Sync-Status.signing-receipt.json` | `e3dd4e4497930f0bbe8aeb9631e7092436676aa6` | Preserve generated evidence, 906 bytes, SHA-256 `35a6b74970447cec3696bd9f12e32681c7ece2fd7c8bb5b24695ce29426b25d7`. Original receipt is dated 29 November and explicitly records native import and native execution as false. It is artifact-signing evidence only. |

No legacy worktree, residual file or bundle was changed, repaired or deleted. The prior timed-out history probes remain failed observations, separate from this successful exact-content lookup. Original owner/index reconstruction and out-of-scope host inventories remain open.

The first scoped SDK handoff is [`ba393eb07440a8484ed0f25f9fe67eb452a51f0c`](https://github.com/davidpovarsky/notebook-hebrew/commit/ba393eb07440a8484ed0f25f9fe67eb452a51f0c) on `feature/notebook-editor-sdk-recovery-20261209-f19b6fc7`. Six original SDK files and both original test files match P2 donor blobs exactly. The sole existing Swift file changed by A is `FormatCommand.swift`; the four original editor-core files remain B's exclusive ownership. The focused core-hooks patch is SHA-256 `8afe17047ee269067e15203d0228be1723de0fc518ee29eab79d8e4f2d160189`.

The patch passed `git apply --check` against product `8cd13b0`, and the complete staged source passed `git diff --check`. An initial whitespace check found only blank context-marker lines inside the patch artifact; normalizing those markers retained the same hunks and both checks then passed. A normal push and exact remote-ref readback verified the SDK handoff. These are source checks: A launched no native build or test. The coordinator owns the combined native gate after B composes the current editor hooks.

## Safe intake sequence

1. Keep current product `8cd13b0` and create isolated worktrees with explicit path ownership; root owns the central integration branch.
2. Recover the original EditorSDK API directory and minimal current-editor hooks; coordinate overlapping EditorController edits with MiniApps lane B. Preserve current RichStyleRenderer, calendar and previews.
3. Bring the original MiniApps consumer/picker, current approved Hanlin runtime and durable instance placement into the original native editor. Existence of the optional package does not prove inline execution, persisted state or seven requested application scenarios.
4. Apply the independent Nextcloud lifecycle intake with exact donor/source evidence.
5. Reconcile original Hanlin/Torah/UnifiedDocuments providers after owner ACK and current dependency pins; keep unsupported storage capabilities unavailable until accepted. Apply originalSourceID through its reconciled current seam.
6. Run changed native/UI/security and release gates once per assigned owner. No new runtime or receipt source is justified by this audit.
7. Integrate accepted sources normally; publish a source-identified TestFlight wave and independently verify Apple status. Maintain the branch inventory as recovery branches are published. Main normalization remains a controlled publication decision.

## Check outcomes

| Check | Result | Scope |
| --- | --- | --- |
| `A-branch60` | PASSED | 60 branch heads and ancestry compared to product; final empty pagination page observed. |
| `A-content30` | PASSED | 30 divergent branch trees and explicit dispositions reviewed; not a claim that all changes were integrated. |
| `A-local-snapshot` | PASSED | GCP top-level Notebook candidates, current worktrees, 26 bundle heads and 6,437 selected text/source files from 15 orphan worktrees inspected read-only. |
| `A-local-remote25` | PASSED | 25 historical blobs / 34 occurrences fetched from GitHub and recomputed to exact Git blob identity; 2 NOT_FOUND residuals retained separately. |
| `A-local-unique` | INCOMPLETE | Missing legacy common directories prevent original index/dirty reconstruction. The 2 remaining blobs have preserve-only dispositions; Mac/Windows inventories remain coordinator/native-owner work. |

This lane ran no application test suite and made no release claim. The SDK source handoff is recorded separately from application acceptance. Documentation verification is limited to JSON shape/counts, exact branch/source identities and `git diff --check`. The final commit and push receipt are returned to the coordinator separately.

## Windows bare repository follow-up — original eight heads

Root observed the Windows repository read-only at **2026-12-08T23:25:28.7269280Z**. A read the resulting inventory and independently resolved all eight full commit IDs against the opening remote inventory and existing content decisions; A did not run another Windows scan. The source is `C:\Users\DAVID\Code\notebook-upstream-sync-publish-20261202.git`. The evidence is [Notebook-Windows-Inventory-20261209.json](Notebook-Windows-Inventory-20261209.json), SHA-256 `4df9eb9ed868b31abe340b06a80aea9655faab72f11687ae74dcb9a6f6d88d84`.

Each of the eight local heads equals its recorded origin-tracking head and the previously audited GitHub head. This bounded repository contributes no new unpushed branch head to the integration backlog. Existing reviewed-content decisions remain in force:

| Local branch | Full SHA | Existing disposition |
|---|---|---|
| `contrib/outline-direction-20261202` | `8c92d212c4f3f4f139f0c155e8657e98ed0543d5` | REUSE_UPSTREAM |
| `contrib/reminder-tests-20261202` | `17086ff88e46666b81e660ea71173af0808245ff` | SUPERSEDED |
| `contrib/rtl-glyphs-tables-20261202` | `211980ee60c2e811df9a5119005dcf3a624791e7` | REUSE_REVIEWED_SPLIT |
| `integration/upstream-sync-20261202` | `962eb6ae729dd1c76915d79a8a556dd5e0dda59d` | ALREADY_CONTAINED |
| `upstream/bidi-table-caret-20261202` | `75fb55d8a6d8c131bbfc32bc514b88581ae2e63a` | SUPERSEDED_BY_REVIEW |
| `upstream/control-glyph-flags-20261202` | `98ca4289749887e3abd5e67439e8bb6cee0b6b00` | RETAIN_FORK_REVIEW |
| `upstream/notes-list-reminder-regression-20261202` | `8e4734b26e71b3b447d1aa4ea991898d01e96630` | SUPERSEDED |
| `upstream/outline-content-direction-20261202` | `9d38dfb7e0f6bcb9279e2bb475eae1e21ba7b6ae` | SUPERSEDED_BY_REVIEW |

The integration head is already contained; the outline, table/caret and reminder branches retain the previously documented upstream review or supersession decisions. `upstream/control-glyph-flags-20261202` remains a focused fork/upstream review item, not an instruction to overwrite the current editor. No historical branch or metadata ref was deleted, merged again or rewritten.

The bare repository also preserves release metadata `368710373f4616058a188ae465591cc17f16db91` and older upstream metadata `4f789ab308adf8c62364b5f1f1fdc961b15504de`. These historical synchronization pointers are not the current product or current Lukas head. The reported release handoff directory is not a Git repository.

`A-Windows-known8` is **PASS for the eight enumerated heads only**. The inventory covered bounded C: development roots. G: returned OS access denied; no permissions were changed and that coverage remains open. This follow-up does not close the GCP orphan-index residuals or certify every local worktree, unreachable object or host. The opening 60-head/30-disposition counts are preserved as their original snapshot.
