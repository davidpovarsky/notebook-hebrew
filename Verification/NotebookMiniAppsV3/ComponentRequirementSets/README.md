# Original component requirement Set comparison

Product source: `9a2a7bf01c66c597f3f6b7e3293199571227973b`, based on `dce965bcdb26c13cdae14708fbf801f844c4694f`. This change adds four exact wire paths to the existing comparison whitelist in NotebookInlineMiniApps. It does not change decoding, profile authority, renderers, permissions, persistence, or SDK source.

## Why these paths are Sets

The original SDK source is frozen at `621ab8ce82f122063c0c879219cfa1b1d93fd229`. Its public Codable declarations in HanlinComponentDefinition.swift use Set for platforms, renderTargets, requiredHostCapabilities and accessibility.requiredBehaviors. The original HanlinRichDocumentController.authoringSetPaths already recognizes the corresponding paths. The consumer previously recognized the other six paths only.

The consumer compares raw JSON with the decoded/re-encoded original document to detect unsupported fields. Set iteration can change JSON array order without changing the typed value. Failing that comparison can therefore report unsupportedOriginalFields for supported component requirements. The reproduction below isolates that exact comparison boundary; it is not a complete document/native acceptance.

## Actual portable source reproduction

The GCP run compiled byte-exact declarations extracted from the original SDK and byte-exact consumer normalization snippets, with a new comparison harness. No library implementation was copied into the product. Full source inputs, extracted snippets, executable hashes, commands, actual exit codes, logs and PIDs remain in the private evidence directory named by LOCAL-INDEX.json.

- Before: four reordered-Set equivalence checks failed; seven preservation controls passed. Actual process exit 1.
- After: all eleven checks passed. Actual process exit 0.
- Both compile processes exited 0. The toolchain is recorded in Evidence/toolchain/stdout.log.
- Every launched process group was absent after its actual wait. This is Linux source execution, not Apple, SDK installation, renderer, native/UI or full Notebook acceptance.
- Duplicates remain significant; the function sorts but never deduplicates. Ordinary user-state arrays and unknown requirement arrays stay ordered. UTF-8 bytes remain significant even when Swift String considers composed/decomposed strings equal.
- The script is retained as SOURCE-COMPARISON.py for audit. It refuses an existing attempt namespace and its pre-commit base/source hashes are intentional; do not rerun accepted evidence by silently rebinding it.

## New Apple tests

NotebookComponentRequirementSetTests contains two new methods using the original public SDK types and the actual consumer function. Existing fourteen NotebookInlineMiniAppsTests methods remain byte-exact. These two new methods are **Native NOT_RUN** at this source handoff. A separate focused Apple qualification must select only this class; prior Native15 and current adapter14 acceptance is not re-used for the changed source and is not rerun for this fix.

The original iOS Native59 and UIKit mounted14 workspaces remain frozen and unchanged. Their remaining runtime gates are independent.
