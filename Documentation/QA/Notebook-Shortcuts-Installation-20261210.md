# Notebook Shortcuts installation and public catalog — 10 December 2026

## Verified outcome

The original signed **Notebook Notes Sync (172 actions)** and **Notebook Notes Resume (4 actions)** were imported through native Shortcuts on Mac1. Their canonical names are unique. The legacy 114-action original and a native duplicate remain installed under distinct backup names. No workflow was run, no Notes query was made, and no sync ledger, destination, automation or Apple account setting was changed by this installation lane.

The public catalog and both signed files were fetched without authentication over strict HTTPS at **16:24:34 UTC**. Both downloads returned HTTP 200 with the expected AEA1 headers, byte counts and SHA-256 values. The catalog correctly contains no iCloud share URLs. Native export/sharing returned an iCloud sign-in requirement; no export file or genuine iCloud link was produced.

## Native workflow identities

| Role | Exact installed name | Native UUID | Actions |
| --- | --- | --- | ---: |
| Current Sync | Notebook Notes Sync | `0E4A4ACB-0DEC-422D-89D4-149355B7B6E1` | 172 |
| Current Resume | Notebook Notes Resume | `70D2FB9B-672F-4984-B00A-013F491B2AFC` | 4 |
| Preserved original | Notebook Notes Sync legacy original 114 20261210 d2f85ca0 | `5EC7DE1B-F032-4183-BEB3-83D13F6BFD2E` | 114 |
| Native duplicate | Notebook Notes Sync legacy 114 backup 20261210 d2f85ca0 | `FDF24028-4E3C-4982-8D1C-7EEA315AAED1` | 114 |

Native **Replace** unexpectedly retained the old canonical workflow and added the new one. Fresh reads addressed each UUID directly and confirmed 172 versus 114 actions. Only the old 114-action workflow was renamed using the native list and Rename sheet. Neither original was deleted. Native scripting exposes metadata and action counts, but not the complete action graph; no full-graph comparison is claimed for the legacy duplicate.

Resume was imported after the Sync canonical name became unique. Its original unsigned source names `Notebook Notes Sync` literally. The installed native editor displayed that same Run Shortcut target. The API did not expose its stored target UUID, so the evidence establishes the unique name relationship without claiming an internal UUID binding or execution.

## Platform boundary observed in the app

The native Mac Resume editor displayed **two Unknown Action cards** around its Run Shortcut action. This agrees with the original source: `Notebook/HostBindings.swift`, generated from iTorahShortcutsKit `927141c25475f99a0f2a5e1b4e2318005bc99fa1`, wraps `iTorahBridgeIntent` in `#if os(iOS)`. Receive/Complete execution is therefore not accepted on macOS. The signed shipping workflows and the original SDK were preserved unchanged.

Mac import acceptance does not establish iOS notification transport, locked/background behavior, full 172-action execution, Live Activity interaction, physical-device acceptance or an iCloud update. Fresh synthetic Mac workflows use the separately supported direct `AppleNotesSyncIntent` path and require independent receipts.

## Public update catalog

The exact stable URL is:

<https://raw.githubusercontent.com/davidpovarsky/notebook-hebrew/feat/hebrew-localization/Tools/Shortcuts/distribution.json>

| Field | Readback |
| --- | --- |
| Catalog size / SHA-256 | 927 bytes / `fb0b49bd9fb259f96ea388c83d4143fcc8aa202027ead28b7edf2e12cf90ab98` |
| Schema / bridge contract | 1 / 2 |
| Minimum app build | `2026120701` |
| Sync version | `1.5.2-webarchive-direct-handoff-20261207` |
| Sync signed file | 37,370 bytes / `7859dd54fb4df37eef4bc6b4f94a2c6c7f036935d730f9868533f08b1be21794` |
| Resume version | `1.5.2` |
| Resume signed file | 22,709 bytes / `098b230cedaea915b05b7cf3e4066c098830aa1089fc9e8c085ab0f186bde01d` |
| iCloud entries | Absent for both; signed-download fallback retained |

The fresh network requests used certificate validation and hostname checks, no Authorization header, and no redirects. Public and local manifest bytes matched. Each file URL belongs to the exact repository and pins a full immutable commit. Full URLs, response headers, hashes and validation facts are in [the public readback receipt](Notebook-Shortcut-Catalog-20261210-Receipt.json).

`AppleNotesSyncSettings.swift` calls `.task { await shortcuts.refresh() }` at the settings surface and obtains both installation links from `shortcuts.installURL`. `NotebookShortcutDistribution.refresh()` fetches the stable catalog using an ephemeral session, then `accept` validates the schema, bridge contract, app-build range, exact names and allowed destinations before updating the observable catalog and last-valid cache. This code supports discovering a compatible updated destination without rebuilding the existing app. It does not silently replace an installed Shortcut. Actual changed-catalog installation on a device and genuine iCloud publication remain open. [Source readback and matching hashes](Notebook-Shortcut-Catalog-20261210-Source.json) cover the tested combined source `f0b1de974750e5430bdfc747a3568e60aaba4f57` and worker source `17f465d8c915a048148ba4a9de8406d4800bcdae`.

## Evidence and coordinated GUI closure

The 29-file native import bundle was offloaded to the encrypted Development Archive and restored to a separate path with identical SHA-256 `e7843850539fd030cba3c52e161a92fa50bdb96640a1e3da903ce25dbf5f2441`. It includes exact signed inputs, preservation/import receipts, native target readback, a final capture and the explicit GUI handoff. A first 40-second archive wrapper timeout was retained and not credited; the later immutable offload and fresh restore both returned verified success. The GCP mirror contains the same closed bundle.

After handoff, root relayed the owning PRO-01 session's explicit authorization to cancel only its stale Developer Tools Access request (SecurityAgent PID 30855). The exact PID, window title, text and visual Cancel bounds were checked before a single guarded AXPress. No credentials or Continue action were used. The following screenshot attempt timed out, but a fresh native read at **16:36:43.083 UTC** returned `SecurityAgent processes=0`. No new request was observed. The missing after image and missing captured action stdout remain explicit in the receipt; no UI test outcome is attributed to this action. Normal Notes/Shortcuts GUI ownership remains with the synthetic Notes worker.

See [the installation receipt](Notebook-Shortcuts-Installation-20261210-Receipt.json) for exact native IDs, hashes, archive locations, job IDs, retained failures and acceptance boundaries. Source signing and this documentation do not close runtime, iCloud or physical-device gates.
