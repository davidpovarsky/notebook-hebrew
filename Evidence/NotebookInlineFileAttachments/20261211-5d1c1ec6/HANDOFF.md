# Inline file attachments: native acceptance and release handoff

## Problem and product change

Four adjacent PDF references in an imported Apple Notes paragraph were rendered as tiny inline image placeholders. Their fallback filenames were drawn over one another. The exact original Markdown contains four references; this fix preserves all four and their source bytes.

Product commit `b56cc7bc9fe3ac8c836c370cc6174f192e3ce539`, parent `b0f404cc318483f82bdd37d5e1dde0b2c30464f8`, routes a local inline non-image attachment through Notebook's original file-chip layout and original file link target. Whole-file clipboard export and the empty-label reading fallback remain available. Single-line PDF cards, ordinary image rendering, preview-file permissions, source storage and NoteDocument atomic publication are retained.

Only MarkdownStyler.swift, EditorController+Pasteboard.swift and EditorController+Reading.swift change in production. InlineFileAttachmentLayoutTests.swift adds four focused original EditorHarness methods.

## Actual acceptance

On 11 December 2026, the original Aqua/AppKit runner built the exact current 421-file source closure with four unchanged pinned packages, discovered the exact four new methods, and ran them without rebuilding: **4 passed, 0 failed, 0 skipped**. Build took 120.223 seconds, discovery 9.514 seconds, and the native command 12.344 seconds. The cases executed in 2.325 seconds. Full physical closure at 15:16:45 UTC verified the four recorded process/group identities absent twice, three original locks free, the owned Aqua job removed, and source/dependency hashes unchanged. No simulator or resolver was used.

| Test | Verified behavior |
| --- | --- |
| Four adjacent PDF references | All filenames laid out separately in light/dark; no glyph overlap; original source retained; original file hit targets |
| Narrow Hebrew labels | Actual native wrapping across multiple rows without overlapping labels |
| Copy, empty labels and existing media | Whole-file URL/Markdown/fragment clipboard representation, empty-label reading fallback, original PNG and standalone PDF card |
| Folder and preview policy refresh | Link invalidation on folder changes and original preview restrictions |

The unedited native PNGs are transparent textView exports. Their chip fills retain the original 12%/18% alpha and their label pixels are opaque. The product uses its original parent panel background, which this textView-only export omits. These images support the recorded geometry; full-app background contrast and external PDF-viewer opening remain separate UI acceptance work.

## Handoff

PRO-02 may integrate the product commit with the accepted Workspace14 component and its exactly-once Mac AppleNotesSyncLifecycle leaf. The evidence-only descendant containing this document does not change product source. Full app composition, visual acceptance, final product merge and TestFlight remain with the coordinated release workflow. No original imported note or user configuration was modified by these tests.

`ACCEPTANCE.json` records immutable raw receipts, source, commands and per-case outcomes. `native.log` is the actual original native output. Full host evidence remains at the recorded GCP location; process listings and unrelated host state are not copied into this source handoff.
