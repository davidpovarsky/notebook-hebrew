# Hebrew image note: retained comparison target

This packet supplies the comparison target for the next **actual** Notebook import of **NBQ edd324e7 02 עברית ותמונה**. It uses the original synthetic fixture, the retained native Carrier67 export and immutable application source `f0b1de974750e5430bdfc747a3568e60aaba4f57`. No converter, parser, app or shortcut was executed for this report.

## Source identity and text

The existing source is `legacy:9c4348bf66404bcef2a9328a816289e1158f90d81f3b735eb3502e8a9bf8a01e`, native Notes record `ICNote/p45`. The retained HE03 reservation names:

`nsync-07c3c140044415d7843bdb1a60f414b5c5c2c0b380055bd3aefa2df6f65be352.rich.webarchive`

The source text, in order, is:

1. NBQ edd324e7 02 עברית ותמונה
2. NOTEBOOK_SYNTHETIC_edd324e7-2d29-453a-8f02-740d0aff92e7_HE_CREATE
3. שלום מחברת — בדיקת כיווניות **טקסט מודגש** English 123
4. פסקה ראשונה
5. פסקה שנייה

The 292-byte seed HTML has an RTL outer container and bold Hebrew. It contains no image: the PNG was attached afterward by an original native operation. Its manifest was written before creation; later native readback establishes the actual Notes record.

## Exact native baseline

| Retained item | Bytes | SHA-256 |
| --- | ---: | --- |
| Original seed HTML | 292 | `e0d4f04e32b8a90b23963463b841d67483d813acdb3bf49638c1bf9681e188e6` |
| PNG fixture and native exported resource | 81 | `e3a5bdde9625acef6e340e9c288cd4c1d51717d1b14ada32dac765e092bb0f69` |
| Carrier67 HE WebArchive | 2883 | `e4090ae919bad6e37fff16a45fcdccbdff5a3b5eaa6a968adc9b308f7ffb673a` |
| Carrier67 main HTML | 1721 | `4bddac0c2fd14e8676d2e20a5c61db09c421d6d282c8adf46f78aee777717d2e` |

The native HTML has eight body paragraphs, five explicit RTL paragraphs, and two image elements pointing to `file:///fixture.png`. Its empty HTML title is separate from **two title occurrences already present in the body**: the Notes title paragraph and the seed heading converted to a bold paragraph.

The WebArchive contains **one PNG subresource**, referenced twice. Earlier native readback likewise listed two attachment entries with the **same** attachment ID `ICAttachment/p47`, following one insert intent. The original insert returned an error, so exactly-once source attachment creation remains ambiguous. Two visible placements existed before Notebook import; they are not evidence that Notebook created a duplicate.

The PNG is only **3×2 pixels, RGB, 8 bits per component**. It establishes a precise byte and reference target. It does not establish large-photo fidelity or performance.

## Expected persisted mapping

These are source-derived expectations from the unchanged renderer, SDK storage code and app normalizer. The converter was not run.

| Item | Expected mapping relative to the imported note folder |
| --- | --- |
| Embedded `file:///fixture.png` | intermediate `rich-assets/0001-fixture.png` |
| Persisted PNG | `.assets/apple-notes/e3a5bdde9625acef-0001-fixture.png` |
| Each image placement | `![fixture.png](.assets/apple-notes/e3a5bdde9625acef-0001-fixture.png)` |
| Retained actual input archive | `.assets/apple-notes/<actual-input-SHA256-first16>-source.webarchive` |

If the newly received source still has the historical two image placements, expect two Markdown references to the one PNG asset. Use the actual ledger-resolved note path; do not invent a folder or filename.

The old archive's corresponding retained filename would be `e4090ae919bad6e3-source.webarchive`, **only if the new input bytes are identical**. Later legitimate native exports can change archive metadata or serialization. Preserve the new input and require the retained original to match **that** input byte for byte, while comparing its content with this witness.

The source archive is retained as an asset after image-reference construction. This code does not automatically append a Markdown link to the original archive.

Rich formatting is carried in validated `<span data-nb-style="…">…</span>` tokens containing Base64URL-encoded style JSON. Bold, fonts and RTL may split the textual run across tokens; a raw Markdown search for one contiguous `**טקסט מודגש**` string is not a suitable gate. Check the logical text and decoded style semantics, then actual Notebook rendering. Likewise, count the original duplicated title separately from any newly introduced content.

## What the next actual run must establish

- Actual received file bytes, the exact source identity/reservation and a durable commit receipt/ledger entry for this Hebrew note.
- Persisted logical text, mixed English/Hebrew, bold Hebrew and source paragraph direction.
- One exact PNG asset and the corresponding two references, if those two source placements are still present.
- A retained original archive identical to the actual input.
- The real note and assets readable through Notebook; static comparison is not native rendering acceptance.
- Any emitted import-limitations report. This note does not cover tables, PDF or full-size photo attachment acceptance.

The previous HE03 failed before the app could decode its temporary input file and did not ACK this note. At the latest Apple-owner update, manual177 was signed/staged but had not been imported or run. This packet grants no native or ACK credit.

Full absolute evidence locations, source hashes, relevant source ranges and limitations are in `SOURCE-COMPARISON.json`. All original fixtures and failure receipts remain unchanged.
