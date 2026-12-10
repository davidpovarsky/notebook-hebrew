# Notebook Shortcut distribution

The app displays separate **Notebook Notes Sync** and **Notebook Notes Resume** installation links. Each settings visit refreshes this stable catalog:

`https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json`

A catalog change can update either destination without an app rebuild. It does not replace an installed Shortcut, reset the sync ledger, run an automation, or bypass Apple's installation confirmation.

## Current destinations

- Sync: signed WebArchive direct handoff from 7 December, 172 actions, 37,370 bytes, SHA-256 `7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794`. Immutable artifact commit: `ccc379d4055c6931dea7be896a813925c62a6654`; catalog minimum app build: `2026120701`. Build 0702 retains these exact bytes.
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

The current 172-action Shortcut hands named WebArchives directly to the app. It does not create an intermediate checkpoint/export folder or silently fall back to plain text. The durable ledger and ACK remain authoritative. Its source was compiled with Cherri `174bddee87313445c3ce16e2e27af696bbe118f5`; this is the recorded compiler provenance of the unchanged artifact, not a claim that it is the newest compiler available.

The earlier isolated Mac QA0606 path imported and replayed two synthetic notes, preserving two original WebArchives and the source PNG. That result is separate from execution of the entire current 172-action workflow. The later 132-action Mac manual QA variant removes iOS notification branches and changes only the QA host; its three-note run still required a native permission approval in the last recorded receipt. Physical iPad import, attachments, notification automation, locked/background execution and genuine iCloud installation remain open until observed. See [0701 candidate evidence](../../Documentation/QA/Notebook-Direct-Handoff-2026120701-Candidate.md), [0702 release evidence](../../Documentation/QA/Notebook-Stale-Trigger-2026120702.md), and Asana follow-up **1221117167899861**.

## Verification

`NotebookShortcutDistributionTests` covers unsafe destinations, immutable owned artifacts, malformed/incompatible catalogs, bounded data, cached fallback and rollback. Source checks and artifact hashes do not satisfy real iCloud sharing or device acceptance.
