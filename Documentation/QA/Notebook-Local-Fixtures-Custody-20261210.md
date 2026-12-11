# Notebook synthetic fixture archive custody — 2026-12-10

The closed deterministic fixture set has a verified encrypted archive and a fresh Mac2 restore. It contains **1,033 fixture payload files (35,341,953 bytes), plus one 245,037-byte manifest**, or 1,034 regular files and 35,586,990 bytes in total. Ten directory entries complete the 1,044-member archive. The fixtures are preparation for real app tests; this receipt does not accept Notebook, PDFKit, Apple Notes, provider access, or long soaks.

Archive: `notebook-local-fixtures-d2f85ca0-01.tar.gz`, 35,152,530 bytes, SHA-256 `d99af0d39b0d373430a5e6921d597906fb9a7e32d0d7afc8b76608ef7ec10810`.

Encrypted logical remote: `dev_archive_crypt:evidence/notebook-hebrew/local-fixtures-d2f85ca0-01/notebook-local-fixtures-d2f85ca0-01.tar.gz`.

Manifest SHA-256: `129e741303f5a5471f2e0bbe3b014915e493be31540a73f74745ee3b2c8402cd`.

The original authorized archive helper was independently hash-verified and reported READY on Mac2. A separately admitted data-only stage transferred the closed GCP archive with unchanged SHA. Actual PUT completed at 17:58:50 UTC and a fresh GET at 17:58:59 UTC. The original source and local copies remain retained. The helper's existing shared-client retirement notice is retained in raw stderr; no account, configuration, key or OAuth change was made.

## Preserved failures and exact correction

The first Mac1 stage refused before writes because its original admission required pressure level 1 and observed level 2. It did not create a transfer or change the original guard. The independently qualified Mac2 stage observed pressure 1 and adequate measured capacity.

The initial Mac2 validation compared every tar regular member against the manifest's payload-only count. That assertion failed after successful PUT, GET, SHA checks and metadata comparison. The manifest intentionally does not include itself. The failed receipt is preserved as `INITIAL-COUNT-ASSERTION-FAILED.json`; its SHA is `06e98d5f17bcfc7f238bcf1d7309f80bd59ceab3134efdb67773099b3fcbf1ef`.

A separate read-only qualification matched the complete tar member set to all 1,033 exact manifest paths plus `MANIFEST.json`, then compared every manifest payload hash and every tar member's size, hash, mode and PAX modification-time nanoseconds against the existing fresh extraction. It did not repeat the transfer, extraction or metadata writes. The final qualification SHA is `5dacb0c60dc2aad152956dedd6b5cd910c7eb50f5b83b67911d6056762695c58`. Linux ownership 999 is explicitly mapped to Mac user 501; cross-host UID identity is not claimed.

Original controller 36603 and helper groups 36606 and 36677 were independently absent in paired observations. No unrelated process or data was changed. The maximum observed owned RSS during transfer was 150,929,408 bytes, within the 256 MiB forecast. This releases the finite 128 MiB/.25 GiB archive phase, without any reclaimed-capacity claim.

## Test input location and next acceptance

The verified Mac2 golden inputs are at `/Users/m1/builds/notebook-sync-quality-d2f85ca0/evidence/fixture-custody-mac2-01/fresh-extraction/local-fixtures-01`. Use separate copies for editable tests. The set includes 1,000 Markdown documents, Hebrew/English/AsciiDoc inputs, 24 distinct PNG resources, and valid 3-, 16- and 64-page PDFs. Existing independent rendering of all 83 PDF pages remains a separate preparation receipt. None of this repeats the accepted original 10,000-note/100-ACK cohort.

Machine-readable admission, both original helper receipts, the preserved failure, the exact corrected qualification and the full restored member inventory are under `Evidence/Local-Fixtures-Custody-20261210/`.
