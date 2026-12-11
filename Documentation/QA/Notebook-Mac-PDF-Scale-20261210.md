# Notebook Mac PDF, attachments and 1,000-document qualification — 10 December 2026

This is a completed native application cohort on frozen source f0b1de974750e5430bdfc747a3568e60aaba4f57. The broader QL-04, visual, iOS and release gates remain open.

## Actual application coverage

| Check | Observed result | Boundary |
| --- | --- | --- |
| PDF viewer | Native PDFKit counted 3/16/64 pages. Notebook rendered first/middle/last markers in nine own-window screenshots, including the real raster payload. | Mac viewer; iPad ink and physical device not run. |
| PDF zoom | Genuine native PDFKit context menu changed scale 1.11635 → 1.32757 → 1.11635 → 1.0. | App View menu attempts did not change PDF scale and are not credited. |
| Images and large attachment | Actual editor insertion saved 24 PNG references resolving to 24 distinct exact hashes. Notebook imported a 25,205,373-byte external PDF into .assets with exact hash; its card and native page64 rendered. | Local application behavior, not Apple Notes/provider acceptance. |
| 1,000 documents | Actual sidebar rows include the complete set 000001–001000. Native Cmd-K filtering shows the exact requested file first. Edit/save/warm/cold readback of LOCAL-000500 matched disk. | Sidebar visual gap between 995/996 remains open; no benchmark claim. |
| Normal cold restart | PID61154 closed normally and was absent twice; exact argv relaunched65254. Two actual AX document bodies matched files, and all1,043 library files were unchanged. | One normal restart, not 200 cycles or a long-lived soak. |

## Source and physical closure

The original Debug app and four extensions were built with Xcode27.0/27A266a. The QA bundle is com.davidpovarsky.NotebookHebrew.QA.d2f85ca0, with isolated UUID5f215a58-35aa-476b-b3f3-5e45277adf96. This ad-hoc binary does not claim distribution signing or AppIntent binding. Hebrew launch arguments were used; dark/light overrides were local NSApp instrumentation, not global settings.

Actual runtime: 18:43:54.311–18:59:29.304 UTC, 934.993seconds inside the1,200-second allocation. Controller61141 and apps61154/65254 were absent twice; runtime lock free. Physical closure SHA3289cb34212144cd50766ea6b8560da3e18c91ecc83b2b16c1595d910ab79bc4. All710 source files matched full hash/mode; strict deep signature, all1,033 golden payload hashes and the earlier four accepted documents were verified unchanged.

There are428 monitoring records, including one explicit3-second ps timeout at18:49:05. The427 numeric observations have peak RSS588,890,112bytes, pressure1 and swap0. Minimum shared free disk was29,878,067,200bytes; changes on the shared volume are not attributed to this job. The original rows inspector materializes cells, so these figures describe an instrumented cohort.

Physical footprint was measured separately:149,456,072bytes initially (recorded peak211,600,632), and334,120,328bytes later after cold reopen (recorded peak470,091,120). These are not RSS and are not a2h/8h/24h leak result.

## Failures and visual observation retained

An immediate save assertion after0.4seconds failed to observe the token. Later readback found exactly one token, without replaying the edit, and native AX plus warm/cold reopening verified it. No save-latency threshold is inferred. The first sidebar parser required .md although native labels omit it; the unchanged raw rows were subsequently qualified. An early screenshot named for990 still showed500 and is excluded from990 visibility credit.

The later cold990 capture waited for native AX to match the exact document. It shows a large blank gap between rows995/996. VISUAL-REVIEW.json records screenshot961cb42c34a121585156f5f6cc4874aaefd712fc298f2b26bff7e6d7a4a34518, PID65254/window185, input state and a focused native-scroll/settled-frame reproduction plan. This is an observed issue, not yet a reproduced source defect; non-sync UI ownership stays with PRO-01.

The original DebugRemote rightclick helper actually sends left events. It was not credited. The qualified zoom route used normal CG right-click and exact-PID AX on the visually observed Hebrew native PDFKit menu. No fake focus, registry reset, global network/security setting, foreign process, Notes, Shortcuts, AppIntent or sync control was operated.

## Evidence custody

The closed capsule is notebook-mac-pdf-scale-f0b1de97-d2f85ca0.tar.gz,15,119,709bytes, SHAc874084234a31f7f408ad3b0f5629f8ac9a25725e0238c4833f4687108a1f7ac. It has64 indexed payloads plus manifest5db24c8a4ea4c2107c3cc627d76f6d3d2efda5e1c0a3631c71ff31f4b662e31b. Mac fresh extraction verified content, modes, UID/GID, nanosecond mtime and xattrs. GCP independently verified all65 members; it does not claim Mac metadata equivalence.

Mac evidence: /Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/mac2-pdf-scale-02. GCP mirror: /mnt/development/projects/notebook-native-evidence-d2f85ca0/mac-pdf-scale-20261210. GCP custody receipt SHAd7cd57c7b8a3c93ad841dbe78a044ea768885e799516dfd577e4eecaade13e51. The capsule references existing app/golden archives rather than copying caches/source/large fixtures again.

Packaging attempt01 failed before archive creation because os.listxattr is absent in Apple Python. Attempt02 used the original qualified xattr CLI and succeeded; the failed directory remains. The encrypted PUT actually failed19:12:15 on existing Google Drive403 requests-per-minute quota while resolving the existing archive root. GET was not dispatched. No credentials/account/routing/config change or automatic retry occurred. All original files and verified mirrors remain. Failed remote phase closure SHA3f5a25bdd5bb478f698a46fdbd4f9d3a1d4ccade650df2497bbae615a4e6e6d9; archive queue returned.

## Separate recovery controller

The source under Notebook-Acceptance-20261210/runners/mac_recovery_200.py is PREPARED, not run. It uses seed202612100402, two new synthetic documents, exact-PID normal AppKit hide/foreground, real Save, disk+AX equality,200 cold readbacks,180 normal closures and20 forced stops only AFTER saved readback. It keeps failed/uncertain writes and does not replay them. Each verified cycle checkpoints; immutable25-cycle receipts permit a clean-boundary continuation. macOS orientation is explicitly skipped, not replaced by window resize.

Root has accepted the design, but actual GUI/resource admission must be freshly recorded in its plan. The hard allocation is3,600seconds, including60seconds reserved for closure; combined own RSS is monitored at1GiB and new working-file forecast128MiB. App/framework/extension members and710 source inputs are checked. No compiler or simulator is required. This is separate from the future long-lived2h/8h/24h process and cannot close save-boundary/ACK, reconnect, sanitizer or iOS gates.
