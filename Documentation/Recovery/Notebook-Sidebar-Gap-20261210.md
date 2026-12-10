# Sidebar gap intake — 10 December 2026

**Status: OPEN_OBSERVED_NOT_YET_REPRODUCED.** The exact cold screenshot contains a visible gap between file labels 995 and 996. Source review has not established a production defect or its cause. This delivery changes only the intake documents. No original source, test, library payload, signing configuration or runtime state was changed, and no native work was launched.

## Exact input and ownership

The investigation uses Notebook `f0b1de974750e5430bdfc747a3568e60aaba4f57`, the actual source of PRO02's closed Mac PDF/attachment/1,000-document cohort. The private branch is `review/notebook-sidebar-gap-20261210-010da439` at `/mnt/development/projects/notebook-sidebar-gap-010da439`. Root assigned non-sync Sidebar investigation; the UI lane confirmed it has no writer in these files. Root still owns native allocation, and PRO02 owns the preserved app/library handoff.

Original source identities are recorded in the adjacent JSON: SidebarController blob`32d8fe99b25b0ee5070ce5a3c28711b34b87ec8b`, DebugRemote blob`6706cbea38d5a5522378bf4de436e3cc1facf12b`, and SidebarLayoutTests blob`22338bc5d369fd2336bbcee695311a3cbe62b248`.

## What the evidence establishes

The cold-qualified image `scale1000-row990-cold-qualified.png`, SHA256`961cb42c34a121585156f5f6cc4874aaefd712fc298f2b26bff7e6d7a4a34518`, was inspected directly. It shows the selected 990 document and file labels 990–995, then a large empty interval before 996. The original AX receipt independently reached the exact 990 body before this capture. Historical app PID 65254 / window 185 identify that closed attempt; they must not be reused as live identities.

The earlier image `scale1000-row990.png`, SHA256`04ab8f86c335f2ecc57d3c5d39a605e93694bb53daed980de95cc2392f242adc`, was also inspected. It actually shows document 500 and contiguous visible labels 484–500. It does not establish 990 visibility, and it cannot establish gap absence near 995.

The original source-qualified inventory contains all 1,000 distinct labels. That supports inventory completeness; it does not prove correct row geometry. The old cohort is physically closed and its files remain intact. This review does not replay or invalidate its unrelated PDF, attachment or save/readback assertions.

Closed evidence is at `/mnt/development/projects/notebook-native-evidence-d2f85ca0/mac-pdf-scale-20261210/fresh-extraction`. Every used log, JSON and image has a byte count and SHA256 in the adjacent JSON. The original QA report is [Notebook Mac PDF/scale qualification](https://github.com/davidpovarsky/notebook-hebrew/blob/8f47e5194ceb4482922f4fd5608fd1f1d5f1e446/Documentation/QA/Notebook-Mac-PDF-Scale-20261210.md).

## Source findings and limits

In the [original SidebarController](https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/Packages/NotebookKit/Sources/NotebookKit/UI/SidebarController.swift), `outlineView(_:heightOfRowByItem:)` returns `outlineView.rowHeight` for every `FileNode`. The vertical adjustment in `SidebarOutlineView.frameOfCell` applies to the distinct Open Folder entry. Its eight-point gap does not directly explain an interval between two ordinary file nodes. Recent, Tiles and file cells have separate identifiers, and the original Recent host disables intrinsic sizing. These facts constrain investigation; they are not proof that AppKit's cached or mounted geometry is correct.

The [original DebugRemote](https://github.com/davidpovarsky/notebook-hebrew/blob/f0b1de974750e5430bdfc747a3568e60aaba4f57/Packages/NotebookKit/Sources/NotebookKit/Debug/DebugRemote.swift) has a concrete instrumentation confound. `sidebarRowPoint(named:)`, used by `clickrow`, searches every preceding row with `view(atColumn:row:makeIfNecessary: true)`, then scrolls and forces a subtree layout. This can construct offscreen cells before the measured target is visible. The existing evidence does not prove that this caused the gap.

The `rows` command needs a more precise description: it reads `FileNode.name` directly and requests a constructed cell only as a fallback for other entry kinds. It does not necessarily construct all 1,000 file cells. The original native command log records `clickrow LOCAL-000990` before the qualified capture; its log has row 998, rect `(0.0,32109.0,250.0,32.0)`. That one requested row's rectangle does not establish geometry for 995/996.

Existing `SidebarLayoutTests` exercise Recent's scrollbar-width stability and horizontal card scrolling. They do not cover this 1,000-row transition. Their source remains unchanged; no test was rerun or credited by this review.

## Ready no-rebuild probe

The original app already provides `views <class>`. It traverses currently installed subviews and reports frames converted into window coordinates, without calling `makeIfNecessary` or forcing a new layout. Bare `scrollers` reads current style/sidebar/document sizes; only its `legacy` or `overlay` arguments mutate style. These commands provide useful observations without adding product instrumentation:

```text
usewindow main
windows
scrollers
views SidebarOutlineView
views NSClipView
views SidebarRowView
views SidebarFileCell
```

Root can schedule one bounded phase using the exact existing signed Debug artifact and preserved isolated library. A conservative proposed envelope is 600 seconds, 128 MiB new evidence and 1 GiB combined app/probe RSS; the prior instrumented app reached 588,890,112 bytes RSS. These are a forecast for a new joined admission, not current capacity or permission to launch. No rebuild, resolver or simulator is required.

1. Obtain PRO02's original binary/library runtime handoff and exact retained AX/dispatcher helper. Verify the artifact/source identity and library manifest. Create a new owned command/log directory; do not append to the closed historical command file.
2. Navigate through genuine Cmd-K/Return to 990. Before the baseline, avoid `clickrow`, `selectrow`, `rows`, hover and row-menu helpers, which may materialize cells. Wait for observed exact title and AX document-body equality, rather than crediting a fixed sleep.
3. Capture two settled samples at least 0.5 seconds apart: exact current PID/window, visible row labels/positions/sizes through the retained AX inspector if supported, mounted row/cell/outline/clip frames through the original commands, and an exact-window screenshot. Do not enumerate/create all offscreen row cells to measure this baseline.
4. Perform one genuine sidebar wheel movement away/back and take the same observations. Then navigate back to 500 using native search, run one original `clickrow LOCAL-000990`, verify the target again, and collect the identical samples.
5. Close normally, independently verify owned app/controller physical closure, and compare original library hashes and artifact/source identities. Retain any failed observation without replaying a write.

Persistent gaps on the ordinary native path establish a reproduction needing a source fix. A gap associated only with the helper narrows the cause but does not by itself prove all native paths safe. A clean new capture means this bounded route did not reproduce the issue; it does not erase the original observation.

Existing frame logs distinguish a large row allocation from displaced cell content. If geometry remains contiguous while the screenshot is blank, rendering/compositing still needs diagnosis. The original `views` output does not expose every internal row rectangle, so insufficient geometry must be recorded explicitly.

PRO02 helper/handoff request: `msg-a1d372851fea43588e8f334e07bcbcef`. Root intake: `msg-f5d4228573c3468fac7e52713c6c1b6a`. **Probe status remains PREPARED_NOT_RUN; no product fix is claimed.**
