# Original live native document composition — acceptance boundary

Status: **SOURCE ONLY**. No Apple typecheck, UI mounting, provider RPC or Native
test was executed for this view. This is not App activation or a shared-write
acceptance. The production mapping/provider source and configuration must still be located
and connected; this is not an ownership or authorization wait.

## Source and owner joins

- Notebook base: `36359603a37e8ef7c2a998e7c2d17cf246dbb6a7`.
- Original native/UD source: `e16c4ddffa7b6e594e50a2296b36556398c902c3`.
- Scene entry: `AnyNativePresentationSession` and the original generic
  `AnyNativeRootView(session:isActive:workspaceContent:)`.
- Existing owner: `AnyNativeManagedWorkspace`, its original native service,
  recovery owner and `AnyStructuralIntentJournal`.
- SDK: `ManagedDocumentsAdapter(service:workspaceID:)`; signed original
  `UnifiedDocumentReference` and canonical scope/UUID mapping.
- Notebook: existing `NotebookNativeManagedEditor`,
  `NotebookUnifiedEditorStorage`, `NotebookEditorSession` and
  `NotebookEditorView`.
- No producer implementation, native flags, SDK pin, journal, source schema,
  original fixture or App/PBX file was changed.
- Full20/current SDK preparation remains separate. SDK9de has not been installed
  or accepted for this view. The historical 73ff installation does not qualify it.

`ORIGINAL-SOURCES.json` records full hashes of the exact original files inspected.
`PARSE.json` is the first draft (96656361); `PARSE-IDENTITY02.json` is the
successor that also keys the original root by presentation object identity.
Both are syntax receipts only. The original root's own @State model made that
replacement identity necessary; the host still has to await original shutdown.

## Required real host setup

Use the original authenticated account/Space and configured presentation owner.
Do not use a fabricated service, runtime, account, document registry or mapping.
The resolver must obtain the existing importer workspace ID; the whole Codable
reference must come from the original SDK listing or the host's real persisted
reference provider. Managed identity recovery and native read policy must be the
host's original explicitly selected configuration.

The new entry exposes no creation or write controls. It does not adopt an
unaccepted structural writer or turn a Markdown projection into a full-document
mutation. If the host requires inline asset files, bind its original scoped
derived cache only after original asset digest/ACL verification.

## Separate required acceptance cases

1. Mount the original account/backup/Space UI, select a real authorized Space,
   and prove the mapping callback receives that current owner. Capture exact
   source, network/account/Space selection and actual producer capabilities.
2. List original signed documents and an original legacy/unsigned object.
   The signed row opens the same logical UUID/native object in Notebook's
   original editor; the legacy row stays visible but cannot manufacture a UUID.
3. Read a source-v1 document with the original opaque importer ID. An ID with
   different UTF-8 bytes, including NFC/NFD variants, must not alias its scope.
   A changed mapping must fail without leaving the previous page actionable.
4. Exercise actual native paging, including a continuation if an intermediate
   page has no rows. Keep the native cursor unchanged; no eager loop or invented
   end-of-list success is permitted.
5. Render the original document's read-only projection. Confirm selection,
   scrolling, Hebrew/English and dynamic type remain native Notebook behavior.
   Attempted formatting/create/save must remain refused with no native write,
   new reference registration, journal operation or ACK.
6. With an actual original scoped asset provider, confirm retained PNG/PDF/rich
   structures and byte/ACL bindings remain intact. This does not replace the
   existing separate managed-assets fixture or structural window acceptance.
7. Hold the real mapping callback during an original owner operation, then
   revoke/background/switch account through the original lifetime. Release the
   callback and verify no stale page or editor is published. Await real drain
   and retain the original terminal error; no cleanup on transient disappearance.
8. Load a real document, go back only after the actual caller finished, and
   reopen it. Confirm ordinary child unregister keeps the parent current and
   does not duplicate a runtime, journal, mapping or document identity.
9. At the same SwiftUI position, replace the original presentation with a second
   one only after deactivation and awaited suspendAndWait of the first.
   Verify the new original root uses the second session.model, the old editor
   cannot remount, and no old authenticated content appears. Test source must
   keep the ObjectIdentifier boundary and actual old/new owner observations.
10. Close or change Space while the actual operations are finite and tracked.
    Confirm requestClose is outside the operation it drains and that its original
    account/Space transition completes. No stale process, native run or task is
    counted returned merely because the UI disappeared.

These cases require their own original Apple host and exact current cohort.
They are a concrete acceptance plan, not assertions that have passed. Existing
frozen98d/asset39/asset1281 fixtures and their receipts are unchanged.
