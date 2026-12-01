# Notes PDF WebArchive follow-up — 2026-12-01

## Candidate scope and provenance

The original source work is based on shipping app commit 1f796bd52ef0009b290f84b51b926ca783e4ea79. It is now integrated as **1.5.2 / 2026120102** candidate c562bac5bfa2f68468a610430833eae3876faa7d on codex/notebook-pdf-release-20261201. The delivered 1.5.1 app and signed pair retain their own release record. See [the 1.5.2 acceptance record](../Notes-Sync-1.5.2-Release.md) for current delivery gates.

The sole native owner captured a synthetic Notes WebArchive. The archive contains a top-level WebSubresources entry declared application/pdf, beginning with %PDF-, while its main HTML refers to the PDF through an image element. The current V7 bridge converts Notes to WebArchive, then forwards only the Detect Images result. The PDF resource is therefore available in the source representation but absent from the files handed to the app.

| Evidence | Bytes | SHA-256 |
|---|---:|---|
| Captured-Exact-PDF-Note.webarchive | 6,517 | d850b98167ff06f1fbeeaffb855dc7de8cfa9705a7fdc1c9028a871150480b58 |
| Embedded application/pdf resource | 4,502 | c539f27bf4dd70c7f8901c7a615df929ec403eb06f9e7743ed7fb023bcf0ef5f |

The captured fixture is retained once under Packages/NotesSyncKit/Tests/NotesSyncKitTests/Fixtures/. It contains synthetic QA material. Notes transformed the originally supplied PDF: acceptance compares the imported file with the **captured embedded resource**, not the pre-Notes input.

## Change

The source-only bridge adds three actions after the existing WebArchive conversion: form the reserved exportBasename plus .webarchive, name that archive, and append it to Batch files. It retains all existing image, outgoing, ACK, checkpoint and continuation actions. The original V7 source and generated artifacts remain untouched.

NotesSyncWebArchive in the reusable SDK decodes the property list, extracts PDF resources with matching MIME and %PDF- header, and returns their original bytes. It does not decode WebResourceResponse keyed archives, execute HTML, read a private Notes database, open resource paths or fetch URLs.

The existing Notebook batch adapter consumes only the companion whose name matches the persisted source reservation. PDF aliases include that reservation and the normalized resource path; duplicate source addresses are rejected. Unique full URLs and filenames can relink existing Markdown references. An ambiguous filename is not assigned to an arbitrary resource: the PDFs remain separately linked. A PDF omitted by Markdown conversion is appended as an attachment link. Existing content-addressed storage, conflict handling and commit receipts remain the single persistence path.

Parsing finishes for the batch before the core commit is invoked. An invalid archive or PDF causes failure without advancing the checkpoint or returning a successful ACK. Older image-only bridges remain accepted without a companion. The old released app does not understand a companion and must not be paired with the new source.

## Bounds and limits

| Boundary | Behavior |
|---|---|
| Archive bytes | At most 32 MiB per selected-note companion. |
| Main HTML data | Must be a text/html WebMainResource with Data at most 8 MiB; it is not rendered. |
| Subresources | At most 1,024 top-level resource dictionaries. |
| PDF bytes | At most 16 MiB per PDF; declared MIME and PDF header must agree. |
| Existing batch limits | 100 reserved notes, 10,000 supplied files, 128 MiB supplied data, 64 MiB combined extracted PDF/image assets per note remain enforced. |
| Resource addresses | Local file identifiers only; no authority, query, fragment, control characters, traversal, encoded separators or double-encoded percent ambiguity. The identifiers are never opened. |
| Duplicate PDF identity | Duplicate normalized resource paths fail the batch, including equivalent percent encodings. Identical filenames in distinct paths remain distinct attachments. |
| Nested frames | Nonempty WebSubframeArchives are explicitly rejected. The captured Notes fixture has no frames; recursive preservation is not claimed. |
| Other formats | Existing image export remains unchanged. Scan packages, audio and arbitrary non-PDF attachment formats are outside this candidate's acceptance. |
| PDF validity | MIME/header and byte-preservation checks are not a full PDF renderer/security analysis. Native acceptance must open the actual imported fixture. |

Resource ordering and archived response metadata do not alter the PDF attachment order or identity. The HTML companion is supplementary; the existing Markdown export remains the note-body source.

## Focused verification

| Verification | Current recorded status |
|---|---|
| Static source delta and exact fixture provenance | **PASS 9/9** on Google; receipt at Documentation/QA/Evidence/PDF-WebArchive-20261201/source-contract.json. |
| SDK parser XCTest suite | **9/9 PASS** on the Mac; exact tested product bytes reused. |
| Notebook adapter/durable receipt XCTest suite | **6 unique cases accepted**: five initial passes plus the corrected identity-expectation case; original failure retained. |
| Regenerated native Shortcut and actual Notes PDF import | NOT_RUN; no regeneration/signing performed in this lane. |
| Real physical iPad import/background behavior | NOT_RUN; separate device gate. |

The native receipts are retained in [the original run](Evidence/PDF-WebArchive-20261201/native-focused-tests-2b3082d.json) and [single corrected-case rerun](Evidence/PDF-WebArchive-20261201/host-corrected-single-3d8226.json). The original host receipt remains FAILED because one test expectation was wrong. The test-only fix also verifies persisted native identity directly; product bytes are unchanged. The [reuse proof](Evidence/PDF-WebArchive-20261201/native-test-reuse.json) binds the accepted 15 unique tests to the integrated candidate.

The SDK suite contains **9 tests** and covers the exact captured PDF hash, binary/XML forms, unchanged image routing, MIME/signature mismatch, hostile/malformed URL identifiers, duplicate addresses, stable ordering, malformed property lists, nested frames and size/count bounds.

The Notebook suite contains **6 tests** and uses the same exact captured fixture from the sibling SDK test directory. Run it from a complete source checkout. It covers byte-identical durable PDF import and ACK replay, source association in a mixed PDF/image batch, legacy image-only input, failure without notes/checkpoint advancement, foreign companion refusal, unsafe addresses, ambiguous names and stable resource order.

### Commands for the sole Mac owner

Use an isolated candidate checkout and the existing authorized build/cache routing. No second owner should run these concurrently.

    swift test --package-path Packages/NotesSyncKit --filter NotesSyncWebArchiveTests
    swift test --package-path Packages/NotebookKit --filter AppleNotesSyncWebArchiveTests

The second command uses the existing NotebookKit Apple platform/dependency setup. Reuse the established invocation if its toolchain requires a destination override.

After those pass, the native owner can compile the new Cherri source using the already-verified compiler workflow. Expected source action count: **134**, versus **131** in the unchanged baseline. Verify that the archive companion saved by Shortcuts is the same resource representation expected by the parser; do not infer that from source inspection.

Use only a selected synthetic PDF note and a synthetic PNG control. Confirm the imported PDF opens, its bytes/hash match the captured resource, the body link points to its local content-addressed asset, the source identity is unchanged, the original image bytes still match, and replay produces no duplicate note or asset. Retain the exact source SHA, toolchain, generated artifact hash, execution receipt and imported-file hashes. Versioning, signing and release decisions belong to the coordinator/native owner.
