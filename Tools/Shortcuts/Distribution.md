# Notebook Shortcut distribution

The app displays separate **Notebook Notes Sync** and **Notebook Notes Resume** installation links. Each settings visit refreshes this stable catalog:

`https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json`

A catalog change can update either destination without an app rebuild. It does not replace an installed Shortcut, reset the sync ledger, run an automation, or bypass Apple's installation confirmation.

## Current destinations

- Sync: signed Fix3, 37,427 bytes, SHA-256 `8643e19a471b9c4d81c7fa76d33e121ddc48dfd9e609b9c6b030e2d18364c44f`.
- Resume: unchanged signed 1.5.2 artifact, 22,709 bytes, SHA-256 `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d`. The standalone file was extracted byte-for-byte from the previously verified ZIP; no signing or workflow changes.
- Neither entry currently contains a verified iCloud share URL. Until real URLs are published, the direct links download the signed files individually, without a ZIP or an older main Shortcut. This is a fallback, not evidence of successful native iCloud installation.
- A long press on either app link exposes its signed-file download even after an iCloud destination is configured.

## Updating or rolling back

1. Publish the exact signed `.shortcut` in `Tools/Shortcuts/Releases/<release>/`. Preserve the two exact Shortcut names. Record bytes, SHA-256 and native import/runtime evidence.
2. In the authorized Apple account, import the exact signed version and create a real iCloud sharing link through Shortcuts. Verify each link on an iPad, including replacement of the installed version. Do not fabricate links or assume a previous share updates when its source changes.
3. Edit the matching entry in `distribution.json`. Keep schemaVersion **1** and bridgeContractVersion **2** for the existing NotesSyncKit batch envelope. Set a compatible minimum/optional maximum app build. Set `iCloudURL` only to the verified `https://www.icloud.com/shortcuts/<32-hex-id>` link. The fallback `downloadURL` must use the owner's exact repository, an immutable 40-character commit, and the named signed release file. Record its SHA-256.
4. Publish the manifest on `feat/hebrew-localization`, then fetch the public manifest and both files. Compare their bytes and SHA-256 with the receipts. Reopen settings in the existing app build, and verify installation/update without changing that binary. Keep one automation and confirm names still resolve.
5. For rollback, republish a previously verified compatible catalog. Versions are deliberately not compared monotonically. Alternatively remove a broken `iCloudURL` to restore signed-file routing. Do not overwrite historical artifacts.

## Failure behavior and boundaries

The app permits only exact HTTPS iCloud share URLs or commit-pinned signed files in this repository. It rejects unsupported schema/contract versions, incompatible app builds, mismatched names, missing or duplicate entries, and malformed hashes. Manifest requests use an ephemeral session, no cookies or redirects, an eight-second timeout and a 32 KiB body limit. A bad or unavailable manifest leaves the last compatible cached catalog in place; a fresh install has pinned bundled signed-file URLs.

SHA-256 fields bind the distribution review to release evidence. Opening a URL is not proof that the system installed a Shortcut, and the app does not claim to verify downloaded file contents itself. iCloud link availability is covered by release verification and the explicit signed-file fallback.

Fix3 preserves the file-readback/durable-ACK/checkpoint contract. Its plain-text fallback can lose formatting, and the iPad alternative does not export WebArchive/PDF. Physical iPad import, attachments and interrupted/background execution remain separate acceptance gates until observed. See the Fix3 release receipt and Asana follow-up **1221117167899861**.

## Verification

`NotebookShortcutDistributionTests` covers unsafe destinations, immutable owned artifacts, malformed/incompatible catalogs, bounded data, cached fallback and rollback. Source checks and artifact hashes do not satisfy real iCloud sharing or device acceptance.
