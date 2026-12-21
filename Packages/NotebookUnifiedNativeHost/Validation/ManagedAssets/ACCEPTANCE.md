# Original managed PNG/PDF consumer acceptance

Status: **SOURCE CANDIDATE — APPLE TYPECHECK AND NATIVE NOT_RUN**.

This separate fixture exercises Notebook's real `readExportSnapshot`,
`readExportAssetPage` and `readExportAsset` calls with the original native
application/workspace and public original SDK. It is not an assertion about
structural `managed_asset` rows, rich-document epochs, unknown structural
rows, PDF conversion, cross-peer synchronization or PRO-02's batch ACK ledger.
Those acceptances remain separate.

## Concrete native scenario

The test creates one fresh protected native account and Space using the original
owner. Source-v1 prepares and commits two actual signed documents while its
caller retains serialized operation bytes and selected verified outcome fields
in protected, synchronized test files. These files are fixture evidence only.

The original adapter reads the current native snapshot before each real CAS
upload. It uploads the original one-pixel PNG and the original valid one-page
PDF fixture. Apple image/PDF parsers verify the fixture types before upload.
Notebook then lists and downloads the original attachments, checks their exact
bytes, SHA-256, MIME, names and signed document identity, and preserves the
Hebrew paragraph.

The test requires refusal when an asset is supplied with another real signed
document or when the logical identity is relabelled. It retires the child while
the original workspace remains live and requires all three Notebook export
entry points to refuse that child. A new child on the same original owner must
still read the exact retained attachments. The document's native version and
Markdown, and both caller journals, must remain unchanged throughout export.

No source-v1 replay, replacement service, hidden SPI, custom transport, new
runtime flag, native capability waiver or producer implementation enters this
fixture. The original managed asset upload owns its normal durable journal and
native readback; this test does not invent a batch asset-outcome contract.

## Original inputs

- Original anytype cohort: `e16c4ddffa7b6e594e50a2296b36556398c902c3`.
- Original PNG bytes: `Modules/PinkhaAnyHost/Tests/PinkhaAnyHostTests/ManagedAssetsBindingTests.swift`.
- Original `tinyPDF` function body:
  `Modules/PinkhaAnyNative/Tests/PinkhaAnyNativeTests/UnifiedDocumentsNativeHostedTests.swift`.
- Original `ManagedDocumentsAdapter.attachAsset`, source-v1 and native workspace
  APIs are used unchanged. The guarded original producer test is a source of
  fixture bytes only; its build flags/SPI are not enabled here.

## Existing host preparation

Use the existing `Validation/prepare-host.py` with the new selector:

```text
--fixture managed-assets
```

and the exact committed Notebook revision plus the already required absolute
original Unified Documents and TorahInspectorKit roots. Use a new private
output directory. The default managed-editor fixture and the separate
source-inspection fixture remain unchanged.

Exact selected method:

`NotebookUnifiedNativeHostTests/NotebookNativeManagedAssetsHostedTests/testOriginalPNGAndPDFExportPreservesBytesAndRefusesRetiredChild`

The existing preparer binds the same original empty native host, Keychain
entitlements, original NotebookKit resource finalization and Swift/Cxx setup.
Preparation is source-only. Actual Apple entry still requires a coherent
original installed application graph/catalog, original native artifact check,
fresh resource admission, an exact built-host descriptor and real raw XCTest
results. A parse or prepared project does not satisfy those gates.

## Consumer upload successor

The successor exercises `NotebookNativeManagedEditor.attachImportedAsset`,
which delegates to the unchanged original adapter/uploader inside the original
workspace slot. Its callback retains the original Codable asset reference under
the same operation UUID before the final child fence. The PDF callback then
retires that child. The upload has produced a verified original outcome, while
the Notebook method must fail with `ownerRevoked`; these are different results.
The test reads the retained original receipt and does not repeat the upload.
Fresh children must export the same bytes and preserve those receipt files.
The earlier source39c0 host receipt remains bound to that earlier export-only
fixture; it does not qualify this upload successor. All Native gates remain open.
