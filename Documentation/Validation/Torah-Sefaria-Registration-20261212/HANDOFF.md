# Sefaria registration and search correction

This isolated leaf fixes the Sefaria owner already installed by Notebook. The owner now supplies the original provider registry to the original TorahInspector repository and enables that registry's existing online-search path. It retains one PinkhaSharedTorahService with localRuntime nil. The existing explicit reference lookup prepares the original Sefaria registration; the original Sheet then uses that same registry and transport.

The source selection is resolved through the original provider and retains its actual expectedSource. Original native selection, source verification, host generation, insertion consent and document-save boundaries remain unchanged. No Otzaria or Zayit engine, corpus permission, AI service, authenticated principal or shared-write authority is added.

## Retirement boundary

invalidateAndDrainRegistration closes the owner's admission synchronously and joins original preparation and registration retirement. The original registry unregister operation removes its entry; it does not join an already admitted source or HTTP caller. Existing lookup and Sheet tasks retain their own work and cancellation/source fences. This leaf does not claim a full network drain.

## Focused cases

The new NotebookSefariaSourceOwnerTests contains exactly two cases:

- testOriginalSefariaSearchRegistrationIsLazyAndRetires checks no request during construction, original lazy registration on explicit lookup, the actual GET followed by the actual search POST /api/search-wrapper, the original providerFailure result from a deliberately refusing HTTP witness, and registration retirement.
- testRetiredSefariaOwnerCannotRegisterOrBeginLookup checks that a retired owner cannot register or begin the original lookup.

Both use the original provider and registry. The witness refuses delivery at the existing TorahHTTPTransport boundary; it is not a replacement provider or a live-network success. The Package change declares the existing PinkhaKit product directly for this test target only. Package URLs, versions, revisions and lockfiles are unchanged.

## Validation and next execution

Root independently cleared production diff ce91f219; Editor independently cleared the two tests and import change. Exact reviews and source binding are alongside this file. The four source files match their reviewed hashes. The existing Session15 and Workspace14 fixture/source hashes remain unchanged.

Compilation, parsing and both new native cases are NOT_RUN. Historical Session15 and Workspace14 passes do not qualify this changed owner. The retained original Session15 SwiftPM route and its actual source/dependency/toolchain receipts are documented in ORIGINAL-SESSION15-TWO-CASE-ROUTE-ASSESSMENT.json. It is a candidate route for these two cases after genuine source, cache and capacity qualification; it is not a new harness or an admission. No Mac operation was performed for this source leaf.
