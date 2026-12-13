# Typed rich export consumer — acceptance boundary

## Exact sources

- Notebook base: `47579282c6ce721beec0fd6fd6a62b7c119dd441`.
- Required original producer successor: `74af11991e595e39188e835d03ab8c62fec77bf7`, based on `91ec1fff80ed53b190d859998f49735e3240f564`.
- Public original API: `ManagedDocumentsAdapter.readNativeRichDocument(_:epochCID:)`, `AnyStructuralRichReadObservation.requireSameWindow(AnyStructuralRichReadObservation)`.
- Existing Notebook `stageStructuralExport`, asset content reader, operation admission and source-v1 APIs remain unchanged.
- The Notebook application producer pin remains unchanged. This isolated source is not compatible with the old e16 API until the exact successor is deliberately integrated and accepted. Select it only through the existing explicit `NOTEBOOK_UNIFIED_DOCUMENTS_ROOT` override during qualification.

## Behavior

`readExportRichDocument` reads through the existing signed-reference/owner/child operation. `stageRichExport` reads typed rich content, joins it with the asset-reference window before the caller sees either, invokes the existing structural asset exporter, and compares the final entire original rich observation before returning. The original style rows, unsupported canonical rows, quote/source data and unknown fields are not flattened or rewritten.

The initial epochCID is optional. An explicit renderer epoch is passed unchanged to the original native reader. With no argument, only that first read uses the producer's locked sole-active-epoch discovery. The returned rich.window.editor.epochCID is captured once and supplied to every structural-asset and final rich read. Missing, ambiguous or retired native state throws through the original API; no empty fallback, activation, second discovery or refreshed epoch is introduced. The original scope, signed identity, current ACL and child fences still execute for each call.

The callback owns its existing destination and durable staging policy. Throwing, cancellation, child revocation or window/style drift leaves output partial and must not publish it. Return is neither a source import receipt nor a durable item/batch ACK. No native activation, structural journal, writer lease, account, runtime, workspace mapping, transfer schema or automatic publication is created.

## Actual component coverage and separate native gate

The producer successor contains original Host8 transport/owner tests, the original typed decoder style-only drift regression, SDK3 identity/admission tests and an external API compile witness. Their raw execution receipts establish only their stated client/decoder/API scope. They do not test Notebook's UIKit/native package or native persistence.

The following original-host acceptance remains NOT_RUN. Use the existing original generated native host, original embedded complete-rich artifact and a disposable original authenticated application/workspace. Its signed managed document and selected epoch must come from the original rich fixture/renderer. Do not replace them with a source-v1 plain paragraph, a fabricated epoch, or a production flag change. The exact original Apple rich-fixture setup locator is still required before claiming this host candidate ready.

| Planned original-host case | Required observation |
| --- | --- |
| Sole active rich epoch, no renderer epoch argument | The first original read discovers that existing epoch; all later asset/final reads are bound to its exact returned value. Output preserves the same original window and bytes. |
| Missing or ambiguous native epoch; explicit stale epoch | The original read refuses before the first destination callback; no epoch is created and no empty export succeeds. |
| Active epoch changes after initial discovery | Subsequent reads remain bound to the captured original epoch and original window checks refuse drift; the consumer never silently rediscovers a newer epoch. |
| Existing original rich window with Hebrew/English, heading/list/check/code and unsupported row; image/PDF/file references | The caller receives the complete original rich and asset windows, all their joins match, staged original bytes/hash/MIME match native records, no write/activation is dispatched by export. |
| Read capability unavailable or foreign signed reference | Failure before the first destination callback; original source/journals unchanged. |
| Native window differs between rich and initial asset read | Original same-window failure, no staging callbacks. |
| Callback fails or revokes the child while the parent stays live | Exact failure or original owner-revoked fence, no later callback accepted; partial staged bytes retained; original native document remains readable by a legitimate successor. |
| Original qualified writer changes window during bounded asset staging | Final original asset/rich comparison rejects completion; no automatic replay or publication. |
| Same original window paired with a different valid style observation | Producer typed-to-typed decoder regression rejects it; native producer projection remains independently validated by its original contract. |

Any real native test must record exact producer/consumer/host/toolchain/asset inputs, actual selectors, signatures/resources, raw result and physical closure. No accepted frozen98d/managed-assets/recovery receipts are reassigned to this source. The original production mapping provider and three-application acceptance remain open. schema2/sharedWrites=false.

## Original setup source located; Apple setup remains separate

The exact native source 7fa218901fd30d56931903bb315c35dce34517b5 includes any/internal/pinkha/migrationnative/structural_editor_rich_read_store_test.go (SHA256 7c5f59df1bfebe1a8851ceed31a9ed9c517f3c65a8175db245a220bf33f210b7). Its real creation-v2 Store fixture creates the original seed/epoch and inserts one original heading before reading typed styles. This supplies a concrete original setup locator; it is a Go Store fixture, not a ready Notebook Apple host.

The existing Swift AnyManagedStructuralNativeTests uses a separately compiled DEBUG acceptance-only structural hook and a different embedded profile. It must not be substituted for production rich-write qualification. No acceptance hook, mutation flag or producer protocol was changed here. A public original Apple setup/current qualified producer locator remains requested from PRO-02 (msg-a97facffc41545f98aefbbef507536ef).

Native ReadStructuralEditorRich wraps one original ReadTorahQuoteInsertions. The latter captures the original projection position before refresh and checks it again under the tree lock; the observation contains no new read timestamp/signature. LocalAddSeq and LocalApplySeq already belong to the pre-existing exact editor-window comparison. The historical Go Store test zeros those two counters for a shared-window comparison, so its result does not establish repeated same-owner full-observation equality for this new consumer. That remains an explicit native acceptance gate; no field is removed or normalized by the consumer.
