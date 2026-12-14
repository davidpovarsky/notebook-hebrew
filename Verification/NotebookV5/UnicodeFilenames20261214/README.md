# NotesSyncKit Unicode filenames — V5

## Product fix

safeComponent previously capped a filename at100 Swift Characters. A single displayed Character can contain many combining marks, so this did not bound the filesystem representation. Public import failed with Cocoa514 / POSIX63 for long marked titles, folders and attachment names; a single oversized grapheme also failed.

The existing sanitizer now counts each character's canonically decomposed UTF-16 size up to100 units, while appending the original complete character. Canonical decomposition measures length only; it does not rewrite the retained name. The existing Untitled fallback handles an oversized first grapheme. This leaves room for the existing hash, conflict and extension suffixes and keeps ordinary100 ASCII/Hebrew-letter paths unchanged.

Only generated path components are shortened. Original source title/folder metadata, document and attachment bytes, IDs, hashes, collision handling, durable checkpoint/ACK and replay mechanisms remain the originals.

## Actual evidence

Baseline1ac1875167742af319ee39f30821a4294ee0180e executed5 public apply cases on the original package at20:02:59–20:03:02 UTC:4 filename failures and the ordinary100-character control PASS. The full original error logs remain retained.

Candidate2e2b114bd32a6b0f168c6f82438de4b3e35e01a8 passed8/8 at20:06:12–20:06:15 UTC. This comprises the5 new cases and3 unchanged attachment/lost-ACK/recovery cases. The new title case also verifies distinct collision filenames and replay of the exact original receipt; the attachment case reads back original bytes through the generated relative URL and preserves its extension.

Independent closure20:07:26 UTC verified controller21998, resolve22002 and test22030 absent with their process groups, all39 package inputs unchanged, clean SwiftSoup8397a860 and the original workspace lock free. The source review from Noam is retained separately. Exact selectors, controllers, source manifests, provider returns, logs and closures are included.

The package used original SwiftPM with default Xcode27.0/27A266a and the original finite child process driver. No Simulator or signing was entered. This is local component acceptance; no live Apple Notes, external FileProvider, HFS-volume or device acceptance is inferred.

## Development route

Normal PR to feat/notebook-pro01-gilad-v3-20261213, preserving PR17's existing base and the old V3 checkout. Post-merge acceptance is recorded only after actual execution. New fleet activity was observed after candidate closure; the next native entry must use the updated live capacity and peer scope.

## Development merge and actual postmerge status

PR22 merged normally as0d22a3e3. All39 package postimages match the accepted candidate. Postmerge01 and02 both refused before ENTRY/Swift at the original prospective21GiB gate (19.997GiB then15.25GiB actually available). Separate independent closures prove no owned process, unchanged source/dependency and free workspace lock. Both NOT_RUN results are retained; this is not postmerge acceptance. The second attempt followed actual peer closures and a new24.65GiB observation; no identical polling retry or gate reduction occurred. Current allocation0/0, with exact8postmerge pending a real fit.

## Final postmerge acceptance

Postmerge03 actually ran20:48:08–20:48:10UTC on merge0d22 and passed the same8 exact cases. Fresh available24,162,500,608B/pressure1 passed a22GiB joined gate, rounded up from17GiB peer +2GiB work +2.5GiB host reserve. Earlier failures remain untouched. Independent20:50:02 readback found controller33472, resolver33476 and test33502 plus all groups absent twice, all39sourcefiles and originalSwiftSoup unchanged, and the workspace lock free. TestlogSHA26d427cbafcb2aa25e5ad4a4d0f5562ec184bcc1aa6eef692891507cb43e9a94. Current ownRAM/NEW0/0. POSTMERGE-ACCEPTANCE.json records the completed component scope; broaderS12/live-provider gates remain open.
