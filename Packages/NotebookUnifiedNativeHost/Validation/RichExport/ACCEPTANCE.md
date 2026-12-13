# Typed rich export consumer — acceptance boundary

## Exact sources

- Notebook base: `47579282c6ce721beec0fd6fd6a62b7c119dd441`.
- Required original producer successor: `74af11991e595e39188e835d03ab8c62fec77bf7`, based on `91ec1fff80ed53b190d859998f49735e3240f564`.
- Public original API: `ManagedDocumentsAdapter.readNativeRichDocument(_:epochCID:)`, `AnyStructuralRichReadObservation.requireSameWindow(AnyStructuralRichReadObservation)`.
- Existing Notebook `stageStructuralExport`, asset content reader, operation admission and source-v1 APIs remain unchanged.
- The Notebook application producer pin remains unchanged. This isolated source is not compatible with the old e16 API until the exact successor is deliberately integrated and accepted. Select it only through the existing explicit `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` override during qualification.

## Behavior

`readExportRichDocument` reads through the existing signed-reference/owner/child operation. `stageRichExport` reads typed rich content, joins it with the asset-reference window before the caller sees either, invokes the existing structural asset exporter, and compares the final entire original rich observation before returning. The original style rows, unsupported canonical rows, quote/source data and unknown fields are not flattened or rewritten.

The callback owns its existing destination and durable staging policy. Throwing, cancellation, child revocation or window/style drift leaves output partial and must not publish it. Return is neither a source import receipt nor a durable item/batch ACK. No native activation, structural journal, writer lease, account, runtime, workspace mapping, transfer schema or automatic publication is created.

## Actual component coverage and separate native gate

The producer successor contains original Host8 transport/owner tests, the original typed decoder style-only drift regression, SDK3 identity/admission tests and an external API compile witness. Their raw execution receipts establish only their stated client/decoder/API scope. They do not test Notebook's UIKit/native package or native persistence.

The following original-host acceptance remains NOT_RUN. Use the existing original generated native host, original embedded complete-rich artifact and a disposable original authenticated application/workspace. Its signed managed document and selected epoch must come from the original rich fixture/renderer. Do not replace them with a source-v1 plain paragraph, a fabricated epoch, or a production flag change. The exact original rich-fixture setup locator is still required before claiming this host candidate ready.

| Planned original-host case | Required observation |
| --- | --- |
| Existing original rich window with Hebrew/English, heading/list/check/code and unsupported row; image/PDF/file references | The caller receives the complete original rich and asset windows, all their joins match, staged original bytes/hash/MIME match native records, no write/activation is dispatched by export. |
| Read capability unavailable or foreign signed reference | Failure before the first destination callback; original source/journals unchanged. |
| Native window differs between rich and initial asset read | Original same-window failure, no staging callbacks. |
| Callback fails or revokes the child while the parent stays live | Exact failure or original owner-revoked fence, no later callback accepted; partial staged bytes retained; original native document remains readable by a legitimate successor. |
| Original qualified writer changes window during bounded asset staging | Final original asset/rich comparison rejects completion; no automatic replay or publication. |
| Same original window paired with a different valid style observation | Producer typed-to-typed decoder regression rejects it; native producer projection remains independently validated by its original contract. |

Any real native test must record exact producer/consumer/host/toolchain/asset inputs, actual selectors, signatures/resources, raw result and physical closure. No accepted frozen98d/managed-assets/recovery receipts are reassigned to this source. The original production mapping provider and three-application acceptance remain open. schema2/sharedWrites=false.
