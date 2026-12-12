# Sync174 production-source candidate — 2026-12-11

Status: the reviewed source compiled once with full graph equality and signed once successfully. The signed artifact is NOT_ELIGIBLE_FOR_CATALOG_PENDING_NAME_BINDING: the prepared .signed output basename was also sent to the original signing service as the shortcut name. The compiled workflow name remains Notebook Notes Sync; the signed artifact has only AEA1-header verification and its native import name is unobserved. See SIGNING-QUALIFICATION.json. No repeat signing, native import/execution, iCloud sharing or catalog selection has occurred.

## Purpose and exact change

The original shipping Sync172 passes a named WebArchive directly into Batch files. Actual QA175 Hebrew attempt03 failed before SDK commit when the system attempted to decode an INFile whose temporary archive path no longer existed. The isolated QA177 successor inserted the native Base64 Encode (no line breaks) and Decode actions before the existing Set Name. That Mac synthetic run subsequently returned an exact durable ACK and preserved the Hebrew content, original archive and PNG.

This production candidate ports only those two native actions and the existing Set Name input. It keeps the original workflow name Notebook Notes Sync. The original shipping source, signed Sync172, Resume4, distribution.json, app resources and Swift sources are unchanged.

| Production action | Sync172 index | Sync174 index | Change |
| --- | ---: | ---: | --- |
| Export whole note as WebArchive | 155 | 155 | None |
| Base64 Encode, no line breaks | — | 156 | Exact proved native QA177 action |
| Base64 Decode | — | 157 | Exact proved native QA177 action |
| Rich archive filename | 156 | 158 | None |
| Set Name | 157 | 159 | Only WFInput now references Decode |
| Append to Batch files | 158 | 160 | None |
| Before-commit heartbeat | 162 | 164 | None |
| Commit selected batch | 163 | 165 | None |
| Continue from durable ACK | 165 | 167 | None |
| Return Sync result | 171 | 173 | None |

Indices are zero based. The complete original production notification triggers, checkpoint, prepare, pending changes, Create/Append guards, acknowledgements and continuation remain unchanged. This is not the QA manual175/177 workflow: no QA bundle routing, synthetic folder, session, source-note ID or pendingChanges hard stop was added.

## Reproduction and source checks

Run the new generate.py only in this candidate directory. It imports the exact original shipping generator, uses its original native Cherri renderer, and writes source plus JSON review data. It does not emit an unsigned plist or invoke a compiler/signer. Output creation is exclusive so a previous preparation is not silently overwritten.

The source comparison proves:

- The original generator reproduces the shipping172 Cherri source byte for byte.
- Exactly two native actions are added; the only changed existing parameter is Set Name WFInput.
- Removing those two actions and restoring that input returns the full original graph and original Cherri source bytes.
- All 14 production Notebook AppIntent dictionaries and the workflow header/triggers are identical.
- Existing action UUID presence/order, control-group structure and all ActionOutput references remain valid.
- The new two-action data is exactly the accepted QA177 compiled/native data; no workflow-level QA state is imported.

EXPECTED-GRAPH.json is a review oracle, not a compiled shortcut. SOURCE-PROVENANCE.json binds the original source/release artifacts, the exact proved native carrier and the new source. SOURCE-GRAPH-COMPARISON.json records source checks only. The old five source tests and earlier native runs were not rerun or counted anew.

## Next controlled stages

After root source review, compile once with the approved Cherri source 174bddee87313445c3ce16e2e27af696bbe118f5 and binary a30caee10b12b76ad98edcea31e7a50e2bc75cb288ce8834fdd07c7db64261e7. Use the original compile --skip-sign route, then compare the actual compiled graph to EXPECTED-GRAPH.json before the one original hubsign call. Preserve the exact source, unsigned and signed bytes and manifest.

No production shortcut is imported, replaced or executed by this preparation. Selecting a new immutable signed download in distribution.json and normal iCloud sharing are separate coordinated steps. Resume4 does not change. Existing Notes ledgers and uncertain outbox writes are untouched.

## Limits

The positive materialization evidence is a Mac QA run on three synthetic notes; it does not prove the production notification trigger, physical iPad installation/replacement, locked/background execution, a 100-note batch or large attachments. Base64 creates an additional in-memory representation; actual attachment/batch memory and duration remain native acceptance requirements. This candidate does not alter app-owned source identity, claims, durable ACK authority, retry policy or unsupported Apple Notes operations.
